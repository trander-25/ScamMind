// Capture public reference and ScamMind pages using the Playwright MCP stdio transport.
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const {createRequire} = require('node:module');
const path = require('node:path');

const project = path.resolve(__dirname, '..');
const requireAudit = createRequire(path.join(project, 'local', 'techday-tools', 'package.json'));
const {Client} = requireAudit('@modelcontextprotocol/sdk/client/index.js');
const {StdioClientTransport} = requireAudit('@modelcontextprotocol/sdk/client/stdio.js');
const output = path.join(project, 'local', 'techday-audit');
const reference = 'https://techday.momo.vn/';
const local = 'http://127.0.0.1:8080/';
const viewports = [[1440, 900], [820, 1180], [390, 844]];

async function capture(page, {url, width, height, destination, upstream}) {
  const issues = new Set();
  const onException = error => issues.add(error.message);
  const onConsole = message => { if (message.type() === 'error') issues.add(message.text()); };
  page.on('pageerror', onException);
  page.on('console', onConsole);
  try {
    await page.setViewportSize({width, height});
    const response = await page.goto(url, {waitUntil: 'domcontentloaded', timeout: 30000});
    await page.locator('main h1, #hero h1').first().waitFor({state: 'visible', timeout: 15000});
    const scrollCoverage = await page.evaluate(async () => {
      await document.fonts.ready;
      for (let y = 0; y < document.documentElement.scrollHeight; y += Math.round(innerHeight * .85)) {
        window.scrollTo({top: y, behavior: 'instant'});
        await new Promise(resolve => setTimeout(resolve, 110));
      }
      window.scrollTo({top: document.documentElement.scrollHeight, behavior: 'instant'});
      await new Promise(resolve => setTimeout(resolve, 300));
      const coverage = {lastPixel: scrollY + innerHeight, documentHeight: document.documentElement.scrollHeight};
      window.scrollTo({top: 0, behavior: 'instant'});
      return coverage;
    });
    await page.waitForTimeout(750);
    await page.screenshot({path: destination + '-full.png', fullPage: true, animations: 'disabled', timeout: 30000});
    await page.screenshot({path: destination + '-hero.png', animations: 'disabled'});
    const styles = await page.evaluate(upstream => {
      const measure = element => {
        const css = getComputedStyle(element);
        const rect = element.getBoundingClientRect();
        const properties = ['fontFamily', 'fontSize', 'fontWeight', 'lineHeight', 'letterSpacing',
          'padding', 'margin', 'gap', 'maxWidth', 'border', 'borderRadius', 'boxShadow',
          'color', 'backgroundColor', 'backgroundImage', 'position', 'display',
          'gridTemplateColumns', 'transition', 'transform', 'animation'];
        return {
          tag: element.tagName, identifier: element.id || String(element.className),
          box: [rect.x, rect.y, rect.width, rect.height].map(Math.round),
          ...Object.fromEntries(properties.map(key => [key, css[key]]))
        };
      };
      const select = (selector, limit) => [...document.querySelectorAll(selector)]
        .filter(element => element.getClientRects().length).slice(0, limit).map(measure);
      const navigation = performance.getEntriesByType('navigation')[0];
      const resources = performance.getEntriesByType('resource');
      return {
        viewport: [innerWidth, innerHeight], document: [document.documentElement.scrollWidth, document.documentElement.scrollHeight],
        header: select('header, nav', 6), hero: select('#hero, #home, h1', 6),
        sections: select('main > section, footer', 18),
        cards: select(upstream ? '[class*="card"], .faq-item' : '.entry-card, .history-panel, .chat-panel', 12),
        controls: select('button, .button, .btn, summary, textarea', 16),
        dialogs: [...document.querySelectorAll('dialog, [role="dialog"]')].slice(0, 6).map(measure),
        roots: Object.fromEntries(['--container', '--brand', '--primary', '--paper', '--wrap'].map(key =>
          [key, getComputedStyle(document.documentElement).getPropertyValue(key).trim()])),
        performance: {
          domContentLoadedMs: Math.round(navigation.domContentLoadedEventEnd),
          loadMs: Math.round(navigation.loadEventEnd),
          resources: resources.length,
          transferBytesReported: resources.reduce((sum, entry) => sum + entry.transferSize, 0)
        }
      };
    }, upstream);
    const interactions = {};
    const hoverButton = upstream
      ? page.locator('header .btn').filter({visible: true}).first()
      : page.locator('.hero-primary');
    const hoverCard = upstream ? page.locator('[class*="card"]').filter({visible: true}).first() : page.locator('.entry-card').first();
    const hover = async locator => {
      const attributes = () => locator.evaluate(element => {
        const css = getComputedStyle(element);
        return {background: css.backgroundColor, border: css.borderColor, shadow: css.boxShadow, transform: css.transform, translate: css.translate};
      });
      const normal = await attributes();
      await locator.hover({timeout: 3000});
      await page.waitForTimeout(250);
      return {normal, hovered: await attributes()};
    };
    if (width === 1440) {
      for (const [key, locator] of [['button', hoverButton], ['card', hoverCard]]) {
        if (await locator.count()) interactions[key] = await hover(locator).catch(error => ({error: error.message.split('\n')[0]}));
      }
    }
    await page.evaluate(() => window.scrollTo({top: Math.round(innerHeight * 1.15), behavior: 'instant'}));
    await page.waitForTimeout(230);
    interactions.scroll = await page.evaluate(() => {
      const header = document.querySelector('header');
      return {offset: scrollY, headerTop: Math.round(header.getBoundingClientRect().top), headerPosition: getComputedStyle(header).position};
    });
    if (upstream && width !== 1440) {
      await page.evaluate(() => window.scrollTo({top: 0, behavior: 'instant'}));
      const menu = page.locator('header .nav-toggle').filter({visible: true}).first();
      if (await menu.count()) {
        const before = await menu.getAttribute('aria-expanded');
        try {
          await menu.click({timeout: 3000});
          interactions.navigation = {before, after: await menu.getAttribute('aria-expanded')};
          await page.screenshot({path: destination + '-menu.png', animations: 'disabled'});
        } catch (error) {
          interactions.navigation = {before, error: error.message.split('\n')[0]};
        }
      }
    }
    if (upstream && width === 1440) {
      const faq = page.locator('#faq summary, #faq button').filter({visible: true}).first();
      if (await faq.count()) {
        const state = () => faq.evaluate(element => element.closest('details')?.open ?? element.getAttribute('aria-expanded'));
        const before = await state();
        await faq.click({timeout: 5000});
        interactions.disclosure = {before, after: await state()};
      }
      await page.evaluate(() => window.scrollTo({top: 0, behavior: 'instant'}));
    }
    await page.emulateMedia({reducedMotion: 'reduce'});
    interactions.reducedMotion = await page.locator(upstream ? '#hero .wow-aurora i' : '.hero-copy[data-enter]')
      .first().evaluate(element => {
        const css = getComputedStyle(element);
        return {name: css.animationName, duration: css.animationDuration};
      }).catch(() => null);
    await page.emulateMedia({reducedMotion: 'no-preference'});
    return {status: response.status(), ...styles, scrollCoverage, interactions, errors: [...issues]};
  } finally {
    page.off('pageerror', onException);
    page.off('console', onConsole);
  }
}

