// Local, bounded UI audits. Never sends chat input or calls a model API.
const fs = require('node:fs/promises');
const path = require('node:path');
const {gzipSync} = require('node:zlib');
const {pathToFileURL} = require('node:url');
const {createRequire} = require('node:module');
const toolRequire = createRequire(path.join(__dirname, 'frontend/package.json'));
const {chromium} = toolRequire('playwright-core');

const phase = process.argv[2] || 'after';
if (!['before', 'after'].includes(phase)) throw new Error('Use before or after');
const root = path.resolve(__dirname, '..');
const output = path.join(root, 'local/design-system-review', phase);
const chromePath = process.env.SCAMMIND_CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const routes = {home: '/', protect: '/protect', sandbox: '/sandbox', developers: '/developers'};
const base = process.env.SCAMMIND_REVIEW_URL || 'http://127.0.0.1:8080';
async function main() {
  await fs.mkdir(output, {recursive: true});
  const browser = await chromium.launch({executablePath: chromePath});
  const observations = [];
  try {
    const {default: AxeBuilder} = toolRequire('@axe-core/playwright');
    for (const [name, route] of Object.entries(routes)) {
      for (const width of [1440, 390]) {
        const context = await browser.newContext({viewport: {width, height: width === 390 ? 844 : 900}});
        const errors = [], failures = [];
        const page = await context.newPage();
        page.on('pageerror', error => errors.push(error.message));
        page.on('response', response => {if (response.status() >= 400) failures.push({url: response.url(), status: response.status()});});
        await context.route('**/v1/**', route => {
          if (route.request().method() !== 'GET') throw new Error('Inference/mutation prohibited during UI audit');
          return route.continue();
        });
        await page.goto(base + route, {waitUntil: 'networkidle'});
        await page.evaluate(() => document.fonts.ready);
        await page.screenshot({path: path.join(output, `${name}-${width}.png`), fullPage: true, animations: 'disabled'});
        const accessibility = await new AxeBuilder({page}).withTags(['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']).analyze();
        const metrics = await page.evaluate(() => ({
          overflow: document.documentElement.scrollWidth > innerWidth,
          title: document.title,
          nodes: document.querySelectorAll('*').length,
          scripts: performance.getEntriesByType('resource').filter(e => e.initiatorType === 'script').map(e => new URL(e.name).pathname),
          styles: [...document.styleSheets].map(e => e.href && new URL(e.href).pathname).filter(Boolean),
          resources: performance.getEntriesByType('resource').map(e => ({path: new URL(e.name).pathname, bytes: e.encodedBodySize})),
        }));
        let jsGzip = 0, cssGzip = 0;
        for (const [names, type] of [[metrics.scripts, 'js'], [metrics.styles, 'css']]) {
          for (const file of new Set(names.filter(name => name.startsWith('/assets/')))) {
            const assetRoot = phase === 'after' ? 'apps/web/dist' : 'apps/web';
            const size = gzipSync(await fs.readFile(path.join(root, assetRoot, file.slice(8)))).length;
            if (type === 'js') jsGzip += size; else cssGzip += size;
          }
        }
        observations.push({route, width, ...metrics, js_gzip_bytes: jsGzip, css_gzip_bytes: cssGzip,
          errors, network_failures: failures,
          violations: accessibility.violations.map(v => ({id:v.id, impact:v.impact, nodes:v.nodes.map(n => ({target:n.target, summary:n.failureSummary}))}))});
        await context.close();
      }
    }
  } finally {await browser.close();}
  await fs.writeFile(path.join(output, 'browser.json'), JSON.stringify(observations, null, 2));
  if (process.argv.includes('--browser-only')) {console.log(JSON.stringify({phase, observations:observations.map(({route,width,violations,errors,overflow,js_gzip_bytes,css_gzip_bytes}) => ({route,width,violations,errors,overflow,js_gzip_bytes,css_gzip_bytes}))}));return;}

  const {default: lighthouse} = await import(pathToFileURL(toolRequire.resolve('lighthouse')));
  const {default: desktopConfig} = await import(pathToFileURL(path.join(path.dirname(toolRequire.resolve('lighthouse')), 'config/desktop-config.js')));
  const chromeLauncher = await import(pathToFileURL(toolRequire.resolve('chrome-launcher')));
  const chrome = await chromeLauncher.launch({chromePath, chromeFlags:['--headless=new', '--no-sandbox', '--disable-dev-shm-usage']});
  const reports = [];
  try {
    for (const [name, route] of Object.entries(routes)) {
      for (const device of ['mobile', 'desktop']) {
        const result = await lighthouse(base + route, {port:chrome.port, output:'json', logLevel:'error',
          onlyCategories:['performance','accessibility','best-practices','seo']}, device === 'desktop' ? desktopConfig : undefined);
        await fs.writeFile(path.join(output, `${name}-${device}.json`), result.report);
        const lhr = result.lhr;
        const report = {route, device, version:lhr.lighthouseVersion,
          scores:Object.fromEntries(Object.entries(lhr.categories).map(([key,value]) => [key,Math.round(value.score*100)])),
          lcp_ms:lhr.audits['largest-contentful-paint'].numericValue,
          cls:lhr.audits['cumulative-layout-shift'].numericValue,
          tbt_ms:lhr.audits['total-blocking-time'].numericValue,
          failed_audits:Object.values(lhr.audits).filter(a => a.score !== null && a.score < 1 && a.scoreDisplayMode !== 'informative').map(a => ({id:a.id,title:a.title,score:a.score})),
        };
        reports.push(report);console.log(JSON.stringify({...report,failed_audits:report.failed_audits.map(a => a.id)}));
      }
    }
  } finally {await chrome.kill();}
  await fs.writeFile(path.join(output, 'summary.json'), JSON.stringify({phase, browser:observations, lighthouse:reports}, null, 2));
}
main().catch(error => {console.error(error);process.exitCode=1;});
