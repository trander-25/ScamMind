window.ScamMindAssessment = (() => {
  const text = (vi, en) => window.scamLocale === 'en' ? en : vi;
  function element(tag, content = '', className = '') {
    const item = document.createElement(tag);
    item.textContent = content;
    item.className = className;
    return item;
  }
  function inline(target, value) {
    for (const part of value.split(/(\*\*[^*\n]+\*\*)/g)) {
      target.append(part.startsWith('**') && part.endsWith('**')
        ? element('strong', part.slice(2, -2)) : document.createTextNode(part));
    }
  }
  function renderMessage(target, value) {
    target.replaceChildren();
    let list = null;
    for (const line of String(value || '').split('\n').map(value => value.trim())) {
      if (!line) { list = null; continue; }
      const bullet = line.match(/^(?:[-*•]|\d+[.)])\s+(.+)/);
      if (bullet) {
        if (!list) { list = element('ul'); target.append(list); }
        const item = element('li'); inline(item, bullet[1]); list.append(item);
      } else {
        list = null; const paragraph = element('p'); inline(paragraph, line); target.append(paragraph);
      }
    }
  }
  function suggestions(response) {
    return [...new Set([...(response?.suggested_questions || []), ...(response?.quick_replies || [])])].slice(0, 3);
  }
  function context(value) {
    return ({FULL_CONTEXT: 'Full Context', PARTIAL_CONTEXT: 'Partial Context', LIMITED_CONTEXT: 'Limited Context'})[value] || '—';
  }
  function risk(value) {
    return {
      high: text('Tạm hoãn và xác minh', 'Pause and verify'),
      elevated: text('Cần xác minh thêm', 'Further verification needed'),
      low: text('Chưa thấy dấu hiệu bổ sung', 'No additional indicators'),
      unknown: text('Chưa đủ thông tin', 'Insufficient information')
    }[value] || text('Chưa phân tích', 'Not assessed');
  }
  function render(target, state, evolution = []) {
    target.replaceChildren();
    if (!state) {
      target.append(element('p', text('Đánh giá xuất hiện sau khi bạn yêu cầu kiểm tra.', 'Your assessment appears after you request a check.'), 'muted'));
      return;
    }
    const badge = element('div', risk(state.decision?.risk_level), 'risk-card');
    badge.dataset.risk = state.decision?.risk_level || 'unknown';
    target.append(badge, element('p', context(state.context_level), 'context-badge'));
    if (evolution.length > 1) target.append(element('p', evolution.map(context).join(' → '), 'context-evolution'));
    if (state.decision) target.append(element('p', window.scamLocale === 'en'
      ? state.decision.action.replaceAll('_', ' ') : state.decision.summary));
    if (state.response?.verification_checklist?.length) {
      target.append(element('h3', text('Hướng dẫn xác minh', 'Verification guidance')));
      const list = element('ul');
      for (const value of state.response.verification_checklist) list.append(element('li', value));
      target.append(list);
    }
    const report = state.intelligence;
    if (report) {
      for (const [title, values] of [
        [text('Thông tin đã biết', 'Known facts'), report.observed_facts],
        [text('Dấu hiệu có căn cứ', 'Grounded indicators'), report.risk_signals]
      ]) {
        if (!values?.length) continue;
        target.append(element('h3', title));
        for (const finding of values) {
          const source = state.evidence.find(item => item.evidence_id === finding.evidence_id);
          const block = element('blockquote', finding.excerpt);
          if (source) block.append(element('small', source.source_type + ' · ' + text('Chưa xác minh độc lập', 'Not independently verified')));
          target.append(block);
        }
      }
      if (report.missing_information?.length) {
        target.append(element('h3', text('Thông tin còn thiếu', 'Missing information')), element('p', report.missing_information.join(' · ')));
      }
      const uncertainties = {high: text('Cao', 'High'), moderate: text('Vừa', 'Moderate'), low: text('Thấp', 'Low')};
      target.append(element('p', text('Độ bất định của đánh giá', 'Assessment uncertainty') + ' · ' + (uncertainties[report.uncertainty] || '—'), 'muted'));
    }
    if (state.evidence?.length) {
      const details = element('details');
      details.append(element('summary', text('Bằng chứng đã cung cấp', 'Submitted evidence')));
      for (const source of state.evidence) details.append(element('blockquote', source.content),
        element('small', source.source_type + ' · ' + text('Chưa xác minh độc lập', 'Not independently verified')));
      target.append(details);
    }
  }
  return {element, context, risk, render, text, renderMessage, suggestions};
})();
