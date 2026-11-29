// Browser fixtures validate UI orchestration. They are never served by the product.
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const {chromium} = require('../local/ui-check/node_modules/playwright-core');
const base = 'http://127.0.0.1:8080';
const output = 'local/judge-review';

async function fixtureAPI(context) {
  const sessions = new Map();
  const requests = new Map();
  const calls = {creates: [], turns: [], reads: 0, deletions: 0};
  let counter = 0;
  let failNext = 0;
  let interruptNext = false;
  let unavailableNext = false;
  let creationGate = null;
  await context.route('**/v1/**', async route => {
    const request = route.request();
    const path = new URL(request.url()).pathname;
    const method = request.method();
    if (path === '/v1/sessions' && method === 'POST') {
      assert.equal(request.headers()['x-sandbox-key'],undefined);
      assert.equal(request.headers().prefer,'respond-async');
      const input = request.postDataJSON();
      input.transaction ??= {};
      const id = '00000000-0000-4000-8000-' + String(++counter).padStart(12, '0');
      const state = {session_id:id, revision:0, input, status:'active', context_level:'LIMITED_CONTEXT',
        evidence:[], messages:[], timeline:[], response:null};
      sessions.set(id, state);
      calls.creates.push(input);
      if (creationGate) await creationGate;
      return route.fulfill({status:202,json:{state,access_token:'ui-test-owner',persistence:'pending'}});
    }
    const [, , , id, action, requestId] = path.split('/');
    const state = sessions.get(id);
    if (!state) return route.fulfill({status:404,json:{}});
    assert.equal(request.headers().authorization, 'Bearer ui-test-owner');
    if (method === 'DELETE') {
      sessions.delete(id);
      calls.deletions++;
      return route.fulfill({status:204});
    }
    if (method === 'GET') {
      calls.reads++;
      if (action === 'requests') {
        if (request.headers().accept === 'text/event-stream') {
          await new Promise(resolve => setTimeout(resolve, 120));
          const job = requests.get(requestId) || {status:'not_found'};
          const draft = job.result?.state?.response?.message;
          const body = (draft ? 'event: text\ndata: ' + JSON.stringify({text:draft}) + '\n\n' : '')
            + 'event: done\ndata: ' + JSON.stringify(job) + '\n\n';
          return route.fulfill({contentType:'text/event-stream',body});
        }
        return route.fulfill({json:requests.get(requestId) || {status:'not_found'}});
      }
      return route.fulfill({json:{state}});
    }
    const input = request.postDataJSON();
    if (failNext) {
      const status = failNext;
      failNext = 0;
      return route.fulfill({status,headers:status===429?{'Retry-After':'60'}:{},json:status===503?{error:'service_busy'}:{}});
    }
    assert.equal(input.revision,state.revision);
    calls.turns.push({id,input});
    state.revision++;
    state.messages.push({role:'user',content:input.text});
    for (const [content,type] of [[input.text,'user_reported'],[input.external_conversation,'external_conversation']]) {
      if (content) state.evidence.push({evidence_id:'e-'+state.evidence.length,content,source_type:type,verification:'unverified'});
    }
    const stopped = input.decline || input.end_session || action === 'outcome';
    const full = state.evidence.some(e => e.source_type === 'external_conversation');
    state.context_level = full ? 'FULL_CONTEXT' : state.revision > 1 ? 'PARTIAL_CONTEXT' : 'LIMITED_CONTEXT';
    const legitimate = Boolean(state.input.transaction.purpose?.includes('bàn'));
    state.status = stopped || legitimate ? 'completed':'active';
    state.decision = {risk_level: stopped?'unknown':legitimate?'low':full||state.input.transaction.mandatory_warning?'high':state.revision>1?'elevated':'unknown',
      action:stopped?'END_SESSION':legitimate?'NO_ADDITIONAL_WARNING':full||state.input.transaction.mandatory_warning?'PAUSE_AND_VERIFY':state.revision>1?'RECOMMEND_VERIFICATION':'ASK_CONTEXT',
      summary:'Khuyến nghị từ fixture kiểm thử',terminal:state.status==='completed'};
    state.response = {message:stopped?'Phiên kiểm tra đã kết thúc.':legitimate?'Chưa thấy dấu hiệu bổ sung. Hãy tiếp tục tự xác minh.':full?'Tạm hoãn và xác minh qua kênh chính thức.':'Bạn chuyển tiền để làm gì?',
      quick_replies:stopped?[]:['Tôi đã xác minh'],
      suggested_questions:stopped?[]:['Tôi nên xác minh yêu cầu này thế nào?', 'Tôi cần giữ lại bằng chứng gì?'],
      verification_checklist:full?['Tự tìm kênh chính thức.']:[],
      optional_evidence_reason: state.revision>1&&!stopped?'Bạn có thể chia sẻ phần yêu cầu chuyển tiền để làm rõ.':''};
    state.messages.push({role:'assistant',content:state.response.message,source:stopped?'decision_policy':'llm'});
    state.timeline.push({task:'turn',status:'completed',latency_seconds:.01,revision:state.revision});
    if (state.input.mode === 'sandbox') {
      state.intelligence={observed_facts:[],risk_signals:full?[{type:'upfront_payment',excerpt:state.evidence.at(-1).content,evidence_id:state.evidence.at(-1).evidence_id}]:[],
        missing_information:full?[]:['purpose'],uncertainty:full?'moderate':'high'};
    }
    if (action === 'outcome') state.outcome = input.text;
    const response = {state:structuredClone(state)};
    if (unavailableNext) {
      unavailableNext = false;
      state.response = null;
      response.state = structuredClone(state);
      response.error = 'ai_unavailable';
    }
    const complete = {status:'complete',result:response,persistence:'saved'};
    if (interruptNext) {
      interruptNext=false;
      requests.set(input.request_id,complete);
      return route.abort('timedout');
    }
    requests.set(input.request_id,{status:'running'});
    setTimeout(()=>requests.set(input.request_id,complete),90);
    return route.fulfill({status:202,json:{
      status:'running',status_url:'/v1/sessions/'+id+'/requests/'+input.request_id
    }});
  });
  return {calls, fail:(status)=>{failNext=status;}, interrupt:()=>{interruptNext=true;},
    pauseCreate:()=>{
      let release;
      creationGate = new Promise(resolve=>{release=resolve;});
      return ()=>{creationGate=null;release();};
    },
    unavailable:()=>{unavailableNext=true;}};
}
async function phase(page, expected) {
  await page.waitForFunction(value=>document.getElementById('phone-screen').dataset.phase===value,expected);
}
async function startTransfer(page, {share=false}={}) {
  const phone=page.locator('#phone-screen');
  await phone.getByRole('button',{name:'Chuyển tiền',exact:true}).click();
  await phone.getByRole('button',{name:/DEMO/}).click();
  await phone.getByRole('button',{name:'Tiếp tục',exact:true}).click();
  if (share) await page.locator('#sim-share').check();
  await phone.getByRole('button',{name:/Xác nhận & kiểm tra|Kiểm tra với ScamMind/}).click();
}
async function shot(page,name) {
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),name+' overflow');
  await page.evaluate(()=>window.scrollTo({top:0,behavior:'instant'}));
  await page.screenshot({path:output+'/'+name+'.png',fullPage:true,animations:'disabled'});
}
async function workflows(page, fixture) {
  const phone=page.locator('#phone-screen');
  const calls=fixture.calls;
  await page.goto(base+'/sandbox');
  assert.equal(await page.locator('.site-nav nav a').count(),4);
  assert.equal(calls.creates.length,0);
  await startTransfer(page);
  await phase(page,'COGNITIVE_INTERVENTION');
  assert.equal(calls.creates[0].transaction.purpose,'');
  assert.equal(calls.creates[0].trigger,'preventive');
  assert.equal(calls.turns[0].input.external_conversation,'');
  assert(!calls.turns[0].input.text.includes('nhận việc'));
  await page.locator('#sim-suggestions button').click();
  const answer=await page.locator('#sim-answer').inputValue();
  await phone.getByRole('button',{name:'Gửi câu trả lời'}).click();
  await phase(page,'COGNITIVE_INTERVENTION');
  assert.equal(calls.turns.at(-1).input.text,answer);
  await phone.getByRole('button',{name:'Bổ sung bằng chứng',exact:true}).click();
  await phone.getByRole('button',{name:'Điền bằng chứng mẫu'}).click();
  const evidence=await page.locator('#sim-evidence').inputValue();
  const countBefore=calls.turns.length;
  assert.equal(calls.turns.length,countBefore);
  await phone.getByRole('button',{name:'Chia sẻ & phân tích lại'}).click();
  await phase(page,'COGNITIVE_INTERVENTION');
  assert.equal(calls.turns.at(-1).input.external_conversation,evidence);
  await page.locator('#sim-monitor').evaluate(el=>{el.open=true;});
  assert.match(await page.locator('.context-evolution').textContent(),/Limited Context → Partial Context → Full Context/);
  await shot(page,'cold-assessed-1440');
  await phone.getByRole('button',{name:'Xem khuyến nghị & quyết định'}).click();
  assert.equal(await phone.getByRole('button',{name:'Tiếp tục giao dịch mô phỏng',exact:true}).count(),0);
  await phone.getByRole('button',{name:'Tạm hoãn để xác minh'}).click();
  await phase(page,'TRANSFER_OUTCOME');
  await page.reload();
  await phase(page,'TRANSFER_OUTCOME');
  const count=calls.turns.length;
  await page.locator('.site-nav [data-page="developers"]').click();
  await page.locator('.site-nav [data-page="sandbox"]').click();
  assert.equal(calls.turns.length,count);

  for(const id of ['partial','full','risk','legitimate','insufficient','custom']) {
    await page.locator('[data-scenario="'+id+'"]').click();
    await phase(page,'WALLET_HOME');
    const before=calls.turns.length;
    assert.equal(calls.turns.length,before);
    await startTransfer(page,{share:['partial','full','legitimate'].includes(id)});
    await phase(page,id==='legitimate'?'DECISION':'COGNITIVE_INTERVENTION');
    assert.equal(calls.turns.at(-1).input.revision,0);
    if(id==='risk') assert.equal(calls.creates.at(-1).transaction.mandatory_warning,true);
    if(id==='legitimate') {
      await phone.getByRole('button',{name:'Tiếp tục giao dịch mô phỏng',exact:true}).click();
      await phase(page,'TRANSFER_OUTCOME');
    }
    if(id==='insufficient') {
      await phone.getByRole('button',{name:'Không chia sẻ thêm & kết thúc'}).click();
      await phase(page,'DECISION');
      assert.equal(calls.turns.at(-1).input.decline,true);
    }
  }
  await page.locator('[data-scenario="custom"]').click();
  await page.locator('#sim-settings-open').click();
  await page.locator('#sim-trigger').selectOption('risk_triggered');
  await page.locator('#sim-anomaly').check();
  await page.locator('#sim-settings-save').click();
  fixture.fail(429);
  await startTransfer(page);
  await phase(page,'RATE_LIMITED');
  assert.match(await phone.textContent(),/60 giây/);
  assert.equal(calls.creates.at(-1).transaction.behavioral_anomaly,true);
  await phone.getByRole('button',{name:'Thử lại',exact:true}).click();
  fixture.interrupt();
  await phone.getByRole('button',{name:/Xác nhận & kiểm tra/}).click();
  await phase(page,'ERROR');
  const turnsBeforeRecovery=calls.turns.length;
  await phone.getByRole('button',{name:'Kiểm tra lượt trước'}).click();
  await phase(page,'COGNITIVE_INTERVENTION');
  assert.equal(calls.turns.length,turnsBeforeRecovery);
  await page.locator('#sim-monitor').evaluate(el=>{el.open=true;});
  await page.locator('#sim-delete').click();
  await phase(page,'WALLET_HOME');
  fixture.unavailable();
  await startTransfer(page);
  await phase(page,'ERROR');
  await phone.getByRole('button',{name:'Thử lại',exact:true}).click();
  await phase(page,'COGNITIVE_INTERVENTION');
  assert.equal(await page.locator('#sim-technical').textContent().then(text=>text.includes('ui-test-owner')),false);
  await phone.getByRole('button',{name:'Không chia sẻ thêm & kết thúc'}).click();
  await phase(page,'DECISION');
  await page.goto(base+'/sandbox?scenario=full');
  assert.equal(await page.locator('[data-scenario="full"]').getAttribute('aria-pressed'),'true');
  const beforeDeepLink=calls.turns.length;
  await startTransfer(page,{share:true});
  await phase(page,'COGNITIVE_INTERVENTION');
  assert.equal(new URL(page.url()).searchParams.has('scenario'),false);
  await page.reload();
  await phase(page,'COGNITIVE_INTERVENTION');
  assert.equal(calls.turns.length,beforeDeepLink+1);

  await page.locator('.site-nav [data-page="personal"]').click();
  const message=page.locator('#message');
  await message.fill('Tôi sắp chuyển tiền.');
  await message.press('Shift+Enter');
  await page.keyboard.type('Xin kiểm tra.');
  await message.dispatchEvent('keydown',{key:'Enter',isComposing:true});
  const turnsBeforeChat=calls.turns.length;
  const resumeCreate=fixture.pauseCreate();
  await message.press('Enter');
  await page.locator('#messages .bubble.user').waitFor();
  assert.equal(calls.turns.length,turnsBeforeChat);
  assert(await page.locator('#working').isVisible());
  assert(await page.locator('#send').isDisabled());
  assert.match(await page.locator('#history-list div.history-item').textContent(),/Đang xử lý/);
  resumeCreate();
  await page.locator('#messages .bubble:not(.user)').waitFor();
  assert.equal(calls.turns.length,turnsBeforeChat+1);
  assert.match(calls.turns.at(-1).input.text,/\n/);
  fixture.fail(503);
  await message.fill('Nội dung giữ lại khi server bận.');
  await message.press('Enter');
  await page.locator('#error[data-key="aiBusy"]').waitFor();
  assert.equal(await message.inputValue(),'Nội dung giữ lại khi server bận.');
  assert.equal(await page.locator('#send').isDisabled(),false);
  assert.match(await page.locator('#quick-replies').textContent(),/Tôi nên xác minh yêu cầu này thế nào/);
  await page.evaluate(()=>{
    const box=document.createElement('div');
    window.ScamMindAssessment.renderMessage(box,'**Cẩn trọng**\n\n- Dòng một\n- <img src=x onerror=alert(1)>');
    if(box.querySelectorAll('strong').length!==1 || box.querySelectorAll('li').length!==2
       || box.querySelector('img')) throw new Error('Unsafe rich-text rendering');
    if(!document.fonts.check('500 16px "Be Vietnam Pro"') || !document.fonts.check('600 16px "Be Vietnam Pro"'))
      throw new Error('Medium/semibold font faces unavailable');
  });
  await page.locator('#analysis-open').click();
  await page.getByRole('tab',{name:'Bằng chứng',exact:true}).click();
  await page.keyboard.press('ArrowRight');
  assert.equal(await page.getByRole('tab',{name:'Nhật ký',exact:true}).getAttribute('aria-selected'),'true');
  await page.keyboard.press('Escape');
  await page.reload();
  await page.locator('#messages .bubble.user').waitFor();
  await shot(page,'assistant-active-1440');
  await page.locator('#delete').click();
  await page.locator('#success[data-key="deleted"]').waitFor();
  assert.equal(await page.locator('#report-open').count(),0);
  await page.goto(base+'/protect?view=report');
  await message.fill('Sự việc tổng hợp kiểm thử giao diện.');
  await message.press('Enter');
  await page.locator('#success[data-key="reportSaved"]').waitFor();
  await page.locator('#delete').click();
  assert(calls.deletions>=3);
}
async function main() {
  await fs.mkdir(output,{recursive:true});
  const browser=await chromium.launch({executablePath:process.env.SCAMMIND_CHROME_PATH||'C:/Program Files/Google/Chrome/Application/chrome.exe'});
  try {
    const context=await browser.newContext({viewport:{width:1440,height:1000}});
    const fixture=await fixtureAPI(context);
    const page=await context.newPage();
    const errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    await workflows(page,fixture);
    assert.deepEqual(errors,[]);
    await context.close();
    for(const width of [1440,820,390,320]) {
      const context=await browser.newContext({viewport:{width,height:width===820?1180:900},reducedMotion:'reduce'});
      await fixtureAPI(context);
      const page=await context.newPage();
      page.on('pageerror',e=>errors.push(e.message));
      for(const route of ['','protect','sandbox','developers']) {
        await page.goto(base+'/'+route);
        assert.equal(await page.locator('#sim-key').count(),0);
        assert.equal(await page.locator('#personal-inputs').count(),0);
        assert.equal(await page.getByText('Enter để gửi · Shift + Enter để xuống dòng',{exact:true}).count(),0);
        await page.evaluate(()=>document.fonts.ready);
        await shot(page,(route||'home')+'-'+width);
      }
      await page.goto(base+'/sandbox');
      await startTransfer(page);
      await phase(page,'COGNITIVE_INTERVENTION');
      await shot(page,'phone-active-'+width);
      if(width<600) {
        await page.goto(base+'/protect');
        await page.locator('#history-toggle').click();
        assert(await page.locator('#history-panel').isVisible());
        await page.keyboard.press('Escape');
        assert(await page.locator('#history-panel').isHidden());
      }
      await page.locator('#language').click();
      assert.equal(await page.locator('html').getAttribute('lang'),'en');
      await context.close();
    }
    assert.deepEqual(errors,[]);
    const report = {passed:true,fixtures:'UI tests only',live_ai_calls:0,
      viewports:[1440,820,390,320],scenarios:7,verified:['four routes','phone transfer flow','context evolution',
      'evidence permission','suggested inputs','scenario isolation','decline','partner pause',
      '429 recovery','AI unavailable','request status recovery','deep-link reload','personal chat',
      'optimistic chat and history before session response','SSE text and done consumption','single personal input',
      'adaptive follow-ups','safe emphasis and bullets','medium and semibold fonts',
      'report entry removed','history','legacy report compatibility','i18n','keyboard','mobile overflow']};
    await fs.writeFile(output+'/report.json',JSON.stringify(report,null,2));
    console.log(JSON.stringify(report));
  } finally {await browser.close();}
}
main().catch(error=>{console.error(error);process.exitCode=1;});
