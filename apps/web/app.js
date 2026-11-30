const $ = id => document.getElementById(id);
const copy = window.ScamMindCopy;
const UI = window.ScamMindUI;
const historyPrefix = 'scammind.history.v2.';
const activeKey = 'scammind.active.v2';
const legacyKey = 'scammind-session';
const views = ['personal', 'report'];
const paths = {home: '/', personal: '/protect', sandbox: '/sandbox', developers: '/developers', report: '/protect?view=report'};
const contextKeys = {FULL_CONTEXT: 'full', PARTIAL_CONTEXT: 'partial', LIMITED_CONTEXT: 'limited'};
const records = new Map();
const captions = new Map();
const tabs = [...document.querySelectorAll('[role="tab"]')];
let language = readValue(localStorage, 'scammind.language') === 'en' ? 'en' : 'vi';
let view = 'home';
let current = null;
let state = null;
let busy = false;
let echo = '';
let chatPinned = true;
let viewportFrame = 0;
function queueViewportSync() {
  if (viewportFrame) return;
  viewportFrame = requestAnimationFrame(() => {
    viewportFrame = 0;
    const viewport = window.visualViewport;
    // Do not reflow the application as the user pinch-zooms.
    const normalScale = !viewport || Math.abs(viewport.scale - 1) < .05;
    const height = normalScale && viewport ? viewport.height : window.innerHeight;
    const top = normalScale && viewport ? viewport.offsetTop : 0;
    document.documentElement.style.setProperty('--app-height', height + 'px');
    document.documentElement.style.setProperty('--app-top', top + 'px');
    document.documentElement.toggleAttribute('data-compact-viewport', height < 640);
    document.documentElement.toggleAttribute('data-short-viewport', height < 460);
  });
}
window.addEventListener('resize', queueViewportSync, {passive:true});
window.visualViewport?.addEventListener('resize', queueViewportSync, {passive:true});
window.visualViewport?.addEventListener('scroll', queueViewportSync, {passive:true});
queueViewportSync();

$('messages').addEventListener('scroll', () => {
  const list = $('messages');
  chatPinned = list.scrollHeight - list.scrollTop - list.clientHeight < 80;
});
new ResizeObserver(() => {
  if (chatPinned) $('messages').scrollTop = $('messages').scrollHeight;
}).observe($('messages'));

function t(key, fallback = key) {
  return localText(copy[key]) || fallback;
}

function localText(values) {
  return values?.[language === 'en' ? 1 : 0];
}

function node(tag, text, classes = '') {
  return UI.element(tag, text, classes);
}

function readValue(store, key) {
  try { return store.getItem(key); }
  catch { return null; }
}

function writeValue(store, key, value) {
  try {
    if (value === null) store.removeItem(key);
    else store.setItem(key, value);
  } catch { /* In-memory state is available when browser storage is restricted. */ }
}

function readRecord(raw) {
  try {
    const entry = JSON.parse(raw);
    return entry && /^[a-f0-9-]{36}$/i.test(entry.id) && typeof entry.token === 'string'
      && entry.token && views.includes(entry.view) ? entry : null;
  } catch {
    return null;
  }
}

function loadHistory() {
  try {
    for (const key of Object.keys(localStorage)) {
      if (!key.startsWith(historyPrefix)) continue;
      const entry = readRecord(readValue(localStorage, key));
      if (entry && key === historyPrefix + entry.id) records.set(entry.id, entry);
    }
    const legacy = JSON.parse(readValue(sessionStorage, legacyKey));
    if (legacy) {
      const entry = readRecord(JSON.stringify({id: legacy.session_id, token: legacy.token,
        view: views.includes(legacy.view) ? legacy.view : legacy.mode === 'sandbox' ? 'sandbox' : 'personal',
        pending: legacy.pending?.request_id, updatedAt: Date.now()}));
      if (entry) {
        if (!records.has(entry.id)) saveRecord(entry);
        writeValue(sessionStorage, activeKey, entry.id);
        writeValue(sessionStorage, legacyKey, null);
      }
    }
  } catch { /* A malformed or unavailable storage entry cannot open a session. */ }
}

function saveRecord(entry) {
  records.set(entry.id, entry);
  writeValue(localStorage, historyPrefix + entry.id, JSON.stringify(entry));
}

function removeRecord(id) {
  records.delete(id);
  captions.delete(id);
  writeValue(localStorage, historyPrefix + id, null);
}

