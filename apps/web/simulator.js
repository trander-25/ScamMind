window.ScamMindSimulator = (() => {
  const A = window.ScamMindAssessment;
  const E = A.element;
  const L = A.text;
  const storageKey = 'scammind.simulator.v1';
  const phases = new Set(['WALLET_HOME', 'SELECT_RECIPIENT', 'TRANSFER_FORM', 'TRANSFER_REVIEW',
    'QUICK_SCREEN', 'PARTNER_WARNING', 'AI_CONSENT', 'AI_PROCESSING', 'COGNITIVE_INTERVENTION', 'EVIDENCE_UPLOAD', 'DECISION', 'TRANSFER_OUTCOME', 'ERROR', 'RATE_LIMITED']);
  let scenario = window.ScamMindScenarios[0];
  let phase = 'WALLET_HOME';
  let transaction = {};
  let conversation = '';
  let entry = null;
  let result = null;
  let evolution = [];
  let errorText = '';
  let inFlight = false;
  let outcome = '';
  let answer = '';
  let evidenceDraft = '';
  let initialized = false;
  let attemptToken = '';
  let entryResult = null;
  let partnerContext = null;
  let purposeChoice = null;
  let screeningText = '';
  let shareInitial = false;
  let aiConsent = false;
  let partnerConsent = false;
  window.addEventListener('scammind-text', event => {
    if (!inFlight || !entry?.pending || !event.detail.path.endsWith('/' + entry.pending)) return;
    let draft = byId('sim-live-response');
    if (!draft) {
      draft = E('p', '', 'bubble'); draft.id = 'sim-live-response';
      byId('phone-screen').append(draft);
    }
    draft.textContent = event.detail.text;
  });

  const translated = value => Array.isArray(value) ? value[window.scamLocale === 'en' ? 1 : 0] : value || '';
  const byId = id => document.getElementById(id);
  const currency = value => new Intl.NumberFormat(window.scamLocale === 'en' ? 'en-US' : 'vi-VN',
    {style: 'currency', currency: 'VND', maximumFractionDigits: 0}).format(value);
  function write(key, value) {
    try {
      if (value === null) localStorage.removeItem(key);
      else localStorage.setItem(key, JSON.stringify(value));
    } catch { /* The current browser tab can still use the session. */ }
  }
  function persist() {
    if (!entry) {
      write(storageKey, null);
      return;
    }
    entry.updatedAt = Date.now();
    entry.scenarioId = scenario.id;
    entry.evolution = evolution;
    entry.simulationOutcome = outcome;
    entry.attemptToken = attemptToken;
    entry.entryResult = entryResult;
    write('scammind.history.v2.' + entry.id, entry);
    write(storageKey, {id: entry.id, phase, outcome});
    window.dispatchEvent(new Event('scammind-history'));
  }
  function goto(next) {
    if (!phases.has(next)) throw new Error('Unknown simulator phase');
    phase = next;
    persist();
    render();
    byId('phone-screen').focus({preventScroll: true});
  }
  function button(label, action, kind = 'primary') {
    return window.ScamMindUI.button({label, onClick:action, variant:kind,
      className:'sim-button ' + kind, disabled:inFlight});
  }
  function heading(title, subtitle = '') {
    const block = E('div', '', 'phone-heading');
    block.append(E('h2', title));
    if (subtitle) block.append(E('p', subtitle, 'muted'));
    return block;
  }
  function field(label, id, value, type = 'text') {
    return window.ScamMindUI.field({label, id, value, type});
  }
  function reset(id) {
    if (inFlight) return;
    scenario = window.ScamMindScenarios.find(item => item.id === id) || window.ScamMindScenarios[0];
    transaction = {
      amount: scenario.amount, currency: 'VND', purpose: translated(scenario.purpose),
      recipient_status: scenario.recipient_status || 'unknown', new_recipient: scenario.new_recipient ?? true,
      behavioral_anomaly: Boolean(scenario.behavioral_anomaly), mandatory_warning: Boolean(scenario.mandatory_warning)
    };
    conversation = translated(scenario.conversation);
    entry = null;
    result = null;
    evolution = [];
    errorText = outcome = answer = evidenceDraft = '';
    phase = 'SELECT_RECIPIENT';
    attemptToken='';entryResult=partnerContext=null;purposeChoice=null;screeningText='';
    shareInitial=aiConsent=partnerConsent=false;
    persist();
    render();
  }
  function wallet(screen) {
    screen.append(heading(L('Xin chào, bạn', 'Hello there')));
    const balance = E('div', '', 'wallet-balance');
    balance.append(E('p', L('Số dư', 'Balance')), E('strong', currency(25000000)));
    screen.append(balance, button(L('Chuyển tiền', 'Transfer money'), () => goto('SELECT_RECIPIENT')),
      E('h3', L('Người nhận gần đây', 'Recent recipients')));
    const recent = button(scenario.recipient, () => goto('TRANSFER_FORM'), 'recipient');
    recent.prepend(E('span', scenario.recipient.charAt(0), 'avatar'));
    screen.append(recent);
  }
  async function routeEntry({help=false,skip=false}={}) {
    if(inFlight)return;
    inFlight=true;render();
    try {
      const response=await request('/v1/demo/entry',{method:'POST',body:JSON.stringify({
        scenario_id:scenario.id,attempt_token:attemptToken,amount:transaction.amount,purpose:transaction.purpose,
        purpose_choice:purposeChoice,screening_text:screeningText,skip_screening:skip,user_requested_help:help,language:window.scamLocale
      })});
      attemptToken=response.attempt_token;entryResult=response.entry;partnerContext=response.partner_context;
      if(entryResult.status==='QUICK_SCREEN')phase='QUICK_SCREEN';
      else if(entryResult.status==='PARTNER_BLOCKED' && !help || partnerContext.payment_status==='warning' && !help)phase='PARTNER_WARNING';
      else if(entryResult.requires_ai)phase='AI_CONSENT';
      else phase='DECISION';
      persist();
      if(entryResult.status==='NOT_REQUIRED'){inFlight=false;await finish('completed');}
    }catch{errorText=L('Chưa đọc được chính sách của ví demo. Hãy thử lại; chưa có giao dịch nào hoàn tất.','The demo partner policy is unavailable. Retry; no payment has completed.');phase='ERROR';}
    finally{inFlight=false;render();}
  }
  function quickScreen(screen) {
    screen.append(heading(entryResult?.question || L('Bạn đang chuyển tiền cho mục đích gì?','What is this payment for?')));
    const text=field(L('Mô tả ngắn nếu cần','Add a short description if useful'),'sim-screen-text',screeningText,'textarea');
    text.querySelector('textarea').maxLength=2000;screen.append(text);
    const choices=E('div','','purpose-choices');
    for(const [key,vi,en] of [['daily','Sinh hoạt / trả tiền ăn','Daily expenses / meal'],['family','Chuyển cho người thân','Family'],['purchase','Mua hàng','Shopping'],['work','Công việc / tuyển dụng','Work / recruitment'],['investment','Đầu tư','Investment'],['other','Khác','Other']]) {
      choices.append(button(L(vi,en),()=>{purposeChoice=key;screeningText=byId('sim-screen-text').value;void routeEntry();},'secondary'));
    }
    screen.append(choices,button(L('Nhờ AI xem tình huống','Ask AI about this situation'),()=>{screeningText=byId('sim-screen-text').value;void routeEntry({help:true});}));
    if(entryResult?.can_skip)screen.append(button(L('Bỏ qua câu hỏi tùy chọn','Skip the optional question'),()=>void routeEntry({skip:true}),'ghost'));
  }
  function partnerWarning(screen) {
    const blocked=partnerContext?.payment_status==='blocked';
    screen.append(heading(blocked?L('Đối tác đã chặn giao dịch','The partner blocked this payment'):L('Cảnh báo từ đối tác','Payment partner warning')),
      E('p',partnerContext?.warning_message || L('Hãy xác minh qua đối tác.','Verify with the partner.'),'intervention-message warning'),
      E('p',blocked?L('Bạn vẫn có thể tìm hiểu yêu cầu cùng ScamMind. Để xử lý việc chặn, hãy xác minh qua đối tác.','ScamMind can help you understand the request. Contact the partner independently about its block.'):L('Cùng làm rõ yêu cầu và chọn cách kiểm chứng độc lập.','Understand the request and choose an independent way to verify it.'),'muted'),
      button(L('Tìm hiểu tình huống cùng ScamMind','Understand the situation with ScamMind'),()=>void routeEntry({help:true})),
      button(L('Dừng giao dịch','Cancel payment'),()=>void finish('cancelled'),'secondary'));
  }
  function consentScreen(screen) {
    screen.append(heading(L('Cùng làm rõ tình huống','Understand your situation')),
      E('p',L('ScamMind dùng AI xử lý nội dung bạn chia sẻ và lưu phiên để xem lại. Bạn có thể xóa trong lịch sử. Không gửi mật khẩu hoặc mã xác thực.','ScamMind uses AI to process what you share and stores the session for later review. Delete it from history. Do not share passwords or security codes.')));
    const label=E('label','','share-permission'),input=E('input');input.type='checkbox';input.id='sim-ai-consent';
    label.append(input,E('span',L('Tôi đồng ý xử lý và lưu nội dung phiên này.','I agree to this session processing and storage.')));
    const reportLabel=E('label','','share-permission'),reportInput=E('input');reportInput.type='checkbox';reportInput.id='sim-partner-consent';
    reportLabel.append(reportInput,E('span',L('Cho ví demo nhận báo cáo ngữ cảnh (tùy chọn).','Share contextual intelligence with the demo partner (optional).')));
    const proceed=button(L('Chia sẻ và nhận hỗ trợ','Share and get help'),()=>{
      if(!input.checked)return;aiConsent=true;partnerConsent=reportInput.checked;void send('',{initial:true,share:shareInitial});
    });proceed.disabled=true;input.onchange=()=>{proceed.disabled=!input.checked;};
    screen.append(label,reportLabel,proceed,button(L('Không chia sẻ','Do not share'),()=>void finish('declined'),'ghost'));
  }
  function recipient(screen) {
    screen.append(heading(L('Chuyển tiền', 'Send money')));
    const search = field(L('Tìm người nhận', 'Find recipient'), 'sim-search', '', 'search');
    const input = search.querySelector('input');
    input.placeholder = L('Tên hoặc mã người nhận mẫu', 'Name or demo recipient reference');
    screen.append(search, E('p', L('Chuyển đến ví hoặc ngân hàng', 'Send to a wallet or bank'), 'muted'));
    const choice = button(scenario.recipient, () => goto('TRANSFER_FORM'), 'recipient');
    choice.prepend(E('span', scenario.recipient.charAt(0), 'avatar'));
    choice.append(E('small', scenario.reference || 'DEMO •• 2026'));
    input.oninput = () => {choice.hidden = !scenario.recipient.toLowerCase().includes(input.value.toLowerCase());};
    screen.append(choice, E('p', L('Ví demo độc lập · không phải ứng dụng MoMo chính thức.', 'Independent demo wallet · not an official MoMo app.'), 'muted'));
  }

  function transferForm(screen) {
    screen.append(heading(L('Chuyển tiền đến', 'Send money to')));
    const recipientCard=E('section','','recipient-card');
    const identity=E('div','','recipient-identity');
    const name=E('div');name.append(E('strong',scenario.recipient),E('small',scenario.reference || 'DEMO •• 2026'));
    identity.append(E('span',scenario.recipient.charAt(0),'avatar'),name);
    recipientCard.append(identity,E('p',scenario.recipient_status==='reported'
      ?L('Đối tác ghi nhận báo cáo về người nhận','Partner reports exist for this recipient')
      :L('Chưa có báo cáo trong dữ liệu mẫu · không xác nhận an toàn','No reports in sample data · not a safety confirmation'),'receiver-status'));
    screen.append(recipientCard);
    const form = E('form', '', 'phone-form');
    const amount = field(L('Số tiền (VND)', 'Amount (VND)'), 'sim-amount', transaction.amount, 'number');
    amount.querySelector('input').min = '1';
    amount.querySelector('input').max = '25000000';
    amount.querySelector('input').required = true;
    const purpose = field(L('Nội dung chuyển tiền', 'Transfer note'), 'sim-purpose', transaction.purpose);
    purpose.querySelector('input').maxLength = 2000;
    form.append(amount, purpose);
    const next = button(L('Tiếp tục', 'Continue'), () => {});
    next.type = 'submit';
    form.append(next);
    form.onsubmit = event => {
      event.preventDefault();
      transaction.amount = Number(byId('sim-amount').value);
      transaction.purpose = byId('sim-purpose').value.trim();
      goto('TRANSFER_REVIEW');
    };
    screen.append(form, E('p', L('Phí · 0 ₫', 'Fee · 0 VND'), 'muted'),
      button(L('Chọn lại người nhận', 'Choose another recipient'), () => goto('SELECT_RECIPIENT'), 'ghost'));
  }
  function review(screen) {
    screen.append(heading(L('Thanh toán an toàn', 'Review your payment')));
    const receipt = E('div', '', 'payment-receipt');
    receipt.append(E('h3', L('Chuyển tiền', 'Transfer')), E('strong', currency(transaction.amount), 'transfer-amount'));
    const facts = E('dl', '', 'transfer-facts');
    for (const [title, value] of [[L('Người nhận', 'Recipient'), scenario.recipient],
      [L('Nội dung', 'Note'), transaction.purpose || '—'], [L('Phí', 'Fee'), currency(0)]]) {
      facts.append(E('dt', title), E('dd', value));
    }
    receipt.append(facts);screen.append(receipt);
    const source = E('div', '', 'payment-source');
    source.append(E('strong', L('Ví demo', 'Demo wallet')), E('span', currency(25000000)));
    screen.append(source);
    if (conversation) {
      const label = E('label', '', 'share-permission');
      const checkbox = E('input');checkbox.type='checkbox';checkbox.id='sim-share';checkbox.checked=shareInitial;
      checkbox.onchange=()=>{shareInitial=checkbox.checked;};
      label.append(checkbox,E('span',L('Chia sẻ hội thoại mẫu khi tôi yêu cầu AI kiểm tra', 'Share the sample conversation when I request an AI check')));
      const preview=E('details');preview.append(E('summary',L('Đọc trước nội dung', 'Read the text first')),E('p',conversation));
      screen.append(label,preview);
    }
    const actions=E('div','','phone-actions');
    actions.append(button(L('Xác nhận', 'Confirm'),()=>void routeEntry({help:shareInitial})),
      button(L('Nhờ ScamMind kiểm tra', 'Ask ScamMind to check'),()=>void routeEntry({help:true}),'secondary'),
      button(L('Sửa giao dịch', 'Edit payment'),()=>{attemptToken='';entryResult=null;partnerContext=null;goto('TRANSFER_FORM');},'ghost'));
    screen.append(actions);
  }

  function intervention(screen) {
    screen.append(heading('ScamMind', L('Cùng kiểm chứng trước khi quyết định', 'Reflect and verify before deciding')));
    if (partnerContext?.payment_status === 'blocked') screen.append(E('p', L('Đối tác đang chặn giao dịch. ScamMind không thể mở chặn.', 'The partner has blocked this payment. ScamMind cannot unblock it.'), 'alert error'));
    if (!result) {
      screen.append(E('p', L('Không cần hỏi thêm ở bước kiểm tra nhanh. Đây không phải xác nhận giao dịch an toàn.', 'No further quick-screen questions are needed. This is not a payment safety verdict.')));
    } else {
      const message=E('div','','intervention-message message-content');A.renderMessage(message,result.response?.message || '');
      if(result.decision?.risk_level==='high')message.classList.add('warning');screen.append(message);
      for(const item of result.response?.verification_checklist || [])screen.append(E('p',item,'verification-line'));
    }
    if (phase === 'DECISION' || result?.status === 'completed') {
      const actions=E('div','','phone-actions');
      actions.append(button(L('Tạm hoãn để xác minh','Pause to verify'),()=>void finish('paused')));
      if(partnerContext?.payment_status!=='blocked' && partnerContext?.mandatory_control!=='verify_with_partner') {
        actions.append(button(L('Quay lại thanh toán','Return to payment'),()=>void finish('completed'),'secondary'));
      } else screen.append(E('p',L('Liên hệ đối tác qua kênh chính thức để xử lý kiểm soát thanh toán.', 'Contact the partner through an official channel about its payment control.'),'muted'));
      actions.append(button(L('Dừng giao dịch','Cancel payment'),()=>void finish('cancelled'),'ghost'));
      screen.append(actions);
      if (!result) screen.append(button(L('Tôi vẫn muốn AI hỗ trợ','I still want AI help'),()=>void routeEntry({help:true}),'ghost'));
      else if(result.status==='active') {
        screen.append(button(L('Tôi có thông tin mới hoặc muốn hỏi tiếp','Add context or ask a follow-up'),()=>{answer='';goto('COGNITIVE_INTERVENTION');},'ghost'));
        for(const question of result.response?.suggested_questions || [])screen.append(button(question,()=>{answer=question;goto('COGNITIVE_INTERVENTION');byId('sim-answer').focus();},'secondary'));
      }
      return;
    }
    const form=E('form','','phone-form');
    const group=field(L('Câu trả lời của bạn','Your response'),'sim-answer',answer,'textarea');
    const input=group.querySelector('textarea');input.maxLength=64000;input.required=true;input.oninput=()=>{answer=input.value;};
    const submit=button(L('Gửi câu trả lời','Send response'),()=>{});submit.type='submit';
    form.append(group,submit);form.onsubmit=e=>{e.preventDefault();void send(input.value);};screen.append(form);
    for(const reply of result?.response?.quick_replies || []) screen.append(button(reply,()=>{input.value=answer=reply;input.focus();},'secondary'));
    if(result?.response?.optional_evidence_reason)screen.append(button(L('Chia sẻ bằng chứng text','Share text evidence'),()=>goto('EVIDENCE_UPLOAD'),'secondary'));
    screen.append(button(L('Không chia sẻ thêm','Decline further sharing'),()=>void send('',{decline:true}),'ghost'),
      button(L('Xem khuyến nghị','Review guidance'),()=>goto('DECISION'),'ghost'));
  }

  function evidence(screen) {
    screen.append(heading(L('Bổ sung bằng chứng', 'Add evidence'),
      result?.response?.optional_evidence_reason || L('Tự nguyện chia sẻ phần liên quan để có thêm ngữ cảnh.', 'Optionally share relevant details to provide context.')));
    const form = E('form', '', 'phone-form');
    const group = field(L('Nội dung hội thoại', 'Conversation text'), 'sim-evidence', evidenceDraft, 'textarea');
    const input = group.querySelector('textarea');
    input.required = true;
    input.oninput = () => { evidenceDraft = input.value; };
    form.append(group);
    if (translated(scenario.evidence)) form.append(button(L('Điền bằng chứng mẫu', 'Fill sample evidence'), () => {
      input.value = evidenceDraft = translated(scenario.evidence);
      input.focus();
    }, 'secondary'));
    const submit = button(L('Chia sẻ & phân tích lại', 'Share & reassess'), () => {});
    submit.type = 'submit';
    form.append(submit);
    form.onsubmit = event => { event.preventDefault(); void send('', {external: input.value}); };
    screen.append(form, button(L('Bỏ qua', 'Skip'), () => goto('COGNITIVE_INTERVENTION'), 'ghost'));
  }
  async function finish(value) {
    if(inFlight)return;
    if(!attemptToken){errorText=L('Hãy xác nhận giao dịch trước.','Confirm the payment first.');goto('TRANSFER_REVIEW');return;}
    inFlight=true;render();
    try {
      const actions={completed:'complete',unassessed:'complete',paused:'pause',cancelled:'cancel',declined:'decline'};
      const response=await request('/v1/demo/payment-outcome',{method:'POST',body:JSON.stringify({attempt_token:attemptToken,action:actions[value] || 'end',session_id:entry?.id || null})});
      outcome=response.outcome;partnerContext={...partnerContext,payment_status:response.partner_payment_status};
      if(response.outcome_status_url)window.ScamMindAPI.trackPersistence(response.outcome_status_url,entry.token,{persistence:'pending'});
      phase='TRANSFER_OUTCOME';persist();
    }catch{errorText=L('Chưa xác nhận được trạng thái của ví demo. Giao dịch chưa hoàn tất.','The demo partner has not confirmed the outcome. Payment is not complete.');phase='ERROR';}
    finally{inFlight=false;render();}
  }
  function outcomeScreen(screen) {
    const names = {
      completed_in_demo: L('Đã hoàn thành trong ví demo', 'Completed in the demo wallet'),
      partner_blocked:L('Đối tác vẫn chặn giao dịch','The partner still blocks this payment'),
      partner_verification_required:L('Cần xác minh qua đối tác','Partner verification is required'),
      paused_by_demo_partner_policy:L('Ví demo tạm hoãn để xác minh','Demo partner paused for verification'),
      user_paused:L('Bạn đã tạm hoãn','You paused the payment'),
      user_cancelled:L('Bạn đã dừng giao dịch','You cancelled the payment'),
      user_declined_assistance:L('Bạn đã từ chối hỗ trợ thêm','You declined further assistance'),
      assistance_ended:L('Đã kết thúc hỗ trợ','Assistance ended'),
      paused: L('Đã tạm hoãn để xác minh', 'Paused for verification'),
      cancelled: L('Giao dịch mô phỏng đã hủy', 'Simulated transfer cancelled'),
      unassessed: L('Mô phỏng hoàn thành · chưa đánh giá', 'Simulation complete · unassessed')
    };
    screen.append(heading(names[outcome] || L('Phiên mô phỏng kết thúc', 'Simulation ended')),
      E('p', currency(transaction.amount), 'transfer-amount'),
      E('p', L('Trải nghiệm này đã kết thúc. Bạn có thể thử một tình huống khác.', 'This experience has ended. You can try another situation.'), 'muted'),
      button(L('Trải nghiệm lại', 'Replay'), () => reset(scenario.id)));
  }
  async function request(path, options = {}) {
    return window.ScamMindAPI.request(path, options, entry?.token || '');
  }
  function received(payload) {
    result = payload.state;
    entry.pending = null;
    const level = result.context_level;
    if (evolution.at(-1) !== level) evolution.push(level);
    if (!['storage_unavailable', 'service_busy'].includes(payload.error)) answer = evidenceDraft = '';
    if (payload.error) {
      const reasons = {
        context_limit: L('Nội dung vượt giới hạn xử lý. Hãy mở phiên mới với nội dung ngắn hơn.', 'Context limit reached. Start a new chat with shorter input.'),
        quota_exceeded: L('Đã đạt giới hạn ngân sách AI. Vui lòng thử lại sau.', 'AI budget limit reached. Please try later.'),
        provider_timeout: L('AI phản hồi quá thời gian cho phép. Bạn có thể gửi lượt mới.', 'The AI response timed out. You can submit a new turn.'),
        queue_busy: L('Hệ thống đang bận. Nội dung vẫn còn; hãy thử gửi lại sau ít giây.', 'The system is busy. Your input is preserved; try again shortly.'),
        storage_unavailable: L('Chưa đồng bộ được dữ liệu. Hãy giữ nội dung để kiểm tra lại.', 'Data has not synced. Keep your input and check again.')
      };
      errorText = reasons[payload.error_code || payload.error] || L('Phản hồi AI chưa đạt yêu cầu kiểm tra. Bạn có thể gửi lượt mới.', 'The AI response did not pass validation. You can submit a new turn.');
      phase = 'ERROR';
    } else phase = result.status === 'completed' || result.decision?.terminal ? 'DECISION' : 'COGNITIVE_INTERVENTION';
    persist();
  }
  async function send(text, {initial = false, share = false, external = '', decline = false} = {}) {
    if(!entry && (!aiConsent || !attemptToken)){goto('AI_CONSENT');return;}
    if (inFlight || entry?.pending || (!initial && !text.trim() && !external.trim() && !decline)) return;
    inFlight = true;
    errorText = '';
    goto('AI_PROCESSING');
    try {
      if (!entry) {
        const created = await request('/v1/demo/sessions', {
          method: 'POST',
          body: JSON.stringify({attempt_token:attemptToken,consent:aiConsent,partner_consent:partnerConsent})
        });
        entry = {id: created.state.session_id, token: created.access_token, view: 'sandbox'};
        result = created.state;
        evolution = [created.state.context_level];
        const url = new URL(location.href);
        if (url.searchParams.has('scenario')) {
          url.searchParams.delete('scenario');
          history.replaceState(history.state, '', url);
        }
        window.scamInitialScenario = null;
      }
      entry.pending = crypto.randomUUID();
      persist();
      const input = {
        revision: result.revision, request_id: entry.pending, language: window.scamLocale,
        text: initial ? (screeningText || ({daily:L('Tôi trả tiền sinh hoạt.','I am paying daily expenses.'),family:L('Tôi chuyển cho người thân.','I am paying family.'),purchase:L('Tôi mua hàng.','I am buying something.'),work:L('Mục đích là công việc hoặc tuyển dụng.','This concerns work or recruitment.'),investment:L('Mục đích là đầu tư.','This concerns an investment.'),other:L('Tôi muốn làm rõ tình huống.','I want to clarify this situation.')}[purposeChoice]) || L('Tôi muốn kiểm tra hoàn cảnh của yêu cầu chuyển tiền này.','I want to understand the circumstances of this payment request.')) : text,
        external_conversation: initial && share ? conversation : external, decline
      };
      received(await request('/v1/sessions/' + entry.id + '/messages', {method: 'POST', body: JSON.stringify(input)}));
    } catch (error) {
      if (entry?.pending && ([400, 403, 404, 413, 422, 429].includes(error.status) || error.code === 'service_busy')) entry.pending = null;
      const messages = {
        403: L('Yêu cầu bị từ chối. Hãy tải lại trang và thử lại.', 'The request was rejected. Reload the page and try again.'),
        404: L('Phiên đã hết hạn. Chọn Làm lại để mở phiên mới.', 'The session expired. Choose Replay to start again.'),
        409: L('Phiên vừa thay đổi. Kiểm tra lượt trước để đồng bộ.', 'The session changed. Check the previous turn to sync.'),
        422: L('Dữ liệu hoặc lượt demo chưa hợp lệ. Kiểm tra giao dịch hoặc chọn Làm lại.', 'Check the payment or choose Replay; the demo receipt may have expired.'),
        429: L('Đã đạt giới hạn sử dụng. Hãy thử lại sau.', 'Rate limit reached. Try again later.')
      };
      errorText = messages[error.status] || L('Dịch vụ tạm thời chưa hoàn tất yêu cầu. Kiểm tra lượt trước khi gửi lại.', 'The request did not finish. Check the previous turn before resubmitting.');
      if (error.code === 'service_busy') errorText = L('Hệ thống đang bận. Nội dung vẫn còn; hãy gửi lại sau ít giây.', 'The system is busy. Your input is preserved; try again shortly.');
      if (error.status === 429 && error.retryAfter) {
        errorText = L('Đã đạt giới hạn sử dụng. Vui lòng thử lại sau khoảng ', 'Usage limit reached. Try again in about ')
          + error.retryAfter + L(' giây.', ' seconds.');
      }
      phase = error.status === 429 ? 'RATE_LIMITED' : 'ERROR';
      persist();
    } finally {
      inFlight = false;
      render();
    }
  }
  async function checkPending() {
    if (!entry?.pending || inFlight) return;
    inFlight = true;
    render();
    try {
      const response = await window.ScamMindAPI.waitForTurn(
        '/v1/sessions/' + entry.id + '/requests/' + entry.pending, entry.token);
      if (response.status === 'complete') received(response.result);
      else if (response.status === 'not_found') {
        result = (await request('/v1/sessions/' + entry.id)).state;
        entry.pending = null;
        phase = result.revision ? 'COGNITIVE_INTERVENTION' : 'TRANSFER_REVIEW';
        persist();
      } else errorText = L('Lượt trước vẫn đang xử lý.', 'The previous turn is still processing.');
    } catch {
      errorText = L('Chưa đọc được trạng thái. Hãy kiểm tra lại sau.', 'Could not retrieve status. Check again later.');
    } finally { inFlight = false; render(); }
  }
  async function open(saved) {
    if (inFlight) return;
    reset(saved.scenarioId || 'custom');
    entry = saved;
    inFlight = true;
    render();
    try {
      result = (await request('/v1/sessions/' + entry.id)).state;
      attemptToken=saved.attemptToken || '';entryResult=saved.entryResult || null;
      partnerContext=result.input.partner_context || null;
      aiConsent=true;partnerConsent=result.input.partner_consent;
      transaction = {...result.input.transaction};
      scenario = {...scenario, trigger: result.input.trigger};
      evolution = [...(entry.evolution || [result.context_level])];
      if (evolution.at(-1) !== result.context_level) evolution.push(result.context_level);
      outcome = entry.simulationOutcome || '';
      phase = entry.pending ? 'ERROR' : outcome ? 'TRANSFER_OUTCOME'
        : result.status === 'completed' || result.decision?.terminal ? 'DECISION' : result.revision ? 'COGNITIVE_INTERVENTION' : 'TRANSFER_REVIEW';
      errorText = entry.pending ? L('Có lượt chưa xác nhận. Kiểm tra trạng thái để tiếp tục.', 'An unconfirmed turn needs a status check.') : '';
      persist();
      if (entry.pending) {
        inFlight = false;
        await checkPending();
      }
    } catch (error) {
      phase = 'ERROR';
      errorText = L('Chưa mở được phiên. Hãy thử lại hoặc chọn Làm lại.', 'Could not open the session. Try again or choose Replay.');
      if (error.status === 404) {
        write('scammind.history.v2.' + entry.id, null);
        entry = null;
        persist();
      }
    } finally { inFlight = false; render(); }
  }
  async function remove() {
    if (!entry || inFlight) return;
    inFlight = true;
    render();
    try {
      await request('/v1/sessions/' + entry.id, {method: 'DELETE'});
      write('scammind.history.v2.' + entry.id, null);
      inFlight = false;
      reset(scenario.id);
    } catch {
      errorText = L('Chưa xóa được phiên. Hãy thử lại.', 'Could not delete the session. Please try again.');
      phase = 'ERROR';
    } finally { inFlight = false; render(); }
  }
  function renderAssessment() {
    byId('sim-assessment-panel').hidden = !result;
    if (result) A.render(byId('sim-assessment'), result, evolution);
    byId('sim-delete').hidden = !entry;
    byId('sim-delete').disabled = inFlight;
  }
  function render() {
    if (!initialized) return;
    byId('sim-replay').disabled = inFlight;
    const selector = byId('sim-mobile-scenario');
    selector.disabled = inFlight;
    selector.replaceChildren();
    for (const value of window.ScamMindScenarios) {
      const option = E('option', translated(value.name));
      option.value = value.id;
      option.selected = value.id === scenario.id;
      selector.append(option);
    }
    byId('sim-role').textContent = translated(scenario.role);
    const recipientLabel = {
      known: L('Người nhận đã lưu trong dữ liệu mẫu', 'Recipient saved in sample data'),
      unknown: L('Chưa có thông tin độc lập về người nhận', 'No independent recipient information'),
      reported: L('Có báo cáo mẫu về người nhận', 'Sample reports exist for this recipient')
    }[transaction.recipient_status];
    const paymentLabel = {
      allowed: L('Đối tác chưa chặn', 'No partner block'),
      warning: L('Đối tác có cảnh báo', 'Partner warning'),
      blocked: L('Đối tác đang chặn', 'Partner block in place')
    }[partnerContext?.payment_status || scenario.payment_status];
    byId('sim-known').textContent = [currency(transaction.amount), recipientLabel,
      transaction.purpose ? L('Nội dung đã nhập: ', 'Entered note: ') + transaction.purpose : L('Chưa có nội dung chuyển tiền', 'No payment note'),
      paymentLabel].join(' · ');
    const stage = inFlight ? L('Đang xử lý yêu cầu thực.','Processing the actual request.') :
      outcome ? L('Đối tác demo xác nhận outcome; không phải bằng chứng ngăn chặn lừa đảo.','The demo partner confirms an outcome, not prevented fraud.') :
      result?.decision ? ({context_acquisition:L('Làm rõ một điểm có thể thay đổi hướng dẫn.','Clarifying a point that can change guidance.'),cognitive_pause:L('Giải thích căn cứ và khuyến khích tạm dừng.','Explaining grounded cues and encouraging a pause.'),independent_verification:L('Hướng dẫn kiểm chứng qua nguồn độc lập.','Guiding independent verification.'),active_reflection:L('Cùng xem lại căn cứ tin tưởng đã chia sẻ.','Reflecting on the stated basis for trust.')}[result.decision.intervention_strategy] || L('Hỗ trợ theo thông tin thực sự được chia sẻ.','Helping with the information actually shared.')) :
      entryResult?.status==='QUICK_SCREEN' ? L('Một câu hỏi tùy chọn; chưa gọi AI.','One optional screen; no AI call yet.') :
      ['NOT_REQUIRED','SCREEN_COMPLETE'].includes(entryResult?.status) ? L('Không cần hỏi thêm; không phải xác nhận an toàn.','No more questions needed; not a safety verdict.') :
      L('Chưa can thiệp. Chỉ gọi AI khi người dùng cần hỗ trợ và đồng ý.','No intervention yet. AI is used only when needed and consented.');
    byId('sim-contribution').textContent=stage;
    const cards=byId('sim-scenarios');cards.replaceChildren();
    for(const item of window.ScamMindScenarios){const card=button(translated(item.name),()=>reset(item.id),'secondary');card.dataset.scenario=item.id;card.setAttribute('aria-pressed',String(item.id===scenario.id));cards.append(card);}
    const suggestions = byId('sim-suggestions');
    suggestions.replaceChildren();
    if (phase === 'COGNITIVE_INTERVENTION') {
      for (const suggestion of scenario.answers || []) suggestions.append(button(translated(suggestion), () => {
        answer = translated(suggestion);
        byId('sim-answer').value = answer;
        byId('sim-answer').focus();
      }, 'secondary'));
    }
    const screen = byId('phone-screen');
    screen.replaceChildren();
    screen.dataset.phase = phase;
    const renderers = {
      WALLET_HOME: wallet, SELECT_RECIPIENT: recipient, TRANSFER_FORM: transferForm,
      TRANSFER_REVIEW: review, COGNITIVE_INTERVENTION: intervention,
      DECISION: intervention, EVIDENCE_UPLOAD: evidence, TRANSFER_OUTCOME: outcomeScreen
      ,QUICK_SCREEN:quickScreen,PARTNER_WARNING:partnerWarning,AI_CONSENT:consentScreen
    };
    if (inFlight) {
      const loading = E('div', '', 'phone-loading');
      loading.setAttribute('role', 'status');
      loading.append(E('span', '', 'loading-ring'), E('h2', L('Đang kiểm tra', 'Checking your situation')));
      screen.append(loading);
    } else if (phase === 'ERROR' || phase === 'RATE_LIMITED') {
      screen.append(heading(L('Kiểm tra chưa hoàn tất', 'Check not completed')), E('p', errorText, 'alert error'));
      if (entry?.pending) screen.append(button(L('Kiểm tra lượt trước', 'Check previous turn'), () => void checkPending()));
      else screen.append(button(L('Thử lại', 'Try again'), () => goto(result?.revision ? 'COGNITIVE_INTERVENTION' : 'TRANSFER_REVIEW')));
      screen.append(button(L('Làm lại', 'Replay'), () => reset(scenario.id), 'ghost'));
    } else renderers[phase]?.(screen);
    renderAssessment();
  }
  function init(id) {
    if (!initialized) {
      initialized = true;
      // Reserve the actual toolbar height, including translated labels and font loading.
      const page = byId('simulator');
      const heading = page.querySelector('.page-heading');
      if ('ResizeObserver' in window && heading) {
        new ResizeObserver(() => {
          const height = heading.getBoundingClientRect().height;
          if (height > 0) page.style.setProperty('--simulator-controls-height', `${height}px`);
        }).observe(heading);
      }
      byId('sim-replay').onclick = () => reset(scenario.id);
      byId('sim-mobile-scenario').onchange = () => reset(byId('sim-mobile-scenario').value);
      byId('sim-delete').onclick = () => void remove();
      reset(id || 'cold');
      if (!id) {
        try {
          // reset intentionally clears only simulator pointer, so read the saved record first in app startup.
          const saved = window.scamSimulatorRestore;
          if (saved) void open(saved);
        } catch { /* Remain at the wallet home when a stored record is invalid. */ }
      }
    }
    render();
  }
  return {init, render, open, isBusy: () => inFlight, getPhase: () => phase};
})();