async function main() {
  const target = process.argv[2];
  if (target === '--help') {
    console.log('Usage: node scripts/techday_visual_audit.cjs reference|before|candidate');
    return;
  }
  assert(['reference', 'before', 'candidate'].includes(target), 'Use reference, before or candidate.');
  const directory = path.join(output, target);
  await fs.mkdir(directory, {recursive: true});
  const transport = new StdioClientTransport({
    command: process.execPath, cwd: directory,
    args: [path.join(project, 'local', 'techday-tools', 'node_modules', '@playwright', 'mcp', 'cli.js'),
      '--headless', '--isolated', '--executable-path',
      process.env.SCAMMIND_CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe',
      '--output-dir', directory]
  });
  const client = new Client({name: 'scammind-visual-audit', version: '1.0.0'});
  await client.connect(transport);
  try {
    const upstream = target === 'reference';
    const reports = [];
    for (const [width, height] of viewports) {
      const options = {url: upstream ? reference : local, width, height, upstream, destination: String(width)};
      const response = await client.callTool({
        name: 'browser_run_code_unsafe',
        arguments: {code: 'async (page) => (' + capture.toString() + ')(page, ' + JSON.stringify(options) + ')'}
      }, undefined, {timeout: 100000});
      const result = response.content.find(item => item.type === 'text')?.text || '';
      assert(!response.isError, result);
      // Playwright MCP includes the JSON return value above the executed code listing.
      const json = result.match(/### Result\s*([\s\S]*?)\n### /)?.[1] || result.replace(/^### Result\s*/, '');
      const report = JSON.parse(json);
      assert.equal(report.status, 200);
      reports.push(report);
      await fs.writeFile(path.join(directory, 'observations.json'), JSON.stringify(reports, null, 2));
      console.log(target, width + '×' + height, 'height', report.document[1], 'errors', report.errors.length);
    }
  } finally {
    await client.close();
  }
}

main().catch(error => { console.error(error.message); process.exitCode = 1; });
