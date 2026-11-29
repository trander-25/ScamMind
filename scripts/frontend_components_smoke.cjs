// Real static assets + deliberately failed feature download; no model or mutation requests.
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const {createRequire} = require('node:module');
const path = require('node:path');
const {chromium} = createRequire(path.join(__dirname,'frontend/package.json'))('playwright-core');
async function main() {
  const browser = await chromium.launch({executablePath:process.env.SCAMMIND_CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe'});
  const reports=[];
  try {
    for (const width of [1440,820,390,320]) {
      const context = await browser.newContext({viewport:{width,height:900},reducedMotion:'reduce'});
      const page = await context.newPage();
      const errors=[];let scenarios=0,simulator=0;
      page.on('pageerror',error=>errors.push(error.message));
      await context.route('**/v1/**',route=>{assert.equal(route.request().method(),'GET');return route.continue();});
      await context.route('**/assets/simulator-scenarios.js',route=>{scenarios++;return route.continue();});
      await context.route('**/assets/simulator.js',route=>++simulator===1?route.abort():route.continue());
      await page.goto('http://127.0.0.1:8080/protect');
      await page.locator('#message').waitFor();
      await page.waitForFunction(()=>Boolean(window.ScamMindUI));
      assert.equal(simulator,0);assert.equal(scenarios,0);
      assert.equal(await page.locator('#message').evaluate(el=>getComputedStyle(el).fontSize),'16px');
      // Public helper must keep untrusted HTML as visible text.
      await page.evaluate(()=>{
        const target=document.createElement('div');
        window.ScamMindUI.renderMessage(target,'Text **important**\n- <img src=x onerror=alert(1)>');
        if (target.querySelector('img') || !target.querySelector('strong') || !target.querySelector('ul')) throw new Error('Unsafe renderer');
      });
      await page.locator('.site-nav nav [data-page="sandbox"]').click();
      await page.locator('#sim-module-error').waitFor();
      assert.equal(await page.locator('#simulator').getAttribute('aria-busy'),null);
      await page.screenshot({path:`local/design-system-review/module-error-${width}.png`,fullPage:true});
      await page.locator('#sim-module-error button').click();
      await page.locator('#phone-screen .sim-button.primary').first().waitFor();
      assert.equal(await page.locator('#sim-module-error').count(),0);
      await page.locator('.site-nav nav [data-page="home"]').click();
      assert.equal(await page.locator('.hero-copy').evaluate(el=>getComputedStyle(el).animationName),'none');
      await page.locator('.site-nav nav [data-page="sandbox"]').click();
      await page.locator('#phone-screen .sim-button.primary').first().waitFor();
      assert.equal(simulator,2);assert.equal(scenarios,1);
      await page.locator('#sim-settings-open').click();
      assert(await page.locator('#sim-settings').evaluate(el=>el.open));
      await page.keyboard.press('Escape');
      assert.equal(await page.locator('#sim-settings').evaluate(el=>el.open),false);
      assert.equal(await page.evaluate(()=>document.activeElement.id),'sim-settings-open');
      for (const link of ['developers','personal','home']) {
        await page.locator(`.site-nav nav [data-page="${link}"]`).click();
        assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
      }
      if (width === 1440) {
        await page.emulateMedia({reducedMotion:'no-preference'});
        await page.locator('.context-card').first().hover();
        await page.waitForFunction(()=>new DOMMatrix(getComputedStyle(document.querySelector('.context-card')).transform).m42 < -1.9);
      }
      assert.deepEqual(errors,[]);
      reports.push({width,passed:true,scenario_downloads:scenarios,simulator_attempts:simulator});
      await context.close();
    }
  } finally {await browser.close();}
  await fs.writeFile('local/design-system-review/components.json',JSON.stringify({inference_calls:0,reports},null,2));
  console.log(JSON.stringify({passed:true,inference_calls:0,reports}));
}
main().catch(error=>{console.error(error.message);process.exitCode=1;});
