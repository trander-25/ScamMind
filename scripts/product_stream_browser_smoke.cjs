// One synthetic input, real native API/PostgreSQL/DeepSeek; bounded to one message POST.
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const {chromium} = require('../local/ui-check/node_modules/playwright-core');

async function main() {
  const browser = await chromium.launch({executablePath:process.env.SCAMMIND_CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe'});
  const context = await browser.newContext({viewport:{width:1440,height:1000}});
  const page = await context.newPage();
  let posts = 0;
  const errors = [];
  page.on('pageerror',error=>errors.push(error.message));
  await context.route('**/v1/**',route=>{
    const req=route.request(), path=new URL(req.url()).pathname;
    if(req.method()==='POST' && path.endsWith('/messages')) {
      if(++posts>1) return route.abort();
    } else if(req.method()==='POST' && path!=='/v1/sessions') return route.abort();
    return route.continue();
  });
  try {
    await page.goto('http://127.0.0.1:8080/protect');
    await page.evaluate(()=>{
      window.streamStarted=performance.now();window.streamArrivals=[];
      window.addEventListener('scammind-text',()=>window.streamArrivals.push(performance.now()-window.streamStarted));
    });
    await page.locator('#message').fill('Tôi được mời làm việc qua mạng, họ đòi nộp phí trước trong 10 phút và không được hỏi người thân. Tôi chưa chuyển tiền, nên làm gì?');
    await page.evaluate(()=>window.streamStarted=performance.now());
    await page.locator('#message').press('Enter');
    await page.locator('#live-response').waitFor({timeout:125000});
    assert(await page.locator('#send').isDisabled());
    await page.screenshot({path:'local/streaming-native-first.png',fullPage:true});
    await page.waitForFunction(()=>!document.getElementById('send').disabled,{},{timeout:125000});
    assert(await page.locator('#error').isHidden());
    assert.equal(posts,1);
    assert.deepEqual(errors,[]);
    const report = await page.evaluate(()=>({first_text_seconds:window.streamArrivals[0]/1000,
      total_seconds:(performance.now()-window.streamStarted)/1000,text_updates:window.streamArrivals.length,
      answer:document.querySelector('#messages .bubble:not(.user) .message-content')?.innerText}));
    assert(report.text_updates>0 && report.first_text_seconds<report.total_seconds);
    await page.screenshot({path:'local/streaming-native-final.png',fullPage:true});
    await fs.writeFile('local/streaming-native-browser.json',JSON.stringify({passed:true,
      source:'project_synthetic_input_real_api',message_posts:posts,...report},null,2));
    console.log(JSON.stringify({passed:true,first_text_seconds:report.first_text_seconds,
      total_seconds:report.total_seconds,text_updates:report.text_updates,message_posts:posts}));
  } finally {
    await page.evaluate(async()=>{
      for(const key of Object.keys(localStorage).filter(key=>key.startsWith('scammind.history.v2.'))){
        const {id,token}=JSON.parse(localStorage.getItem(key));
        await fetch('/v1/sessions/'+id,{method:'DELETE',headers:{Authorization:'Bearer '+token}});
      }
    }).catch(()=>{});
    await browser.close();
  }
}
main().catch(error=>{console.error(error.message);process.exitCode=1;});