function setPending(requestId) {
  current.pending = requestId;
  current.updatedAt = Date.now();
  saveRecord(current);
}

function flash(id, key, fallback = '') {
  const item = $(id);
  item.dataset.key = key || '';
  UI.alert(item, key ? t(key, fallback) : fallback, id === 'success' ? 'success' : 'error');
}

function applyLanguage() {
  window.scamLocale = language;
  document.documentElement.lang = language;
  document.title = 'ScamMind · ' + t('heroKicker').toLocaleLowerCase(language);
  document.querySelector('meta[name="description"]').content = t('pageDescription');
  $('language-code').textContent = language === 'vi' ? 'EN' : 'VI';
  for (const item of document.querySelectorAll('[data-i18n]')) {
    item.textContent = t(item.dataset.i18n);
  }
  for (const item of document.querySelectorAll('[data-i18n-aria]')) {
    item.setAttribute('aria-label', t(item.dataset.i18nAria));
  }
  $('language').setAttribute('aria-label', language === 'vi' ? 'EN — Switch to English' : 'VI — Đổi sang Tiếng Việt');
  for (const item of document.querySelectorAll('[data-vi]')) item.textContent = item.dataset[language] || item.dataset.vi;
  for (const id of ['error', 'success']) {
    if ($(id).dataset.key) flash(id, $(id).dataset.key);
  }
  render();
}

async function api(path, options = {}) {
  return window.ScamMindAPI.request(path, options, current?.token || '');
}

function displayError(error) {
  if (error.code === 'service_busy') { flash('error', 'aiBusy'); return; }
  if (error.status === 429 && error.retryAfter) {
    flash('error', '', language === 'en'
      ? 'Usage limit reached. Try again in about ' + error.retryAfter + ' seconds.'
      : 'Đã đạt giới hạn sử dụng. Vui lòng thử lại sau khoảng ' + error.retryAfter + ' giây.');
    return;
  }
  flash('error', error.name === 'AbortError' ? 'timeout' : copy[error.status] ? error.status : 'requestError');
}

function setBusy(value) {
  busy = value;
  updateControls();
  renderHistory();
}

function updateControls() {
  const finished = state?.status === 'completed';
  const pending = current?.pending;
  const canRestart = finished && !pending;
  const action = pending ? 'checkPending' : view === 'report' ? 'save' : 'send';
  $('working').hidden = !busy;
  $('message').disabled = busy || finished || Boolean(pending);
  $('send').disabled = busy || Boolean(finished && !pending);
  $('message').hidden = $('send').hidden = Boolean(canRestart);
  $('restart').hidden = !canRestart;
  $('send').setAttribute('aria-label', t(action));
  $('send').title = t(action);
  const sendIcon = $('send').querySelector('use');
  sendIcon.setAttribute('href', pending ? '#i-info' : view === 'report' ? '#i-note' : '#i-send');
  $('message').placeholder = t(pending ? 'pendingPlaceholder'
    : view === 'report' ? 'reportPlaceholder' : 'chatPlaceholder');
  $('end').hidden = !state || finished || view === 'report' || Boolean(pending);
  $('delete').hidden = !current;
  if (busy) $('session-status').textContent = t('working');
  for (const id of ['end', 'delete', 'new-session', 'restart']) $(id).disabled = busy;
}

function hideHistory() {
  $('workspace').classList.remove('history-open');
  $('history-toggle').setAttribute('aria-expanded', 'false');
  $('history-toggle').querySelector('use').setAttribute('href', '#i-menu');
}

