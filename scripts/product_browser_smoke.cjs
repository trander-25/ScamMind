// Small UI lifecycle check in an isolated headless browser, with zero inference calls.
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const { chromium } = require('../local/ui-check/node_modules/playwright-core');

async function main() {
  const browser = await chromium.launch({
    executablePath: process.env.SCAMMIND_CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe',
    headless: true,
  });
  const context = await browser.newContext({viewport: {width: 1440, height: 1000}});
  const page = await context.newPage();
  const base = 'http://127.0.0.1:8080';
  const incident = 'Sự việc tổng hợp để kiểm tra lưu và xóa trên máy chủ.';
  const responses = [];
  const errors = [];
  const unexpected = [];
  let statusPath;
  await context.route('**/v1/**', route => {
    const method = route.request().method();
    const path = new URL(route.request().url()).pathname;
    const allowed = method === 'GET' && /^\/v1\/sessions\/[a-f0-9-]{36}(\/requests\/[\w-]+)?$/.test(path)
      || method === 'DELETE' && /^\/v1\/sessions\/[a-f0-9-]{36}$/.test(path)
      || method === 'POST' && (path === '/v1/sessions' || /^\/v1\/sessions\/[a-f0-9-]{36}\/outcome$/.test(path));
    if (allowed) return route.continue();
    unexpected.push({method, path});
    return route.abort();
  });
  context.on('response', response => {
    const path = new URL(response.url()).pathname;
    if (/\/requests\//.test(path)) statusPath = path;
    if (response.url().includes('/v1/')) responses.push({
      method: response.request().method(), status: response.status(),
      path: path.replace(/(sessions\/)[^/]+/, '$1{session_id}').replace(/(requests\/)[^/]+/, '$1{request_id}')
    });
  });
  context.on('page', tab => tab.on('pageerror', error => errors.push(error.message)));
  page.on('pageerror', error => errors.push(error.message));
  try {
    await fs.mkdir('local/frontend-review', {recursive: true});
    await page.goto(base + '/protect?view=report');
    assert.equal(await page.locator('#report-open').count(), 0);
    await page.locator('#workspace').waitFor({ state: 'visible' });
    await page.locator('#message').fill(incident);
    await page.locator('#message').press('Enter');
    await page.locator('#success[data-key="reportSaved"]').waitFor();
    // Confirm the final write, rather than relying on a warm in-memory GET snapshot.
    assert(statusPath);
    await page.waitForFunction(async path => {
      const key = Object.keys(localStorage).find(key => key.startsWith('scammind.history.v2.')
        && path.includes(key.slice('scammind.history.v2.'.length)));
      const {token} = JSON.parse(localStorage.getItem(key));
      const response = await fetch(path, {headers: {Authorization: 'Bearer ' + token}});
      const status = await response.json();
      if (status.persistence === 'failed') throw new Error('Final database write failed');
      return status.persistence === 'saved';
    }, statusPath, {polling: 750, timeout: 15000});
    assert(await page.locator('#sync-error').isHidden());
    assert.equal(await page.locator('#send').isDisabled(), true);
    assert.equal(await page.locator('#messages .bubble:not(.user)').count(), 0);
    assert(await page.locator('#analysis-open').isHidden());
    await page.reload();
    await page.locator('#messages').getByText(incident, {exact: true}).waitFor();
    await page.screenshot({path: 'local/frontend-review/incident-live-desktop.png', fullPage: true});
    const other = await context.newPage();
    await other.setViewportSize({width: 390, height: 844});
    await other.goto(base + '/protect');
    await other.locator('#history-toggle').click();
    await other.locator('#history-list .history-item').first().click();
    await other.locator('#messages').getByText(incident, {exact: true}).waitFor();
    assert(await other.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth));
    await other.screenshot({path: 'local/frontend-review/incident-live-mobile.png', fullPage: true});
    await other.locator('#delete').click();
    await other.getByText('Đã xóa phiên.', {exact: true}).waitFor();
    await page.locator('#history-list .history-item').waitFor({state: 'detached'});
    await page.reload();
    await page.getByText('Chưa có phiên nào.').waitFor();
    assert.equal(errors.length, 0);
    assert.deepEqual(unexpected, []);
    assert(responses.some(response => response.method === 'POST' && response.status === 202));
    assert(responses.some(response => response.path.endsWith('/outcome') && response.status === 202));
    assert.equal(responses.filter(response => response.method === 'GET'
      && response.path === '/v1/sessions/{session_id}' && response.status === 200).length, 2);
    assert(responses.some(response => response.method === 'DELETE' && response.status === 204));
    const report = {passed: true, inference_calls: 0,
      verified: ['UI create/outcome', 'final database write confirmed', 'reload recovery', 'same-browser cross-tab history',
        'server deletion', 'mobile overflow'], responses, errors};
    await fs.writeFile('local/browser_smoke.json', JSON.stringify(report, null, 2));
    console.log(JSON.stringify(report));
  } finally {
    await page.evaluate(async () => {
      const testKeys = Object.keys(localStorage).filter(key => key.startsWith('scammind.history.v2.'));
      for (const key of testKeys) {
        const {id, token} = JSON.parse(localStorage.getItem(key));
        await fetch('/v1/sessions/' + id, {method: 'DELETE', headers: {Authorization: 'Bearer ' + token}});
      }
    }).catch(() => {});
    await browser.close();
  }
}

main().catch(error => { console.error(error.message); process.exitCode = 1; });
