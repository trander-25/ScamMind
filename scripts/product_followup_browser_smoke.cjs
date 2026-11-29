// Two deliberate real model turns in one synthetic personal chat, never a load test.
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const {chromium} = require('../local/ui-check/node_modules/playwright-core');
async function main() {
  const browser=await chromium.launch({executablePath:process.env.SCAMMIND_CHROME_PATH||'C:/Program Files/Google/Chrome/Application/chrome.exe'});
  const context=await browser.newContext({viewport:{width:1440,height:1000}});
  const page=await context.newPage();
  const turns=[];let creates=0;
  await context.route('**/v1/**',route=>{
    const request=route.request(),path=new URL(request.url()).pathname;
    if(request.method()==='POST') {
      if(path==='/v1/sessions') { if(++creates>1) return route.abort(); }
      else if(path.endsWith('/messages')) { turns.push(request.postDataJSON()); if(turns.length>2) return route.abort(); }
      else return route.abort();
    }
    return route.continue();
  });
  async function state() {
    return page.evaluate(async()=>{
      const key=Object.keys(localStorage).find(key=>key.startsWith('scammind.history.v2.'));
      const {id,token}=JSON.parse(localStorage.getItem(key));
      return (await (await fetch('/v1/sessions/'+id,{headers:{Authorization:'Bearer '+token}})).json()).state;
    });
  }
  try {
    await page.goto('http://127.0.0.1:8080/protect');
    assert.equal(await page.locator('#report-open').count(),0);
    await page.locator('#message').fill('Tôi thanh toán bàn đã nhận từ cửa hàng quen. Tôi đã kiểm tra hàng và hóa đơn, gọi số cửa hàng lưu từ trước để đối chiếu tên tài khoản công ty. Không có yêu cầu thêm phí hay ép chuyển gấp. Tôi nên rà soát gì?');
    await page.locator('#message').press('Enter');
    await page.locator('#quick-replies button').first().waitFor({timeout:125000});
    const first=await state();
    assert.equal(first.status,'active');
    assert(first.response.suggested_questions.length>=2);
    const selected=await page.locator('#quick-replies button').first().textContent();
    assert(first.response.suggested_questions.includes(selected));
    await page.locator('#quick-replies button').first().click();
    await page.waitForFunction(()=>document.querySelectorAll('#messages .bubble.user').length===2);
    await page.waitForFunction(()=>!document.getElementById('send').disabled,{},{timeout:125000});
    assert(await page.locator('#error').isHidden());
    const second=await state();
    assert.equal(second.revision,2);assert.equal(creates,1);assert.equal(turns.length,2);
    assert.equal(turns[1].text,selected);assert.equal(second.status,'active');
    const report={passed:true,source:'synthetic_input_real_api',creates,message_posts:turns.length,
      selected_model_question:selected,suggestions_before:first.response.suggested_questions,
      suggestions_after:second.response.suggested_questions,
      followup_answer:second.response.message,timeline:second.timeline};
    await fs.writeFile('local/vps_followup_browser.json',JSON.stringify(report,null,2));
    await page.screenshot({path:'local/vps-followup-desktop.png',fullPage:true,animations:'disabled'});
    await page.setViewportSize({width:390,height:844});
    await page.screenshot({path:'local/vps-followup-mobile.png',fullPage:true,animations:'disabled'});
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    console.log(JSON.stringify({passed:true,creates,message_posts:turns.length,revision:second.revision}));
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