function renderHistory() {
  const list = $('history-list');
  list.replaceChildren();
  const optimistic = busy && echo && !current;
  if (optimistic) {
    const pending = node('div', '', 'history-item');
    pending.append(node('strong', echo.replace(/\s+/g, ' ').slice(0, 72)), node('small', t('working')));
    list.append(pending);
  }
  const sorted = [...records.values()].sort((a, b) => b.updatedAt - a.updatedAt);
  if (!sorted.length) {
    if (!optimistic) list.append(node('p', t('noHistory'), 'muted'));
    return;
  }
  const format = new Intl.DateTimeFormat(language, {month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit'});
  for (const entry of sorted) {
    const button = node('button', '', 'history-item');
    button.type = 'button';
    button.disabled = busy;
    if (current?.id === entry.id) button.setAttribute('aria-current', 'true');
    const title = captions.get(entry.id) || t(entry.view);
    const date = entry.updatedAt && Number.isFinite(entry.updatedAt) ? format.format(entry.updatedAt) : '';
    button.append(node('strong', title), node('small', date));
    button.onclick = () => void openSession(entry);
    list.append(button);
  }
}

function selectTab(active, focus = false) {
  UI.selectTab(active, tabs, focus);
}

function emptyMessage() {
  const section = node('div', '', 'chat-empty');
  const symbol = view === 'report' ? 'note' : 'shield';
  const icon = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  const use = document.createElementNS('http://www.w3.org/2000/svg', 'use');
  use.setAttribute('href', '#i-' + symbol);
  icon.append(use);
  icon.setAttribute('aria-hidden', 'true');
  const iconTile = node('span', '', 'empty-icon');
  iconTile.append(icon);
  const prefix = view === 'report' ? 'report' : 'chat';
  section.append(iconTile, node('h2', t(prefix + 'Heading')), node('p', t(prefix + 'Body')));
  if (view === 'personal') {
    const choices = node('div', '', 'example-chips');
    for (const [label, symbol] of [[t('starterTransfer'), 'send'], [t('starterConversation'), 'chat'], [t('starterJob'), 'note'], [t('starterScam'), 'shield']]) {
      const button = node('button', '', 'example-chip');
      button.append(UI.icon(symbol), node('span', label));
      button.type = 'button';
      button.onclick = () => { $('message').value = label; $('message').focus(); };
      choices.append(button);
    }
    section.append(choices);
  }
  return section;
}

function renderMessages() {
  const messages = $('messages');
  const replies = $('quick-replies');
  messages.replaceChildren();
  replies.replaceChildren();
  const transcript = state?.messages.filter(message =>
    message.content?.trim() && (view !== 'report' || message.role === 'user')) || [];
  if (echo) transcript.push({role: 'user', content: echo});
  if (!transcript.length) messages.append(emptyMessage());
  for (const message of transcript) {
    const user = message.role === 'user';
    const bubble = node('div', '', user ? 'bubble user' : 'bubble');
    if (!user && state?.decision?.risk_level === 'high' && message === transcript.at(-1)) bubble.classList.add('warning');
    const content = node('div', '', 'message-content');
    if (user) content.append(node('p', message.content));
    else window.ScamMindAssessment.renderMessage(content, message.content);
    bubble.append(node('strong', user ? t('you') : message.source === 'decision_policy' ? t('system') : 'ScamMind'), content);
    messages.append(bubble);
  }
  if (state?.status === 'active' && !current?.pending && view !== 'report') {
    for (const reply of window.ScamMindAssessment.suggestions(state.response)) {
      const button = node('button', reply, 'example-chip');
      button.append(UI.icon('arrow'));
      button.type = 'button';
      button.disabled = busy;
      button.onclick = () => { $('message').value = reply; void submit(); };
      replies.append(button);
    }
  }
  messages.scrollTop = messages.scrollHeight;
}

function renderAnalysis() {
  const assessment = $('assessment');
  const details = $('details');
  const evidence = $('evidence');
  for (const container of [assessment, details, evidence]) container.replaceChildren();
  $('context').hidden = !state || Boolean(state.outcome);
  $('context').textContent = state ? t(contextKeys[state.context_level], state.context_level) : '';
  if (state?.outcome) {
    assessment.append(node('h3', t('reportSaved')), node('p', state.outcome, 'preserve'));
  } else if (state?.decision) {
    const card = node('div', '', 'risk-card');
    card.dataset.risk = state.decision.risk_level;
    card.append(node('h3', t('risk_' + state.decision.risk_level, state.decision.action)));
    assessment.append(card);
    if (state.response?.verification_checklist?.length) {
      const list = node('ul', '');
      for (const item of state.response.verification_checklist) list.append(node('li', item));
      assessment.append(node('h3', t('verification')), list);
    }
  } else assessment.append(node('p', t('noAssessment'), 'muted'));

  const report = state?.intelligence;
  for (const [title, items] of [['signs', report?.risk_signals], ['hypotheses', report?.manipulation_hypotheses]]) {
    if (!items?.length) continue;
    details.append(node('h3', t(title)));
    for (const item of items) {
      const index = state.evidence.findIndex(source => source.evidence_id === item.evidence_id);
      const card = node('div', '', 'source-card');
      card.append(node('small', t('signal_' + item.type, item.type.replaceAll('_', ' '))), node('p', item.excerpt));
      if (index >= 0) {
        const link = node('button', t('source') + ' ' + (index + 1) + ' ↗', 'subtle-button');
        link.onclick = () => {
          selectTab($('tab-evidence'));
          evidence.children[index].focus();
        };
        card.append(link);
      }
      details.append(card);
    }
  }
  for (const [title, text] of [['progress', report?.qualitative_conversation_assessment],
    ['missing', report?.missing_information?.join(' · ')]]) {
    if (text) details.append(node('h3', t(title)), node('p', text));
  }
  for (const [index, source] of (state?.evidence || []).entries()) {
    const card = node('article', '', 'source-card');
    card.tabIndex = -1;
    card.append(node('h3', t('source') + ' ' + (index + 1) + ' · ' + t(source.source_type, t('evidence'))),
      node('p', source.content, 'preserve'));
    if (source.verification === 'unverified') card.append(node('small', t('unverified')));
    evidence.append(card);
  }
  if (!evidence.children.length) evidence.append(node('p', t('noEvidence'), 'muted'));
}

let simulatorLoading;
async function ensureSimulator() {
  if (!simulatorLoading) simulatorLoading = UI.loadScript('/assets/simulator-scenarios.js')
    .then(() => window.ScamMindScenariosReady)
    .then(() => UI.loadScript('/assets/simulator.js'))
    .catch(error => {simulatorLoading = null;throw error;});
  await simulatorLoading;
}

async function activateSimulator() {
  $('simulator').setAttribute('aria-busy', 'true');
  try {
    await ensureSimulator();
    if (view === 'sandbox') window.ScamMindSimulator.init(window.scamInitialScenario);
    $('sim-module-error')?.remove();
  } catch {
    if (view !== 'sandbox' || $('sim-module-error')) return;
    const alert = node('div', '', 'alert error');
    alert.id = 'sim-module-error';alert.setAttribute('role', 'alert');
    alert.append(node('p', language === 'en' ? 'The demo could not load. Check your connection and retry.' : 'Chưa tải được ví demo. Kiểm tra kết nối rồi thử lại.'),
      UI.button({label:language === 'en' ? 'Retry' : 'Thử lại', onClick:() => void activateSimulator()}));
    $('simulator').prepend(alert);
  } finally {$('simulator').removeAttribute('aria-busy');}
}

function render() {
  document.documentElement.dataset.view = view;
  queueViewportSync();
  if (view !== 'sandbox') {
    for (const id of ['sim-scenario-dialog', 'sim-risk-dialog', 'sim-history-dialog']) {
      if ($(id).open) $(id).close();
    }
  }
  document.title = 'ScamMind · ' + (view === 'home' ? t('heroKicker') : view === 'developers' ? (language === 'en' ? 'Integration' : 'Tích hợp') : t(view));
  const landing = view === 'home';
  for (const section of document.querySelectorAll('[data-landing]')) section.hidden = !landing;
  const personal = view === 'personal' || view === 'report';
  $('workspace').hidden = !personal;
  $('simulator').hidden = view !== 'sandbox';
  $('developers').hidden = view !== 'developers';
  document.body.classList.toggle('in-workspace', personal);
  for (const link of document.querySelectorAll('.site-nav nav [data-page]')) {
    if (link.dataset.page === (view === 'report' ? 'personal' : view)) link.setAttribute('aria-current', 'page');
    else link.removeAttribute('aria-current');
  }
  if (view === 'sandbox') void activateSimulator();
  if (!personal) return;
  $('workspace-title').textContent = t(view);
  $('analysis-open').hidden = view === 'report';
  $('session-status').textContent = state?.outcome ? t('reportState')
    : state?.status === 'completed' ? t('completed')
    : state?.revision ? t('turn') + ' ' + state.revision : t('newStatus');
  renderHistory();
  renderMessages();
  renderAnalysis();
  window.ScamMindAssessment.render($('personal-assessment'), state);
  updateControls();
}

function updateState(next) {
  state = next;
  const first = state.messages.find(item => item.role === 'user' && item.content?.trim());
  if (first) captions.set(current.id, first.content.replace(/\s+/g, ' ').slice(0, 72));
}

function resetComposer() {
  $('message').value = '';
  flash('error');
  flash('success');
  selectTab(tabs[0]);
}

function navigate(next, push = true) {
  if (busy) return;
  view = next;
  if (push) {
    const url = paths[next] || '/';
    if (location.pathname + location.search !== url || location.hash) history.pushState(null, '', url);
  }
  hideHistory();
  render();
}

function newSession(next = view) {
  current = null;
  state = null;
  writeValue(sessionStorage, activeKey, null);
  resetComposer();
  navigate(next);
}

async function openSession(entry, push = true) {
  if (busy) return;
  current = entry;
  state = null;
  resetComposer();
  view = entry.view;
  render();
  setBusy(true);
  try {
    updateState((await api('/v1/sessions/' + entry.id)).state);
    writeValue(sessionStorage, activeKey, entry.id);
    if (entry.pending) await checkPending();
  } catch (error) {
    if (error.status === 404) {
      removeRecord(entry.id);
      writeValue(sessionStorage, activeKey, null);
      flash('error', 'expired');
    } else displayError(error);
    current = null;
  } finally {
    setBusy(false);
    navigate(view, push);
  }
}

async function createSession() {
  const {state: opened, access_token: token} = await api('/v1/sessions', {
    method: 'POST',
    body: JSON.stringify({
      mode: 'personal', consent: true
    })
  });
  current = {id: opened.session_id, token, view, updatedAt: Date.now()};
  state = opened;
  saveRecord(current);
  renderHistory();
  writeValue(sessionStorage, activeKey, current.id);
  const url = new URL(location.href);
  if (url.searchParams.has('scenario')) {
    url.searchParams.delete('scenario');
    history.replaceState(history.state, '', url);
  }
}

function acceptResult(result) {
  setPending(null);
  updateState(result.state);
  if (!['storage_unavailable', 'service_busy'].includes(result.error)) $('message').value = '';
  const reason = {provider_timeout: 'aiTimeout', context_limit: 'aiContext', quota_exceeded: 'aiQuota',
    queue_busy: 'aiBusy',
    schema_validation: 'aiOutput', incomplete_output: 'aiOutput',
    'sensitive information request': 'aiOutput', 'repeated question': 'aiOutput'}[result.error_code];
  if (result.error) flash('error', reason || (result.error === 'storage_unavailable' ? 'storageFailed'
    : result.error === 'request_interrupted' ? 'interrupted' : 'failed'));
  else if (state.outcome) flash('success', 'reportSaved');
  else if (state.status === 'completed') flash('success', 'completed');
}

async function checkPending() {
  const result = await window.ScamMindAPI.waitForTurn(
    '/v1/sessions/' + current.id + '/requests/' + current.pending, current.token);
  if (result.status === 'complete') acceptResult(result.result);
  else if (result.status === 'not_found') {
    updateState((await api('/v1/sessions/' + current.id)).state);
    setPending(null);
    flash('error', 'notFoundTurn');
  } else flash('error', 'ongoing');
}

async function submit(ending = false) {
  if (busy || state?.status === 'completed' && !current?.pending) return;
  const text = $('message').value.trim();
  if (!text && !ending && !current?.pending) {
    flash('error', 'enterText');
    $('message').focus();
    return;
  }
  flash('error');
  flash('success');
  if (!current?.pending) echo = text;
  setBusy(true);
  renderMessages();
  try {
    if (current?.pending) {
      await checkPending();
      return;
    }
    if (!current) await createSession();
    const requestId = crypto.randomUUID();
    const action = view === 'report' ? 'outcome' : 'messages';
    setPending(requestId);
    acceptResult(await api('/v1/sessions/' + current.id + '/' + action, {
      method: 'POST',
      body: JSON.stringify({request_id: requestId, revision: state.revision, language,
        text,
        end_session: ending})
    }));
  } catch (error) {
    if (current?.pending && ([400, 403, 413, 422, 429].includes(error.status) || error.code === 'service_busy')) setPending(null);
    if (current && error.status === 404) {
      removeRecord(current.id);
      writeValue(sessionStorage, activeKey, null);
      current = null;
      state = null;
    }
    displayError(error);
  } finally {
    echo = '';
    setBusy(false);
    render();
    if (!$('message').disabled) $('message').focus();
  }
}

async function deleteSession() {
  if (!current || busy) return;
  setBusy(true);
  try {
    await api('/v1/sessions/' + current.id, {method: 'DELETE'});
    removeRecord(current.id);
    setBusy(false);
    newSession();
    flash('success', 'deleted');
  } catch (error) {
    displayError(error);
  } finally {
    setBusy(false);
  }
}

function locationView() {
  const value = new URLSearchParams(location.search).get('view') || location.hash.slice(1);
  if ([...views, 'sandbox', 'developers'].includes(value)) return value;
  return {'/protect': 'personal', '/sandbox': 'sandbox', '/developers': 'developers'}[location.pathname] || 'home';
}

for (const link of document.querySelectorAll('[data-page]')) {
  link.onclick = event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    if (busy || window.ScamMindSimulator?.isBusy()) return;
    const next = link.dataset.page;
    if (next !== 'home' && current?.view !== next && view !== next) newSession(next);
    else navigate(next);
    window.scrollTo(0, 0);
    const heading = next === 'sandbox' ? $('sim-title') : next === 'developers' ? $('developers-title') : $('workspace-title');
    if (next !== 'home') { heading.tabIndex = -1; heading.focus({preventScroll: true}); }
  };
}
window.addEventListener('popstate', () => {
  const next = locationView();
  if (next !== 'home' && current && current.view !== next) newSession(next);
  else navigate(next, false);
});

document.querySelector('.skip').onclick = event => { event.preventDefault(); $('main').focus(); };
$('language').onclick = () => {
  language = language === 'vi' ? 'en' : 'vi';
  writeValue(localStorage, 'scammind.language', language);
  applyLanguage();
};
$('turn-form').onsubmit = event => { event.preventDefault(); void submit(); };
$('message').onkeydown = event => {
  if (event.key !== 'Enter' || event.shiftKey || event.isComposing || event.keyCode === 229) return;
  event.preventDefault();
  $('turn-form').requestSubmit();
};
$('new-session').onclick = () => { newSession(); $('message').focus(); };
$('restart').onclick = $('new-session').onclick;
$('end').onclick = () => void submit(true);
$('delete').onclick = () => void deleteSession();
$('history-toggle').onclick = () => {
  if ($('workspace').classList.contains('history-open')) {
    hideHistory();
    return;
  }
  $('workspace').classList.add('history-open');
  $('history-toggle').setAttribute('aria-expanded', 'true');
  $('history-toggle').querySelector('use').setAttribute('href', '#i-close');
  $('new-session').focus();
};
document.querySelector('.history-scrim').onclick = () => {
  hideHistory();
  $('history-toggle').focus();
};
$('workspace').addEventListener('keydown', event => {
  if (event.key === 'Escape' && $('workspace').classList.contains('history-open')) {
    hideHistory();
    $('history-toggle').focus();
  }
});
$('analysis-open').onclick = () => $('analysis-dialog').showModal();
for (const button of document.querySelectorAll('[data-close-dialog]')) {
  button.onclick = () => button.closest('dialog').close();
}

for (const tab of tabs) {
  tab.onclick = () => selectTab(tab);
  tab.onkeydown = event => {
    const offset = event.key === 'ArrowRight' ? 1 : event.key === 'ArrowLeft' ? -1 : 0;
    if (!offset && !['Home', 'End'].includes(event.key)) return;
    event.preventDefault();
    const index = (tabs.indexOf(tab) + offset + tabs.length) % tabs.length;
    selectTab(event.key === 'Home' ? tabs[0] : event.key === 'End' ? tabs.at(-1) : tabs[index], true);
  };
}

window.addEventListener('storage', event => {
  if (!event.key?.startsWith(historyPrefix)) return;
  const id = event.key.slice(historyPrefix.length);
  const entry = readRecord(event.newValue);
  if (entry?.id === id) records.set(id, entry);
  else records.delete(id);
  renderHistory();
});
window.addEventListener('scammind-persistence-failed', () => {
  $('sync-error').textContent = language === 'en'
    ? 'A session has not synced to history yet. Keep this page open and check again later.'
    : 'Có phiên chưa đồng bộ được lịch sử. Hãy giữ trang mở và kiểm tra lại sau.';
  $('sync-error').hidden = false;
});
window.addEventListener('scammind-text', event => {
  if (!current?.pending || !event.detail.path.endsWith('/' + current.pending) || view === 'report') return;
  let bubble = $('live-response');
  if (!bubble) {
    bubble = node('div', '', 'bubble'); bubble.id = 'live-response';
    bubble.append(node('strong', 'ScamMind'), node('div', '', 'message-content'));
    $('messages').append(bubble);
  }
  window.ScamMindAssessment.renderMessage(bubble.querySelector('.message-content'), event.detail.text);
  $('messages').scrollTop = $('messages').scrollHeight;
});

loadHistory();
view = locationView();
const scenario = new URLSearchParams(location.search).get('scenario');
window.scamInitialScenario = scenario;
applyLanguage();
const saved = records.get(readValue(sessionStorage, activeKey));
if (saved && saved.view === view && view !== 'sandbox') void openSession(saved, false);
