window.ScamMindSimulator = (() => {
  const A = window.ScamMindAssessment;
  const E = A.element;
  const L = A.text;
  const storageKey = 'scammind.simulator.v1';
  const phases = new Set(['WALLET_HOME', 'SELECT_RECIPIENT', 'TRANSFER_FORM', 'TRANSFER_REVIEW',
    'AI_PROCESSING', 'COGNITIVE_INTERVENTION', 'EVIDENCE_UPLOAD', 'DECISION', 'TRANSFER_OUTCOME', 'ERROR', 'RATE_LIMITED']);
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
    const item = E('button', label, 'sim-button ' + kind);
    item.type = 'button';
    item.disabled = inFlight;
    item.onclick = action;
    return item;
  }
  function heading(title, subtitle = '') {
    const block = E('div', '', 'phone-heading');
    block.append(E('span', 'SCAMMIND WALLET', 'eyebrow'), E('h2', title));
    if (subtitle) block.append(E('p', subtitle, 'muted'));
    return block;
  }
  function field(label, id, value, type = 'text') {
    const group = E('label', '', 'field');
    group.htmlFor = id;
    group.append(E('span', label));
    const input = E(type === 'textarea' ? 'textarea' : 'input');
    input.id = id;
    if (type !== 'textarea') input.type = type;
    input.value = value;
    input.maxLength = type === 'textarea' ? 64000 : 2000;
    group.append(input);
    return group;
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
    phase = 'WALLET_HOME';
    persist();
    render();
  }
  function settings() {
    const dialog = byId('sim-settings');
    byId('sim-recipient-status').value = transaction.recipient_status;
    byId('sim-new-recipient').checked = transaction.new_recipient;
    byId('sim-anomaly').checked = transaction.behavioral_anomaly;
    byId('sim-warning').checked = transaction.mandatory_warning;
    byId('sim-trigger').value = scenario.trigger;
    byId('sim-conversation').value = conversation;
    byId('sim-settings-save').disabled = Boolean(entry);
    dialog.showModal();
  }
  function saveSettings() {
    if (entry || inFlight) return;
    transaction.recipient_status = byId('sim-recipient-status').value;
    transaction.new_recipient = byId('sim-new-recipient').checked;
    transaction.behavioral_anomaly = byId('sim-anomaly').checked;
    transaction.mandatory_warning = byId('sim-warning').checked;
    scenario = {...scenario, trigger: byId('sim-trigger').value};
    conversation = byId('sim-conversation').value.trim();
    byId('sim-settings').close();
    render();
  }
  function wallet(screen) {
    screen.append(heading(L('Xin chào, bạn', 'Hello there'), L('Ví demo — Powered by ScamMind', 'Demo wallet — Powered by ScamMind')));
    const balance = E('div', '', 'wallet-balance');
    balance.append(E('p', L('Số dư mô phỏng', 'Simulated balance')), E('strong', currency(25000000)));
    screen.append(balance, button(L('Chuyển tiền', 'Transfer money'), () => goto('SELECT_RECIPIENT')),
      E('h3', L('Người nhận gần đây · dữ liệu mẫu', 'Recent recipients · sample data')));
    const recent = button(scenario.recipient, () => goto('TRANSFER_FORM'), 'recipient');
    recent.prepend(E('span', scenario.recipient.charAt(0), 'avatar'));
    screen.append(recent, E('p', L('Tất cả số dư và tài khoản trong ví đều là dữ liệu mô phỏng.', 'All wallet balances and accounts are simulated.'), 'muted'));
  }
  function recipient(screen) {
    screen.append(heading(L('Chọn người nhận', 'Select recipient')));
    const choice = button(scenario.recipient, () => goto('TRANSFER_FORM'), 'recipient');
    choice.prepend(E('span', scenario.recipient.charAt(0), 'avatar'));
    screen.append(choice, E('p', L('Ngân hàng Demo · tài khoản mẫu 0000 2026', 'Demo Bank · sample account 0000 2026'), 'muted'),
      E('p', transaction.recipient_status === 'reported'
        ? L('Ví demo có cảnh báo về người nhận.', 'The demo wallet has a recipient warning.')
        : transaction.recipient_status === 'known'
          ? L('Người nhận đã biết trong ví demo.', 'Known recipient in the demo wallet.')
          : L('Ví demo chưa ghi nhận cảnh báo về người nhận này.', 'The demo wallet has no recorded warning for this recipient.')),
      button(L('Quay lại', 'Back'), () => goto('WALLET_HOME'), 'ghost'));
  }
  function transferForm(screen) {
    screen.append(heading(L('Thông tin chuyển tiền', 'Transfer details'), scenario.recipient));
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
    screen.append(form, E('p', L('Phí mô phỏng · 0 ₫', 'Simulated fee · 0 VND'), 'muted'),
      button(L('Chọn lại người nhận', 'Choose another recipient'), () => goto('SELECT_RECIPIENT'), 'ghost'));
  }
  function review(screen) {
    screen.append(heading(L('Xác nhận chuyển tiền', 'Review transfer')));
    screen.append(E('strong', currency(transaction.amount), 'transfer-amount'));
    const facts = E('dl', '', 'transfer-facts');
    for (const [title, value] of [
      [L('Người nhận', 'Recipient'), scenario.recipient],
      [L('Nội dung', 'Note'), transaction.purpose || L('Chưa cung cấp', 'Not provided')],
      [L('Phí mô phỏng', 'Simulated fee'), '0 ₫']
    ]) facts.append(E('dt', title), E('dd', value));
    screen.append(facts);
    if (conversation) {
      const permission = E('label', '', 'share-permission');
      const input = E('input');
      input.type = 'checkbox';
      input.id = 'sim-share';
      permission.append(input, E('span', L('Cho phép dùng hội thoại mẫu để kiểm tra', 'Use the sample conversation for this check')));
      screen.append(permission);
      const preview = E('details');
      preview.append(E('summary', L('Đọc hội thoại trước khi chia sẻ', 'Read before sharing')), E('p', conversation));
      screen.append(preview);
    }
    const automatic = scenario.trigger !== 'user_triggered';
    screen.append(E('p', automatic
      ? L('Ví demo sẽ yêu cầu ScamMind kiểm tra khi bạn xác nhận.', 'The demo wallet requests a ScamMind check when you confirm.')
      : L('Bạn có thể chủ động yêu cầu ScamMind kiểm tra trước khi tiếp tục.', 'You can request a ScamMind check before continuing.'), 'muted'));
    screen.append(button(automatic ? L('Xác nhận & kiểm tra', 'Confirm & check') : L('Kiểm tra với ScamMind', 'Check with ScamMind'),
      () => void send('', {initial: true, share: Boolean(byId('sim-share')?.checked)})));
    if (!automatic) screen.append(button(L('Tiếp tục mô phỏng chưa đánh giá', 'Continue simulation without a check'),
      () => finish('unassessed'), 'secondary'));
    screen.append(button(L('Sửa giao dịch', 'Edit transfer'), () => {
      if (entry) reset(scenario.id);
      goto('TRANSFER_FORM');
    }, 'ghost'));
  }
  function intervention(screen) {
    screen.append(heading('ScamMind', L('Kiểm tra trước khi chuyển tiền', 'Check before you pay')));
    const response = result?.response;
    const message = E('div', '', 'intervention-message message-content');
    A.renderMessage(message, response?.message || L('Dịch vụ chưa trả lời hoàn chỉnh.', 'The service did not return a complete answer.'));
    if (result?.decision?.risk_level === 'high') message.classList.add('warning');
    screen.append(E('p', A.risk(result?.decision?.risk_level), 'assessment-label'), message);
    for (const item of response?.verification_checklist || []) screen.append(E('p', '• ' + item, 'verification-line'));
    if (phase === 'DECISION' || result?.status === 'completed') {
      screen.append(button(L('Tạm hoãn để xác minh', 'Pause to verify'), () => finish('paused'), 'secondary'));
      // Demo partner policy blocks continuing while an explicit high-risk pause applies.
      if (result?.decision?.action !== 'PAUSE_AND_VERIFY') screen.append(button(L('Tiếp tục giao dịch mô phỏng', 'Continue simulated transfer'), () => finish('completed')));
      else screen.append(E('p', L('Quy tắc ví demo yêu cầu tạm hoãn khi có PAUSE_AND_VERIFY.', 'Demo-wallet policy requires a pause for PAUSE_AND_VERIFY.'), 'muted'));
      screen.append(button(L('Hủy giao dịch', 'Cancel transfer'), () => finish('cancelled'), 'ghost'));
      return;
    }
    const form = E('form', '', 'phone-form');
    const group = field(L('Câu trả lời của bạn', 'Your response'), 'sim-answer', answer, 'textarea');
    const input = group.querySelector('textarea');
    input.maxLength = 64000;
    input.required = true;
    input.oninput = () => { answer = input.value; };
    const submit = button(L('Gửi câu trả lời', 'Send response'), () => {});
    submit.type = 'submit';
    form.append(group, submit);
    form.onsubmit = event => { event.preventDefault(); void send(input.value); };
    screen.append(form);
    const replies = E('div', '', 'sim-replies');
    for (const reply of A.suggestions(response)) replies.append(button(reply, () => void send(reply), 'secondary'));
    screen.append(replies);
    if (response?.optional_evidence_reason) {
      screen.append(E('p', response.optional_evidence_reason, 'muted'),
        button(L('Bổ sung bằng chứng', 'Add evidence'), () => goto('EVIDENCE_UPLOAD'), 'secondary'));
    } else screen.append(button(L('Chia sẻ thêm hội thoại', 'Share a conversation'), () => goto('EVIDENCE_UPLOAD'), 'ghost'));
    screen.append(button(L('Không chia sẻ thêm & kết thúc', 'Decline & end check'), () => void send('', {decline: true}), 'ghost'),
      button(L('Xem khuyến nghị & quyết định', 'Review & decide'), () => goto('DECISION'), 'ghost'));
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
  function finish(value) {
    outcome = value;
    goto('TRANSFER_OUTCOME');
  }
  function outcomeScreen(screen) {
    const names = {
      completed: L('Giao dịch mô phỏng hoàn thành', 'Simulated transfer completed'),
      paused: L('Đã tạm hoãn để xác minh', 'Paused for verification'),
      cancelled: L('Giao dịch mô phỏng đã hủy', 'Simulated transfer cancelled'),
      unassessed: L('Mô phỏng hoàn thành · chưa đánh giá', 'Simulation complete · unassessed')
    };
    screen.append(heading(names[outcome] || L('Phiên mô phỏng kết thúc', 'Simulation ended')),
      E('p', currency(transaction.amount), 'transfer-amount'),
      E('p', L('Kết quả này do thao tác trong ví demo. Đánh giá ScamMind nằm ở Monitor bên dưới.', 'This outcome follows your demo-wallet action. The ScamMind assessment is available in the Monitor below.'), 'muted'),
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
    if (inFlight || entry?.pending || (!initial && !text.trim() && !external.trim() && !decline)) return;
    inFlight = true;
    errorText = '';
    goto('AI_PROCESSING');
    try {
      if (!entry) {
        const created = await request('/v1/sessions', {
          method: 'POST',
          body: JSON.stringify({mode: 'sandbox', consent: true, partner_consent: true,
            trigger: scenario.trigger, transaction})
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
        text: initial ? L('Tôi chuẩn bị thực hiện giao dịch này. Hãy giúp tôi kiểm tra.', 'I am about to make this transfer. Please help me check it.') : text,
        external_conversation: initial && share ? conversation : external, decline
      };
      received(await request('/v1/sessions/' + entry.id + '/messages', {method: 'POST', body: JSON.stringify(input)}));
    } catch (error) {
      if (entry?.pending && ([400, 403, 404, 413, 422, 429].includes(error.status) || error.code === 'service_busy')) entry.pending = null;
      const messages = {
        403: L('Yêu cầu bị từ chối. Hãy tải lại trang và thử lại.', 'The request was rejected. Reload the page and try again.'),
        404: L('Phiên đã hết hạn. Chọn Làm lại để mở phiên mới.', 'The session expired. Choose Replay to start again.'),
        409: L('Phiên vừa thay đổi. Kiểm tra lượt trước để đồng bộ.', 'The session changed. Check the previous turn to sync.'),
        422: L('Dữ liệu chưa hợp lệ. Kiểm tra Cấu hình và giao dịch.', 'Check your transaction and Settings for invalid inputs.'),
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
  function monitor() {
    byId('sim-monitor-status').textContent = result
      ? A.context(result.context_level) + ' · ' + A.risk(result.decision?.risk_level)
      : L('Chưa có kết quả AI', 'No AI assessment yet');
    A.render(byId('sim-assessment'), result, evolution);
    const events = byId('sim-timeline');
    events.replaceChildren();
    for (const event of result?.timeline || []) {
      events.append(E('li', event.task + ' · ' + event.status +
        (typeof event.latency_seconds === 'number' ? ' · ' + event.latency_seconds + ' s' : '')));
    }
    byId('sim-receiver').textContent = L('Trạng thái người nhận từ ví demo', 'Demo-wallet recipient status') + ' · ' + transaction.recipient_status;
    byId('sim-initial').textContent = L('Bối cảnh đầu vào dự kiến', 'Intended initial context') + ' · ' + A.context(scenario.initialContext);
    // Allowlisted, redacted state fields only. Owner tokens and keys never enter this view.
    byId('sim-technical').textContent = JSON.stringify(result ? {
      revision: result.revision, status: result.status, context_level: result.context_level,
      decision: result.decision, timeline: result.timeline,
      evidence_count: result.evidence.length
    } : {status: 'not_started'}, null, 2);
    byId('sim-delete').hidden = !entry;
    byId('sim-delete').disabled = inFlight;
  }
  function render() {
    if (!initialized) return;
    byId('sim-replay').disabled = inFlight;
    byId('sim-settings-open').disabled = inFlight;
    const list = byId('sim-scenarios');
    list.replaceChildren();
    const selector = byId('sim-mobile-scenario');
    selector.disabled = inFlight;
    selector.replaceChildren();
    for (const value of window.ScamMindScenarios) {
      const option = E('option', translated(value.name));
      option.value = value.id;
      option.selected = value.id === scenario.id;
      selector.append(option);
      const card = button(translated(value.name), () => reset(value.id), 'scenario-card');
      card.dataset.scenario = value.id;
      card.setAttribute('aria-pressed', String(value.id === scenario.id));
      const triggers = {preventive: L('Kiểm tra phòng ngừa', 'Preventive screening'),
        risk_triggered: L('Tín hiệu từ ví', 'Wallet risk signal'), user_triggered: L('Người dùng yêu cầu', 'User requested')};
      card.append(E('span', translated(value.description)), E('small', A.context(value.initialContext) + ' · ' + triggers[value.trigger]));
      list.append(card);
    }
    byId('sim-role').textContent = translated(scenario.role);
    byId('sim-known').textContent = translated(scenario.known);
    byId('sim-observe').textContent = translated(scenario.observe);
    const suggestions = byId('sim-suggestions');
    suggestions.replaceChildren();
    if (phase === 'COGNITIVE_INTERVENTION') {
      for (const suggestion of scenario.answers) suggestions.append(button(translated(suggestion), () => {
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
    };
    if (inFlight) {
      const loading = E('div', '', 'phone-loading');
      loading.setAttribute('role', 'status');
      loading.append(E('span', '', 'loading-ring'), E('h2', L('Đang xử lý yêu cầu', 'Processing your request')),
        E('p', L('Bạn có thể theo dõi kết quả khi máy chủ trả lời.', 'The result appears when the server responds.')));
      screen.append(loading);
    } else if (phase === 'ERROR' || phase === 'RATE_LIMITED') {
      screen.append(heading(L('Kiểm tra chưa hoàn tất', 'Check not completed')), E('p', errorText, 'alert error'));
      if (entry?.pending) screen.append(button(L('Kiểm tra lượt trước', 'Check previous turn'), () => void checkPending()));
      else screen.append(button(L('Thử lại', 'Try again'), () => goto(result?.revision ? 'COGNITIVE_INTERVENTION' : 'TRANSFER_REVIEW')));
      screen.append(button(L('Làm lại', 'Replay'), () => reset(scenario.id), 'ghost'));
    } else renderers[phase]?.(screen);
    monitor();
  }
  function init(id) {
    if (!initialized) {
      initialized = true;
      byId('sim-replay').onclick = () => reset(scenario.id);
      byId('sim-mobile-scenario').onchange = () => reset(byId('sim-mobile-scenario').value);
      byId('sim-story').open = !matchMedia('(max-width: 42rem)').matches;
      byId('sim-settings-open').onclick = settings;
      byId('sim-settings-save').onclick = saveSettings;
      byId('sim-delete').onclick = () => void remove();
      byId('sim-change-scenario').onclick = () => {
        byId('scenario-heading').tabIndex = -1;
        byId('scenario-heading').focus();
        byId('scenario-heading').scrollIntoView({block: 'center', behavior: 'auto'});
      };
      byId('sim-dismiss-guide').onclick = () => {
        byId('sim-guide').hidden = true;
        write('scammind.simulator.guideDismissed', true);
      };
      try { byId('sim-guide').hidden = Boolean(JSON.parse(localStorage.getItem('scammind.simulator.guideDismissed'))); } catch { /* Show first-use guidance. */ }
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
