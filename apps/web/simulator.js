window.ScamMindSimulator = (() => {
  const A = window.ScamMindAssessment;
  const E = A.element;
  const L = A.text;
  const {icon} = window.ScamMindUI;
  const storageKey = 'scammind.simulator.v1';
  const historyPrefix = 'scammind.simulator.history.v1.';
  const legacyHistoryPrefix = 'scammind.history.v2.';
  const historyRecords = new Map();
  const confirmationFeedbackMs = 900;
  const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)');
  const featuredScenarios = new Map([
    ['legitimate', {
      title: ['Chia tiền ăn với bạn', 'Split a meal with a friend'],
      hint: ['Xác nhận và xem biên nhận.', 'Confirm and see the receipt.']
    }],
    ['cold', {
      title: ['Đóng phí nhận việc', 'Pay a recruitment fee'],
      hint: ['Hỏi ScamMind về khoản phí.', 'Ask ScamMind about the fee.']
    }],
    ['yellow', {
      title: ['Người lạ nhờ chuyển tiền', 'A stranger asks for money'],
      hint: ['Kiểm tra trước khi chuyển.', 'Check before sending.']
    }],
    ['risk', {
      title: ['Khoản chuyển khác thường', 'An unusual transfer'],
      hint: ['Ví yêu cầu kiểm tra.', 'The wallet requires a review.']
    }],
    ['held', {
      title: ['Ví tạm giữ giao dịch', 'The wallet holds a transfer'],
      hint: ['Xem cách xác nhận lại.', 'See how to confirm again.']
    }],
    ['blocked', {
      title: ['Ví chặn giao dịch', 'The wallet blocks a transfer'],
      hint: ['Hỏi ScamMind nếu cần.', 'Ask ScamMind if you need help.']
    }]
  ]);

  async function finishFeedback(startedAt) {
    const remaining = confirmationFeedbackMs - (performance.now() - startedAt);
    if (remaining > 0) await new Promise(resolve => setTimeout(resolve, remaining));
  }
  const phases = new Set(['RECIPIENT_PICKER', 'TRANSFER_FORM', 'TRANSFER_REVIEW',
    'QUICK_SCREEN', 'PARTNER_WARNING', 'SECURITY_REVIEW', 'AUTHORIZATION_PENDING',
    'AI_PROCESSING', 'COGNITIVE_INTERVENTION', 'EVIDENCE_UPLOAD', 'DECISION',
    'TRANSFER_OUTCOME', 'ERROR', 'RATE_LIMITED']);
  let scenario = window.ScamMindScenarios[0];
  let phase = 'TRANSFER_FORM';
  let transaction = {};
  let transferDraft = null;
  let conversation = '';
  let entry = null;
  let savedReceipt = null;
  let result = null;
  let evolution = [];
  let errorText = '';
  let inFlight = false;
  let confirmingPayment = false;
  let outcome = '';
  let answer = '';
  let evidenceDraft = '';
  let initialized = false;
  let attemptToken = '';
  let entryResult = null;
  let partnerContext = null;
  let payment = null;
  let showExtraScenarios = false;
  let recipientType = '';
  let startFromRisk = false;
  let retryOutcome = '';
  let purposeChoice = null;
  let screeningText = '';
  let screeningDraft = '';
  let shareInitial = false;
  window.addEventListener('scammind-text', event => {
    if (!inFlight || !entry?.pending || !event.detail.path.endsWith('/' + entry.pending)) return;
    let draft = byId('sim-live-response');
    if (!draft) {
      draft = E('p', '', 'bubble'); draft.id = 'sim-live-response';
      (byId('sim-inline-panel') || byId('phone-screen')).append(draft);
    }
    draft.textContent = event.detail.text;
  });

  const translated = value => Array.isArray(value) ? value[window.scamLocale === 'en' ? 1 : 0] : value || '';
  const scenarioName = item => translated(featuredScenarios.get(item.id)?.title || item.name);
  const byId = id => document.getElementById(id);
  const currency = value => new Intl.NumberFormat(window.scamLocale === 'en' ? 'en-US' : 'vi-VN',
    {style: 'currency', currency: 'VND', maximumFractionDigits: 0}).format(value);
  function write(key, value) {
    try {
      if (value === null) localStorage.removeItem(key);
      else localStorage.setItem(key, JSON.stringify(value));
      return true;
    } catch { return false; }
  }
  function parse(raw) {
    try { return JSON.parse(raw); }
    catch { return null; }
  }
  function read(key) {
    try { return parse(localStorage.getItem(key)); }
    catch { return null; }
  }
  function loadHistory() {
    try {
      for (const key of Object.keys(localStorage)) {
        const legacy = key.startsWith(legacyHistoryPrefix);
        if (!legacy && !key.startsWith(historyPrefix)) continue;
        const saved = read(key);
        if (saved?.view !== 'sandbox' || key !== (legacy ? legacyHistoryPrefix : historyPrefix) + saved.id) continue;
        historyRecords.set(saved.id, saved);
        if (legacy && write(historyPrefix + saved.id, saved)) write(key, null);
      }
    } catch { /* In-memory history remains available when browser storage is restricted. */ }
  }
  function forgetHistory(id) {
    historyRecords.delete(id);
    write(historyPrefix + id, null);
    if (read(storageKey)?.id === id) write(storageKey, null);
  }
  function remember(saved) {
    historyRecords.set(saved.id, saved);
    write(historyPrefix + saved.id, saved);
    write(storageKey, {id: saved.id});
  }
  function persist() {
    if (!entry) {
      if (savedReceipt) remember(savedReceipt);
      else write(storageKey, null);
      return;
    }
    entry.updatedAt = Date.now();
    entry.scenarioId = scenario.id;
    entry.evolution = evolution;
    entry.simulationOutcome = outcome;
    entry.attemptToken = attemptToken;
    entry.entryResult = entryResult;
    entry.amount = transaction.amount;
    remember(entry);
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
  function walletStatus(status = payment?.status || ((phase === 'ERROR' || phase === 'RATE_LIMITED') ? '' : scenario.payment_status)) {
    return {
      allowed: L('Cho phép xác nhận', 'Confirmation allowed'),
      review_required: L('Cần rà soát', 'Review required'),
      temporarily_held: L('Đang tạm giữ', 'Temporarily held'),
      blocked: L('Đã chặn', 'Blocked')
    }[status] || L('Chưa xác định', 'Unknown');
  }
  function receiverLabel(risk = payment?.receiver_risk || scenario.receiver_risk, interactive = false) {
    const title = {
      green: L('Chưa ghi nhận rủi ro', 'No recorded risk'),
      yellow: L('Tài khoản tiềm ẩn rủi ro', 'Potential recipient risk'),
      red: L('Tài khoản rủi ro cao', 'High-risk recipient'),
      unknown: L('Chưa có dữ liệu người nhận', 'Recipient risk unavailable')
    }[risk];
    const label = interactive ? button('', showReceiverDetails, 'ghost') : E('span');
    label.classList.add('wallet-signal');
    label.dataset.status = risk;
    label.append(icon(risk === 'green' ? 'shield' : 'info'), E('strong', title));
    if (interactive) {
      label.setAttribute('aria-haspopup', 'dialog');
      label.setAttribute('aria-controls', 'sim-risk-dialog');
      const arrow = icon('arrow');
      arrow.classList.add('wallet-signal-arrow');
      label.append(arrow);
    }
    return label;
  }
  function showReceiverDetails() {
    const risk = payment?.receiver_risk || scenario.receiver_risk;
    const details = {
      green: L('Ví chưa ghi nhận báo cáo về tài khoản mẫu này. Hãy kiểm tra với người nhận qua kênh bạn đã biết trước.', 'The wallet has no reports for this sample account. Verify with the recipient using a channel you already know.'),
      yellow: L('Ví có tín hiệu cần lưu ý. Hãy kiểm tra tên người nhận và xác minh yêu cầu chuyển tiền.', 'The wallet flagged a concern. Check the recipient name and verify the payment request.'),
      red: L('Ví đánh dấu tài khoản này có rủi ro cao. Hãy kiểm tra yêu cầu qua kênh độc lập và làm theo hướng dẫn của ví.', 'The wallet flagged this recipient as high risk. Verify the request independently and follow the wallet instructions.'),
      unknown: L('Ví chưa có thông tin về người nhận. Hãy tự xác minh danh tính trước khi chuyển tiền.', 'The wallet has no recipient information. Verify their identity before sending money.')
    }[risk];
    const dialog = byId('sim-risk-dialog');
    byId('sim-risk-content').replaceChildren(receiverLabel(risk), E('p', details),
      E('p', L('Nguồn dữ liệu: Ví mô phỏng', 'Source: Demo wallet'), 'muted'));
    const ask = button(L('Kiểm tra với ScamMind', 'Check with ScamMind'), () => {
      dialog.close();
      if (phase === 'TRANSFER_FORM') {
        const form = byId('sim-transfer-form');
        if (!form.reportValidity()) return;
        startFromRisk = true;
        form.requestSubmit();
      } else void routeEntry({help:true});
    });
    byId('sim-risk-actions').replaceChildren(ask);
    dialog.showModal();
  }
  function dock(...items) {
    const actions = byId('sim-actions');
    actions.append(...items);
    actions.hidden = false;
  }
  function dockSubmit(form, id, label) {
    form.id = id;
    const submit = button(label);
    submit.type = 'submit';
    submit.setAttribute('form', id);
    dock(submit);
    return submit;
  }
  function identity(recipient = scenario) {
    const row = E('div', '', 'recipient-identity');
    const name = E('div');
    name.append(E('strong', recipient.recipient), E('small', recipient.reference));
    row.append(E('span', recipient.recipient.charAt(0), 'avatar'), name);
    return row;
  }
  function recipientCard() {
    const card = E('div', '', 'recipient-card');
    const top = E('div', '', 'recipient-card-top');
    top.append(identity(), button(L('Đổi', 'Change'), () => {
      recipientType = scenario.recipient_type;
      goto('RECIPIENT_PICKER');
    }, 'ghost'));
    card.append(top, receiverLabel(undefined, true));
    return card;
  }
  function recipientPicker(screen) {
    const filters = E('div', '', 'recipient-filters');
    const group = field(L('Tìm người nhận mẫu', 'Find a sample recipient'), 'sim-recipient-search', '', 'search');
    const search = group.querySelector('input');
    search.placeholder = L('Tên hoặc mã tài khoản mẫu', 'Name or sample account reference');
    const list = E('div', '', 'recipient-results');
    function refresh() {
      const locale = window.scamLocale;
      const query = search.value.trim().toLocaleLowerCase(locale);
      const matches = window.ScamMindScenarios.filter(item => item.recipient_type === recipientType &&
        [item.recipient, item.reference].some(value => value.toLocaleLowerCase(locale).includes(query)));
      list.replaceChildren();
      for (const item of matches) {
        const option = button('', () => reset(item.id), 'secondary');
        option.append(identity(item), E('small', scenarioName(item)));
        list.append(option);
      }
      if (!matches.length) list.append(E('p', L('Không tìm thấy người nhận mẫu.', 'No sample recipients found.'), 'muted'));
      for (const filter of filters.children) filter.setAttribute('aria-pressed', String(filter.value === recipientType));
    }
    for (const [type, label] of [['wallet', L('Ví', 'Wallet')], ['bank', L('Ngân hàng', 'Bank')]]) {
      const filter = button(label, () => { recipientType = type; refresh(); }, 'secondary');
      filter.value = type;
      filters.append(filter);
    }
    search.oninput = refresh;
    screen.append(filters, group, list);
    refresh();
  }
  function reset(id) {
    if (inFlight) return;
    scenario = window.ScamMindScenarios.find(item => item.id === id) || window.ScamMindScenarios[0];
    transaction = {
      amount: scenario.amount, currency: 'VND', purpose: translated(scenario.purpose),
      recipient_status: scenario.recipient_status || 'unknown', new_recipient: scenario.new_recipient ?? true,
      behavioral_anomaly: Boolean(scenario.behavioral_anomaly), mandatory_warning: Boolean(scenario.mandatory_warning)
    };
    transferDraft = null;
    conversation = translated(scenario.conversation);
    entry = null;
    savedReceipt = null;
    result = null;
    evolution = [];
    errorText = outcome = answer = evidenceDraft = '';
    phase = 'TRANSFER_FORM';
    if (!featuredScenarios.has(scenario.id)) showExtraScenarios = true;
    attemptToken='';entryResult=partnerContext=null;purposeChoice=null;screeningText=screeningDraft='';
    payment = null;
    startFromRisk = false;
    retryOutcome = '';
    shareInitial=false;
    persist();
    render();
  }
  async function routeEntry({help=false,skip=false}={}) {
    if (inFlight) return;
    const startedAt = performance.now();
    const fromReview = phase === 'TRANSFER_REVIEW';
    inFlight = true;
    render();
    let startHelp = false;
    try {
      const response=await request('/v1/demo/entry',{method:'POST',body:JSON.stringify({
        scenario_id:scenario.id,attempt_token:attemptToken,amount:transaction.amount,purpose:transaction.purpose,
        purpose_choice:purposeChoice,screening_text:screeningText,skip_screening:skip,user_requested_help:help,language:window.scamLocale
      })});
      attemptToken=response.attempt_token;entryResult=response.entry;partnerContext=response.partner_context;
      payment = response.payment;
      if(entryResult.status==='QUICK_SCREEN')phase='QUICK_SCREEN';
      else if(entryResult.requires_ai){phase='AI_PROCESSING';startHelp=true;}
      else if (payment.status !== 'allowed') phase='PARTNER_WARNING';
      persist();
      if (['NOT_REQUIRED', 'SCREEN_COMPLETE'].includes(entryResult.status)) {
        inFlight = false;
        await finish('completed', startedAt);
      } else if (fromReview && !startHelp) await finishFeedback(startedAt);
    }catch{errorText=L('Chưa đọc được chính sách của ví demo. Hãy thử lại; chưa có giao dịch nào hoàn tất.','The demo partner policy is unavailable. Retry; no payment has completed.');phase='ERROR';}
    finally{inFlight=false;if(startHelp)await send('',{initial:true,share:shareInitial});else render();}
  }
  function quickScreen(screen) {
    screen.append(heading(entryResult?.question || L('Bạn chuyển tiền để làm gì?', 'What is this payment for?')));
    const choices = E('div', '', 'purpose-choices');
    for (const [key, vi, en] of [
      ['daily', 'Chi tiêu hằng ngày', 'Daily expenses'],
      ['family', 'Gửi cho người thân', 'Send to family'],
      ['purchase', 'Mua hàng', 'Shopping'],
      ['work', 'Công việc', 'Work'],
      ['investment', 'Đầu tư', 'Investment'],
      ['other', 'Khác', 'Other']
    ]) {
      choices.append(button(L(vi, en), () => {
        purposeChoice = key;
        screeningText = screeningDraft = '';
        void routeEntry();
      }, 'secondary'));
    }
    screen.append(choices);

    const form = E('form', '', 'phone-form');
    const group = field(L('Hoặc tự viết mục đích', 'Or describe your purpose'), 'sim-screen-text', screeningDraft, 'textarea');
    const input = group.querySelector('textarea');
    input.rows = 2;
    input.placeholder = L('Ví dụ: Tôi chuyển tiền để đặt cọc mua xe.', 'Example: I’m paying a deposit for a vehicle.');
    input.maxLength = 2000;
    input.required = true;
    form.append(group);
    screen.append(form);
    const submit = dockSubmit(form, 'sim-screen-form', L('Gửi mô tả', 'Send description'));
    const skip = entryResult?.can_skip ? button(L('Bỏ qua và tiếp tục', 'Skip and continue'), () => {
      screeningText = screeningDraft = '';
      purposeChoice = null;
      void routeEntry({skip:true});
    }, 'ghost') : null;
    if (skip) dock(skip);
    input.oninput = () => {
      screeningDraft = input.value;
      submit.disabled = !screeningDraft.trim();
    };
    input.oninput();
    form.onsubmit = event => {
      event.preventDefault();
      if (!screeningDraft.trim()) return;
      screeningText = screeningDraft.trim();
      purposeChoice = null;
      void routeEntry();
    };
  }
  function partnerWarning(screen) {
    const blocked = payment.status === 'blocked';
    const held = payment.status === 'temporarily_held';
    const notice = E('section', '', 'wallet-notice');
    notice.dataset.tone = blocked || held ? 'blocked' : 'warning';
    const mark = E('span', '', 'wallet-result-mark');
    mark.append(icon('info'));
    notice.append(mark, heading(
      blocked ? L('Ví đã chặn giao dịch', 'The wallet blocked this transfer')
        : held ? L('Ví tạm giữ giao dịch để kiểm tra', 'The wallet is holding this transfer for review')
          : L('Ví yêu cầu rà soát giao dịch', 'The wallet requires a transfer review'),
      partnerContext?.warning_message));
    screen.append(notice);
    if (payment.review_available) {
      screen.append(button(L('Xem bước rà soát của ví', 'See wallet review'), () => goto('SECURITY_REVIEW'), 'secondary'));
    }
    if (!entry) dock(button(L('Kiểm tra với ScamMind', 'Check with ScamMind'), () => void routeEntry({help:true})));
    else if (result?.response) dock(button(L('Xem hướng dẫn ScamMind', 'See ScamMind guidance'), () => goto('DECISION')));
    dock(button(L('Dừng giao dịch', 'Cancel transfer'), () => void finish('cancelled'), 'secondary'));
  }
  function securityReview(screen) {
    screen.append(heading(L('Rà soát của ví', 'Wallet review'),
      L('Đối chiếu người nhận qua kênh bạn đã biết. Trong demo, ví trả kết quả kiểm tra theo tình huống.', 'Verify the recipient through a channel you already know. The demo wallet returns the review result for this situation.')));
    dock(button(L('Nhận kết quả rà soát', 'Get review result'), () => void reviewPayment('partner_review')),
      button(L('Dừng giao dịch', 'Cancel transfer'), () => void finish('cancelled'), 'secondary'));
  }
  async function reviewPayment(action) {
    if (inFlight) return;
    const previous = phase;
    inFlight = true;
    errorText = '';
    render();
    try {
      const response = await request('/v1/demo/payment-review', {method:'POST', body:JSON.stringify({
        attempt_token:attemptToken, action, session_id:entry?.id || null
      })});
      payment = response.payment;
      phase = payment.status !== 'allowed' ? 'PARTNER_WARNING' :
        payment.confirmation_ready ? 'AUTHORIZATION_PENDING' : result?.response ? 'DECISION' : 'ERROR';
      if (phase === 'ERROR') {
        errorText = L('Ví đã rà soát xong. Bạn có thể thử lại hoặc kết thúc hỗ trợ.', 'Wallet review is complete. You can retry or end assistance.');
      }
      persist();
    } catch {
      errorText = L('Ví chưa xác nhận bước này. Hãy thử lại.', 'The wallet could not confirm this step. Try again.');
      phase = previous;
    } finally {
      inFlight = false;
      render();
    }
  }
  function authorize(screen) {
    screen.append(heading(L('Ví cho phép xác nhận giao dịch', 'The wallet allows confirmation')));
    review(screen, false);
    dock(button(L('Xác nhận chuyển tiền', 'Confirm transfer'), () => void finish('completed')),
      button(L('Dừng giao dịch', 'Cancel transfer'), () => void finish('cancelled'), 'secondary'));
  }
  function transferForm(screen) {
    screen.append(recipientCard());
    const form = E('form', '', 'phone-form wallet-amount');
    const amount = field(L('Số tiền (VND)', 'Amount (VND)'), 'sim-amount', transferDraft?.amount ?? transaction.amount, 'number');
    const amountInput = amount.querySelector('input');
    amountInput.min = '1';
    amountInput.max = String(scenario.balance - scenario.fee);
    amountInput.step = '1';
    amountInput.inputMode = 'numeric';
    amountInput.required = true;
    const purpose = field(L('Lời nhắn (không bắt buộc)', 'Note (optional)'), 'sim-purpose', transferDraft?.purpose ?? transaction.purpose);
    const purposeInput = purpose.querySelector('input');
    purposeInput.maxLength = 2000;
    const rememberDraft = () => { transferDraft = {amount:amountInput.value, purpose:purposeInput.value}; };
    amountInput.oninput = purposeInput.oninput = rememberDraft;
    form.append(amount, purpose);
    form.onsubmit = event => {
      event.preventDefault();
      transaction.amount = Number(amountInput.value);
      transaction.purpose = purposeInput.value.trim();
      transferDraft = null;
      goto('TRANSFER_REVIEW');
      if (startFromRisk) {
        startFromRisk = false;
        void routeEntry({help:true});
      }
    };
    screen.append(form);
    dockSubmit(form, 'sim-transfer-form', L('Xem lại giao dịch', 'Review transfer'));
  }
  function review(screen, actionable = true, compact = false) {
    const receipt = E('div', '', 'payment-receipt');
    if (compact) {
      receipt.classList.add('wallet-inline-receipt');
      receipt.append(identity(), E('strong', currency(transaction.amount + scenario.fee), 'transfer-amount'));
      screen.append(receipt);
      return;
    }
    receipt.append(E('h3', L('Tổng tiền chuyển', 'Transfer total')),
      E('strong', currency(transaction.amount + scenario.fee), 'transfer-amount'));
    const facts = E('dl', '', 'transfer-facts');
    const recipientValue = E('dd', scenario.recipient);
    recipientValue.append(E('small', scenario.reference || 'DEMO •• 2026'));
    facts.append(E('dt', L('Người nhận', 'Recipient')), recipientValue);
    if (transaction.purpose) facts.append(E('dt', L('Lời nhắn', 'Note')), E('dd', transaction.purpose));
    facts.append(E('dt', L('Số tiền chuyển', 'Transfer amount')), E('dd', currency(transaction.amount)),
      E('dt', L('Nguồn tiền', 'Funding source')), E('dd', L('Số dư ví mô phỏng', 'Demo wallet balance')),
      E('dt', L('Phí', 'Fee')), E('dd', currency(scenario.fee)));
    receipt.append(facts);
    screen.append(receipt);
    if (!actionable) return;
    if (conversation) {
      const label = E('label', '', 'share-permission');
      const checkbox = E('input');
      checkbox.type = 'checkbox';
      checkbox.id = 'sim-share';
      checkbox.checked = shareInitial;
      checkbox.onchange = () => { shareInitial = checkbox.checked; };
      label.append(checkbox, E('span', L('Gửi đoạn hội thoại mẫu cho ScamMind', 'Share the sample conversation with ScamMind')));
      const preview = E('p', conversation, 'wallet-conversation');
      screen.append(preview, label);
    }
    if (scenario.receiver_risk === 'yellow') {
      screen.append(E('p', L('Bạn nên xác minh người nhận trước khi chuyển.', 'Verify the recipient before sending.'), 'wallet-note'));
    }
    const walletHasNotice = scenario.payment_status !== 'allowed';
    const confirm = button(walletHasNotice ? L('Xem bước bảo vệ', 'View security check') : L('Xác nhận', 'Confirm'),
      () => void routeEntry());
    dock(confirm);
    if (!walletHasNotice) dock(button(L('Kiểm tra với ScamMind', 'Check with ScamMind'), () => void routeEntry({help:true}), 'secondary'));
  }

  function intervention(screen) {
    const verification = result?.response?.verification_checklist || [];
    const paymentStatus = payment?.status;
    const blocked = paymentStatus === 'blocked';
    const allowed = paymentStatus === 'allowed';
    const recommendsPause = result?.decision?.action === 'PAUSE_AND_VERIFY';
    if (!allowed) screen.append(E('p', walletStatus(paymentStatus), 'wallet-note'));
    const finalGuidance = phase === 'DECISION' || result?.status === 'completed';
    if (!result) {
      screen.append(E('p', L('Không cần hỏi thêm ở bước kiểm tra nhanh. Đây không phải xác nhận giao dịch an toàn.', 'No further quick-screen questions are needed. This is not a payment safety verdict.')));
    } else {
      const message = E('div', '', 'intervention-message message-content');
      A.renderMessage(message, result.response?.message || '');
      if (result.decision?.risk_level === 'high') message.classList.add('warning');
      screen.append(message);
    }
    if (finalGuidance) {
      if (verification.length) {
        const guidance = E('section', '', 'wallet-guidance');
        guidance.append(E('h3', L('Cách kiểm chứng', 'How to verify')));
        const steps = E('ol');
        for (const item of [...new Set(verification)].slice(0, 2)) steps.append(E('li', item));
        guidance.append(steps);
        screen.append(guidance);
      }

      function followUp(text = '') {
        answer = text;
        goto('COGNITIVE_INTERVENTION');
        byId('sim-answer').focus();
      }

      const canFollowUp = result?.status === 'active' && !result?.decision?.terminal;
      if (blocked) {
        dock(button(L('Dừng giao dịch', 'Cancel transfer'), () => void finish('cancelled')));
      } else {
        if (payment?.review_available) dock(button(L('Về bước rà soát của ví', 'Go to wallet review'), () => goto('SECURITY_REVIEW')));
        else if (allowed && !recommendsPause && !canFollowUp) dock(button(L('Về xác nhận giao dịch', 'Return to confirmation'), () => goto('AUTHORIZATION_PENDING')));
        else if (allowed && !recommendsPause && payment?.can_end_optional_assistance) {
          dock(button(L('Kết thúc hỗ trợ', 'End assistance'), () => void reviewPayment('end_optional_assistance')));
        }
        dock(button(L('Tạm hoãn', 'Pause'), () => void finish('paused'), 'secondary'));
      }
      if (canFollowUp) screen.append(button(L('Hỏi thêm', 'Ask a follow-up'), () => followUp(), 'ghost'));
      return;
    }
    const form = E('form', '', 'phone-form answer-form');
    const group = field(L('Câu trả lời của bạn', 'Your answer'), 'sim-answer', answer, 'textarea');
    const input = group.querySelector('textarea');
    input.maxLength = 64000;
    input.rows = 2;
    input.placeholder = L('Ví dụ: Họ nói tôi cần chuyển tiền trong hôm nay.', 'Example: They said I need to send the money today.');
    const replies = [...new Set(result?.response?.quick_replies || [])].filter(reply => reply.trim()).slice(0, 3);
    const options = E('div', '', 'answer-options');
    for (const reply of replies) {
      const option = button(reply, () => {
        input.value = answer = reply;
        syncAnswer();
      }, 'secondary');
      option.prepend(E('span', '', 'answer-radio'));
      option.setAttribute('aria-pressed', 'false');
      options.append(option);
    }
    form.append(options, group);
    screen.append(form);
    const submit = dockSubmit(form, 'sim-answer-form', L('Gửi câu trả lời', 'Send response'));
    function syncAnswer() {
      submit.disabled = !answer.trim();
      [...options.children].forEach((option, index) => option.setAttribute('aria-pressed', String(answer === replies[index])));
    }
    input.oninput = () => { answer = input.value; syncAnswer(); };
    syncAnswer();
    form.onsubmit = event => {
      event.preventDefault();
      if (!submit.disabled) void send(answer);
    };
    const utility = E('div', '', 'answer-utility');
    if (result?.response?.optional_evidence_reason) {
      utility.append(button(L('Thêm hội thoại', 'Add conversation'), () => goto('EVIDENCE_UPLOAD'), 'secondary'));
    }
    utility.append(button(L('Xem hướng dẫn', 'Review guidance'), () => goto('DECISION'), 'secondary'));
    utility.append(button(L('Không chia sẻ thêm', 'Prefer not to share'), () => void send('', {decline:true}), 'secondary'));
    screen.append(utility);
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
  async function finish(value, startedAt = performance.now()) {
    if(inFlight)return;
    if(!attemptToken){errorText=L('Hãy xác nhận giao dịch trước.','Confirm the payment first.');goto('TRANSFER_REVIEW');return;}
    confirmingPayment = value === 'completed';
    retryOutcome = value;
    inFlight = true;
    render();
    try {
      const actions={completed:'complete',unassessed:'complete',paused:'pause',cancelled:'cancel',declined:'decline'};
      const response=await request('/v1/demo/payment-outcome',{method:'POST',body:JSON.stringify({attempt_token:attemptToken,action:actions[value] || 'end',session_id:entry?.id || null})});
      if (confirmingPayment) await finishFeedback(startedAt);
      outcome=response.outcome;
      payment=response.payment;
      retryOutcome='';
      if(response.outcome_status_url)window.ScamMindAPI.trackPersistence(response.outcome_status_url,entry.token,{persistence:'pending'});
      phase = ['partner_blocked', 'partner_verification_required'].includes(outcome) ? 'PARTNER_WARNING' : 'TRANSFER_OUTCOME';
      if (phase === 'PARTNER_WARNING') outcome = '';
      if (!entry && outcome && response.attempt_reference) {
        savedReceipt = {id: response.attempt_reference, view: 'sandbox', scenarioId: scenario.id,
          amount: transaction.amount, simulationOutcome: outcome, updatedAt: Date.now(), payment};
      }
      persist();
    }catch{errorText=L('Chưa xác nhận được trạng thái của ví demo. Giao dịch chưa hoàn tất.','The demo partner has not confirmed the outcome. Payment is not complete.');phase='ERROR';}
    finally {
      confirmingPayment = false;
      inFlight = false;
      render();
    }
  }
  function outcomeReceipt({title, detail = '', tone = 'neutral'}) {
    const receipt = E('section', '', 'wallet-result');
    receipt.dataset.tone = tone;
    const mark = E('span', '', 'wallet-result-mark');
    mark.append(icon(tone === 'success' ? 'shield' : 'info'));
    receipt.append(mark, E('h2', title));
    if (detail) receipt.append(E('p', detail));
    const facts = E('dl', '', 'transfer-facts');
    facts.append(
      E('dt', tone === 'success' ? L('Đã chuyển', 'Sent amount') : L('Số tiền dự kiến', 'Requested amount')),
      E('dd', currency(transaction.amount), 'result-amount'),
      E('dt', L('Người nhận', 'Recipient')),
      E('dd', scenario.recipient)
    );
    receipt.append(facts);
    return receipt;
  }
  function outcomeCopy(status = outcome) {
    const states = {
      completed_in_demo: {title:L('Chuyển tiền thành công', 'Transfer complete'), tone:'success', detail:L('Ví demo đã ghi nhận giao dịch.', 'The demo wallet recorded the transfer.')},
      failed_in_demo: {title:L('Chuyển tiền thất bại', 'Transfer failed'), tone:'blocked', detail:L('Ví mô phỏng chưa ghi nhận khoản chuyển.', 'The demo wallet did not record a transfer.')},
      partner_blocked: {title:L('Giao dịch bị chặn', 'Payment blocked'), tone:'blocked', detail:partnerContext?.warning_message},
      partner_verification_required: {title:L('Cần xác minh thêm', 'Further verification needed'), tone:'warning', detail:L('Hãy liên hệ ngân hàng hoặc ví qua kênh chính thức.', 'Contact your bank or wallet through an official channel.')},
      paused_by_demo_partner_policy: {title:L('Ví đã tạm hoãn giao dịch', 'The wallet paused the payment'), tone:'warning', detail:L('Bạn có thể kiểm chứng yêu cầu trước khi quyết định.', 'You can verify the request before deciding.')},
      user_paused: {title:L('Đã tạm hoãn giao dịch', 'Payment paused'), tone:'warning'},
      user_cancelled: {title:L('Đã dừng giao dịch', 'Payment cancelled')},
      user_declined_assistance: {title:L('Đã đóng hỗ trợ', 'Assistance closed')},
      assistance_ended: {title:L('Đã kết thúc hỗ trợ', 'Assistance ended')},
      paused: {title:L('Đã tạm hoãn giao dịch', 'Payment paused'), tone:'warning'},
      cancelled: {title:L('Đã dừng giao dịch', 'Payment cancelled')},
      unassessed: {title:L('Đã kết thúc mô phỏng', 'Simulation ended')}
    };
    return Object.hasOwn(states, status) ? states[status] : {title:L('Đã kết thúc mô phỏng', 'Simulation ended')};
  }
  function legacyOutcome(value) {
    if (typeof value !== 'string' || !value.startsWith('{')) return '';
    const data = parse(value);
    return data?.source === 'mock_partner' && data.payment_owner === 'partner' &&
      typeof data.outcome === 'string' ? data.outcome : '';
  }
  function outcomeScreen(screen) {
    screen.append(outcomeReceipt(outcomeCopy()));
    dock(button(L('Về màn chuyển tiền', 'Back to transfer'), () => reset(scenario.id)));
  }
  async function request(path, options = {}) {
    return window.ScamMindAPI.request(path, options, entry?.token || '');
  }
  function received(payload) {
    result = payload.state;
    entry.pending = null;
    const level = result.context_level;
    if (evolution.at(-1) !== level) evolution.push(level);
    if (!payload.error) {
      answer = evidenceDraft = '';
    }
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
    if(!entry && !attemptToken){goto('TRANSFER_REVIEW');return;}
    if (inFlight || entry?.pending || (!initial && !text.trim() && !external.trim() && !decline)) return;
    inFlight = true;
    errorText = '';
    goto('AI_PROCESSING');
    try {
      if (!entry) {
        const created = await request('/v1/demo/sessions', {
          method: 'POST',
          body: JSON.stringify({attempt_token:attemptToken,consent:true,partner_consent:false})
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
        phase = result.status === 'completed' || result.decision?.terminal ? 'DECISION' :
          result.revision ? 'COGNITIVE_INTERVENTION' : 'ERROR';
        persist();
      } else errorText = L('Lượt trước vẫn đang xử lý.', 'The previous turn is still processing.');
    } catch {
      errorText = L('Chưa đọc được trạng thái. Hãy kiểm tra lại sau.', 'Could not retrieve status. Check again later.');
    } finally { inFlight = false; render(); }
  }
  async function open(saved) {
    if (inFlight) return;
    reset(saved.scenarioId || 'custom');
    if (!saved.token) {
      savedReceipt = saved;
      transaction.amount = saved.amount;
      outcome = saved.simulationOutcome;
      payment = saved.payment;
      goto('TRANSFER_OUTCOME');
      return;
    }
    entry = saved;
    inFlight = true;
    render();
    try {
      result = (await request('/v1/sessions/' + entry.id)).state;
      attemptToken=saved.attemptToken || '';entryResult=saved.entryResult || null;
      partnerContext=result.input.partner_context || null;
      transaction = {...result.input.transaction};
      scenario = {...scenario, trigger: result.input.trigger};
      evolution = [...(entry.evolution || [result.context_level])];
      if (evolution.at(-1) !== result.context_level) evolution.push(result.context_level);
      outcome = entry.simulationOutcome || legacyOutcome(result.outcome) ||
        (/^[a-z_]+$/.test(result.outcome || '') ? result.outcome : '');
      if (!outcome) {
        const current = await request('/v1/demo/payment-status', {method:'POST',
          body:JSON.stringify({attempt_token:attemptToken})});
        payment = current.payment;
        outcome = current.outcome || '';
      }
      phase = outcome ? 'TRANSFER_OUTCOME' : entry.pending ? 'ERROR'
        : payment?.confirmation_ready ? 'AUTHORIZATION_PENDING'
          : result.status === 'completed' || result.decision?.terminal ? 'DECISION'
            : result.response ? 'COGNITIVE_INTERVENTION' : 'ERROR';
      errorText = phase === 'ERROR' ? L('Phiên chưa có phản hồi. Bạn có thể kiểm tra lượt trước hoặc thử lại.', 'This session has no reply yet. Check the previous turn or try again.') : '';
      persist();
      if (entry.pending) {
        inFlight = false;
        await checkPending();
      }
    } catch (error) {
      phase = 'ERROR';
      errorText = error.status === 409
        ? L('Phiên thanh toán mẫu đã hết hạn. Chọn Làm lại để tạo giao dịch mới.', 'The demo payment expired. Choose Replay to start a new transfer.')
        : L('Chưa mở được phiên. Hãy thử lại hoặc chọn Làm lại.', 'Could not open the session. Try again or choose Replay.');
      if (error.status === 404) {
        forgetHistory(entry.id);
        entry = null;
        persist();
      }
    } finally { inFlight = false; render(); }
  }
  async function remove() {
    const saved = entry || savedReceipt;
    if (!saved || inFlight) return;
    inFlight = true;
    render();
    try {
      if (entry) {
        try { await request('/v1/sessions/' + entry.id, {method: 'DELETE'}); }
        catch (error) { if (error.status !== 404) throw error; }
      }
      forgetHistory(saved.id);
      inFlight = false;
      reset(scenario.id);
    } catch {
      errorText = L('Chưa xóa được phiên. Hãy thử lại.', 'Could not delete the session. Please try again.');
      phase = 'ERROR';
    } finally { inFlight = false; render(); }
  }
  function renderAssessment() {
    byId('sim-assessment-panel').hidden = !result;
    if (result) {
      const evidence = (result.evidence || []).filter(item =>
        !/^(demo-outcome-|outcome-demo_)/.test(item.source_reference) || !legacyOutcome(item.content));
      A.render(byId('sim-assessment'), {...result, evidence}, evolution);
    }
    byId('sim-delete').hidden = !(entry || savedReceipt);
    byId('sim-delete').disabled = inFlight;
  }
  function renderHistory() {
    const list = byId('sim-history-list');
    const dialog = byId('sim-history-dialog');
    list.replaceChildren();
    if (!historyRecords.size) {
      list.append(E('p', L('Chưa có giao dịch mô phỏng.', 'No simulated transfers yet.'), 'muted'));
      return;
    }
    const format = new Intl.DateTimeFormat(window.scamLocale === 'en' ? 'en-US' : 'vi-VN',
      {month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit'});
    for (const saved of [...historyRecords.values()].sort((a, b) => b.updatedAt - a.updatedAt)) {
      const item = window.ScamMindScenarios.find(value => value.id === saved.scenarioId);
      const row = E('button', '', 'history-item');
      row.type = 'button';
      row.disabled = inFlight;
      if (saved.id === (entry || savedReceipt)?.id) row.setAttribute('aria-current', 'true');
      const title = item ? scenarioName(item) : L('Mô phỏng giao dịch', 'Simulated transfer');
      const status = saved.simulationOutcome ? outcomeCopy(saved.simulationOutcome).title : L('Đang kiểm tra', 'Check in progress');
      const details = [status];
      if (Number.isFinite(saved.amount)) details.push(currency(saved.amount));
      if (Number.isFinite(saved.updatedAt)) details.push(format.format(saved.updatedAt));
      row.append(E('strong', title), E('small', details.join(' · ')));
      row.onclick = () => {
        dialog.close();
        void open(saved);
      };
      list.append(row);
    }
  }
  function renderPartnerSummary() {
    const facts = E('dl', '', 'scenario-facts');
    const risk = payment?.transaction_risk || scenario.transaction_risk;
    const riskTitle = {
      normal: L('Bình thường', 'Normal'),
      suspicious: L('Có dấu hiệu bất thường', 'Suspicious'),
      high_risk: L('Rủi ro cao', 'High risk'),
      unknown: L('Chưa xác định', 'Unknown')
    }[risk];
    const contribution = {
      QUICK_SCREEN: L('Hỏi nhanh mục đích chuyển tiền', 'Asks what the transfer is for'),
      AI_PROCESSING: L('Đang xem xét thông tin bạn cung cấp', 'Reviewing what you shared'),
      COGNITIVE_INTERVENTION: L('Làm rõ hoàn cảnh', 'Clarifies the situation'),
      EVIDENCE_UPLOAD: L('Chờ nội dung bạn chọn chia sẻ', 'Waiting for what you choose to share'),
      DECISION: L('Đưa ra hướng dẫn kiểm chứng', 'Provides verification guidance'),
      ERROR: L('Chưa hoàn tất bước đang thực hiện', 'Current step incomplete'),
      RATE_LIMITED: L('Chưa hoàn tất lượt hỗ trợ', 'Assistance incomplete')
    }[phase] || (result?.response ? L('Đã đưa ra hướng dẫn', 'Provided guidance') :
      L('Chưa mở hỗ trợ AI', 'AI assistance has not started'));
    const receiver = E('dd');
    receiver.append(receiverLabel());
    facts.append(E('dt', L('Nhãn người nhận', 'Recipient label')), receiver);
    facts.append(E('dt', L('Rủi ro giao dịch', 'Transaction risk')), E('dd', riskTitle),
      E('dt', L('Trạng thái từ ví', 'Wallet status')), E('dd', walletStatus()));
    if (phase === 'TRANSFER_OUTCOME') facts.append(E('dt', L('Kết quả', 'Outcome')), E('dd', outcomeCopy().title));
    byId('sim-wallet-summary').replaceChildren(facts);
    byId('sim-contribution').textContent = contribution;
  }
  function renderScenarioPicker() {
    const picker = byId('sim-scenario-options');
    const extras = byId('sim-scenario-more');
    const toggle = byId('sim-scenario-toggle');
    const language = window.scamLocale;
    if (picker.dataset.language !== language) {
      picker.dataset.language = language;
      picker.replaceChildren();
      extras.replaceChildren();
      const all = window.ScamMindScenarios;
      const primary = [...featuredScenarios.keys()].map(id => all.find(item => item.id === id)).filter(Boolean);
      const secondary = all.filter(item => !featuredScenarios.has(item.id));
      for (const item of [...primary, ...secondary]) {
        const featured = featuredScenarios.get(item.id);
        const option = E('label', '', 'scenario-option');
        const radio = E('input');
        radio.type = 'radio';
        radio.name = 'sim-scenario';
        radio.value = item.id;
        radio.onchange = () => reset(radio.value);
        const copy = E('span', '', 'scenario-option-copy');
        const title = E('span', scenarioName(item), 'scenario-option-title');
        title.id = 'sim-option-title-' + item.id;
        radio.setAttribute('aria-labelledby', title.id);
        copy.append(title);
        if (featured) {
          const hint = E('small', translated(featured.hint), 'scenario-option-hint');
          hint.id = 'sim-option-hint-' + item.id;
          radio.setAttribute('aria-describedby', hint.id);
          copy.append(hint);
        }
        option.append(radio, copy);
        (featured ? picker : extras).append(option);
      }
    }
    const expanded = showExtraScenarios && Boolean(extras.children.length);
    extras.hidden = !expanded;
    toggle.hidden = !extras.children.length;
    toggle.disabled = inFlight;
    toggle.setAttribute('aria-expanded', String(expanded));
    toggle.textContent = expanded ? L('Thu gọn tình huống khác', 'Show fewer situations') :
      L('Xem thêm tình huống', 'See more situations');
    for (const list of [picker, extras]) {
      for (const radio of list.querySelectorAll('input')) {
        radio.checked = radio.value === scenario.id;
        radio.disabled = inFlight;
      }
    }
  }
  function render() {
    if (!initialized) return;
    byId('sim-replay').disabled = inFlight;
    renderScenarioPicker();
    if (byId('sim-history-dialog').open) renderHistory();
    byId('sim-info').setAttribute('aria-label', L('Đổi tình huống: ', 'Change situation: ') + scenarioName(scenario));
    byId('sim-brief-heading').textContent = scenarioName(scenario);
    byId('sim-role').textContent = translated(scenario.role);
    renderPartnerSummary();

    const actions = byId('sim-actions');
    actions.replaceChildren();
    actions.hidden = true;
    const showingAdvice = ['COGNITIVE_INTERVENTION', 'EVIDENCE_UPLOAD', 'AI_PROCESSING'].includes(phase) || (phase === 'DECISION' && Boolean(result));
    const screenTitle = {
      RECIPIENT_PICKER: L('Chọn người nhận', 'Choose recipient'),
      TRANSFER_FORM: L('Chuyển tiền', 'Send money'),
      TRANSFER_REVIEW: L('Xem lại giao dịch', 'Review transfer'),
      PARTNER_WARNING: L('Lưu ý từ ví', 'Wallet notice'),
      SECURITY_REVIEW: L('Rà soát giao dịch', 'Transfer review'),
      AUTHORIZATION_PENDING: L('Xác nhận chuyển tiền', 'Confirm transfer'),
      QUICK_SCREEN: L('Kiểm tra nhanh', 'Quick check'),
      DECISION: L('Xem lại giao dịch', 'Review transfer'),
      TRANSFER_OUTCOME: L('Kết quả giao dịch', 'Transfer outcome')
    }[phase];
    byId('sim-wallet-title').textContent = showingAdvice ? L('ScamMind hỗ trợ', 'ScamMind guidance') : screenTitle || L('Ví chuyển tiền', 'Transfer wallet');
    const back = byId('sim-back');
    const reviewBack = !entry && ['TRANSFER_REVIEW', 'QUICK_SCREEN', 'PARTNER_WARNING'].includes(phase);
    const canGoBack = reviewBack || ['RECIPIENT_PICKER', 'SECURITY_REVIEW', 'TRANSFER_OUTCOME'].includes(phase);
    back.hidden = inFlight || !canGoBack;
    back.setAttribute('aria-label', L('Quay lại bước trước', 'Go to previous step'));
    byId('sim-wallet-mark').hidden = !back.hidden;
    back.onclick = () => {
      if (phase === 'TRANSFER_OUTCOME') {
        reset(scenario.id);
      } else if (phase === 'RECIPIENT_PICKER') {
        goto('TRANSFER_FORM');
      } else if (phase === 'SECURITY_REVIEW') {
        goto('PARTNER_WARNING');
      } else if (reviewBack) {
        const previous = phase === 'TRANSFER_REVIEW' ? 'TRANSFER_FORM' : 'TRANSFER_REVIEW';
        attemptToken = '';
        entryResult = partnerContext = payment = null;
        purposeChoice = null;
        screeningText = screeningDraft = '';
        goto(previous);
        if (previous === 'TRANSFER_FORM') byId('sim-amount').focus({preventScroll:true});
      }
    };
    const screen = byId('phone-screen');
    const phaseChanged = screen.dataset.phase !== phase;
    const wasLoading = screen.dataset.loading === 'true';
    screen.replaceChildren();
    screen.dataset.phase = phase;
    screen.dataset.loading = String(inFlight);
    const inline = scenario.screening_requested && (['QUICK_SCREEN', 'AI_PROCESSING', 'COGNITIVE_INTERVENTION', 'DECISION'].includes(phase)
      || (phase === 'TRANSFER_REVIEW' && inFlight));
    let panel = screen;
    if (inline) {
      review(screen, false, true);
      panel = E('section', '', 'wallet-inline-panel');
      panel.id = 'sim-inline-panel';
      panel.tabIndex = -1;
      panel.setAttribute('aria-label', L('Kiểm tra giao dịch', 'Transfer check'));
      screen.append(panel);
    }
    const renderers = {
      RECIPIENT_PICKER: recipientPicker, TRANSFER_FORM: transferForm,
      TRANSFER_REVIEW: review, COGNITIVE_INTERVENTION: intervention,
      DECISION: intervention, EVIDENCE_UPLOAD: evidence, TRANSFER_OUTCOME: outcomeScreen,
      QUICK_SCREEN: quickScreen, PARTNER_WARNING: partnerWarning,
      SECURITY_REVIEW: securityReview, AUTHORIZATION_PENDING: authorize
    };
    if (inFlight) {
      const loading = E('div', '', 'phone-loading');
      loading.setAttribute('role', 'status');
      const label = confirmingPayment ? L('Đang xử lý giao dịch', 'Processing transfer') : L('Đang kiểm tra giao dịch', 'Checking transfer');
      loading.append(E('span', '', 'loading-ring'), E('h2', label));
      panel.append(loading);
    } else if (phase === 'ERROR' || phase === 'RATE_LIMITED') {
      screen.append(heading(L('Kiểm tra chưa hoàn tất', 'Check not completed')), E('p', errorText, 'alert error'));
      if (retryOutcome) dock(button(L('Kiểm tra lại kết quả', 'Check outcome again'), () => void finish(retryOutcome)));
      else if (entry?.pending && payment) dock(button(L('Kiểm tra lượt trước', 'Check previous turn'), () => void checkPending()));
      else if (payment && entryResult?.requires_ai) {
        dock(button(L('Thử lại', 'Try again'), () => {
          if (result?.response) goto('COGNITIVE_INTERVENTION');
          else void send('', {initial:true,share:shareInitial});
        }));
      } else if (!entry) dock(button(L('Xem lại giao dịch', 'Review transfer'), () => goto('TRANSFER_REVIEW')));
      if (payment?.can_end_optional_assistance && !entry?.pending && !retryOutcome &&
          result?.decision?.action !== 'PAUSE_AND_VERIFY') {
        dock(button(L('Kết thúc hỗ trợ', 'End assistance'), () => void reviewPayment('end_optional_assistance'), 'secondary'));
      } else if (payment?.review_available && !entry?.pending && !retryOutcome) {
        dock(button(L('Về bước rà soát của ví', 'Go to wallet review'), () => goto('SECURITY_REVIEW'), 'secondary'));
      }
      screen.append(button(L('Làm lại', 'Replay'), () => reset(scenario.id), 'ghost'));
    } else {
      renderers[phase]?.(panel);
      if (errorText && ['SECURITY_REVIEW', 'DECISION'].includes(phase)) panel.append(E('p', errorText, 'alert error'));
    }
    if (inline && !inFlight && (phaseChanged || wasLoading)) {
      requestAnimationFrame(() => {
        if (!panel.isConnected || screen.offsetParent === null) return;
        // Preserve focus when the user explicitly opened and focused an answer box.
        if (panel.contains(document.activeElement)) return;
        panel.focus({preventScroll:true});
        const top = screen.scrollTop + panel.getBoundingClientRect().top - screen.getBoundingClientRect().top - 8;
        screen.scrollTo({top, behavior:reduceMotion.matches ? 'instant' : 'smooth'});
      });
    } else if (!inline && (phaseChanged || inFlight)) screen.scrollTop = 0;
    renderAssessment();
  }
  function init(id) {
    if (!initialized) {
      initialized = true;
      const page = byId('simulator');
      const compactLayout = matchMedia('(max-width: 42rem), (max-width: 55rem) and (max-height: 34rem)');
      const scenarioDialog = byId('sim-scenario-dialog');
      const sidebar = byId('sim-sidebar');
      const syncSidebar = () => {
        const replay = byId('sim-replay');
        if (compactLayout.matches) {
          byId('sim-scenario-content').append(sidebar);
          byId('sim-dialog-tools').prepend(replay);
        } else {
          if (scenarioDialog.open) scenarioDialog.close();
          page.querySelector('.simulator-layout').append(sidebar);
          byId('sim-desktop-tools').append(replay);
        }
      };
      compactLayout.addEventListener('change', syncSidebar);
      syncSidebar();
      byId('sim-info').onclick = () => {
        if (compactLayout.matches) scenarioDialog.showModal();
      };
      byId('sim-scenario-toggle').onclick = () => {
        showExtraScenarios = !showExtraScenarios;
        renderScenarioPicker();
      };
      byId('sim-replay').onclick = () => {
        reset(scenario.id);
        if (scenarioDialog.open) scenarioDialog.close();
      };
      byId('sim-delete').onclick = () => void remove();
      const openHistory = () => {
        renderHistory();
        byId('sim-history-dialog').showModal();
      };
      byId('sim-history-open').onclick = byId('sim-history-mobile').onclick = openHistory;
      window.addEventListener('storage', event => {
        if (!event.key?.startsWith(historyPrefix)) return;
        const saved = parse(event.newValue);
        if (saved) historyRecords.set(saved.id, saved);
        else historyRecords.delete(event.key.slice(historyPrefix.length));
        if (byId('sim-history-dialog').open) renderHistory();
      });
      loadHistory();
      const saved = historyRecords.get(read(storageKey)?.id);
      reset(id || 'cold');
      if (!id && saved) void open(saved);
    }
    render();
  }
  return {init, render, isBusy: () => inFlight, getPhase: () => phase};
})();
