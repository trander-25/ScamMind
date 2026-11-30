window.ScamMindAssessment = (() => {
  const text = (vi, en) => window.scamLocale === 'en' ? en : vi;
  const {element, renderMessage} = window.ScamMindUI;
  function suggestions(response) {
    return [...new Set([...(response?.suggested_questions || []), ...(response?.quick_replies || [])])].slice(0, 3);
  }
  function context(value) {
    return ({FULL_CONTEXT: text('Đã đủ bối cảnh', 'Enough context'),
      PARTIAL_CONTEXT: text('Có một phần bối cảnh', 'Partial context'),
      LIMITED_CONTEXT: text('Còn ít thông tin', 'Limited information')})[value] || '—';
  }
  function risk(value) {
    return {
      high: text('Tạm hoãn và xác minh', 'Pause and verify'),
      elevated: text('Cần xác minh thêm', 'Further verification needed'),
      low: text('Chưa thấy dấu hiệu bổ sung', 'No additional indicators'),
      unknown: text('Chưa kết luận rủi ro', 'Risk not established')
    }[value] || text('Chưa phân tích', 'Not assessed');
  }
  function sourceName(value) {
    return ({user_reported: text('Bạn cung cấp', 'Provided by you'),
      external_conversation: text('Đoạn hội thoại', 'Conversation excerpt'),
      partner_provided: text('Ngân hàng hoặc ví cung cấp', 'Provided by the bank or wallet')})[value]
      || text('Nội dung được cung cấp', 'Submitted information');
  }
  function render(target, state, evolution = []) {
    target.replaceChildren();
    if (!state) {
      target.append(element('p', text('Đánh giá xuất hiện sau khi bạn yêu cầu kiểm tra.', 'Your assessment appears after you request a check.'), 'muted'));
      return;
    }
    const group = title => {
      const section = element('section', '', 'assessment-group');
      section.append(element('h3', title));
      target.append(section);
      return section;
    };
    const overview = element('div', '', 'assessment-overview');
    const badge = element('div', risk(state.decision?.risk_level), 'risk-card');
    badge.dataset.risk = state.decision?.risk_level || 'unknown';
    overview.append(badge, window.ScamMindUI.badge(context(state.context_level), 'brand', 'context-badge'));
    target.append(overview);
    if (evolution.length > 1) target.append(element('p', evolution.map(context).join(' → '), 'context-evolution'));
    if (state.decision) {
      const descriptions = {
        ASK_CONTEXT: 'More information is needed about the purpose and circumstances of this payment.',
        PAUSE_AND_VERIFY: 'Pause and verify this request through an independent channel.',
        RECOMMEND_VERIFICATION: 'Verify the requests identified in the information you shared.',
        NO_ADDITIONAL_WARNING: 'No additional intervention is supported by the supplied information. This is not a payment safety confirmation.',
        END_SESSION: 'Further questions have ended according to your choice or the session limit.'
      };
      const description = window.scamLocale === 'en' ? descriptions[state.decision.action] : state.decision.summary;
      if (description) group(text('Việc nên làm', 'What to do')).append(element('p', description));
    }
    if (state.response?.verification_checklist?.length) {
      const guidance = group(text('Cách kiểm chứng', 'How to verify'));
      const list = element('ul');
      for (const value of state.response.verification_checklist) list.append(element('li', value));
      guidance.append(list);
    }
    const report = state.intelligence;
    if (report) {
      for (const [title, values] of [
        [text('Thông tin đã biết', 'Known facts'), report.observed_facts],
        [text('Dấu hiệu có căn cứ', 'Grounded indicators'), report.risk_signals]
      ]) {
        if (!values?.length) continue;
        const findings = group(title);
        for (const finding of values) {
          const source = state.evidence.find(item => item.evidence_id === finding.evidence_id);
          const block = element('blockquote', finding.excerpt);
          if (source) block.append(element('small', sourceName(source.source_type) + ' · ' + text('Chưa xác minh độc lập', 'Not independently verified')));
          findings.append(block);
        }
      }
      if (report.missing_information?.length) {
        const missing = element('ul');
        for (const value of report.missing_information) missing.append(element('li', value));
        group(text('Điều cần làm rõ', 'What needs clarification')).append(missing);
      }
      const uncertainties = {high: text('Cao', 'High'), moderate: text('Vừa', 'Moderate'), low: text('Thấp', 'Low')};
      target.append(element('p', text('Độ bất định của đánh giá', 'Assessment uncertainty') + ' · ' + (uncertainties[report.uncertainty] || '—'), 'muted'));
    }
    if (state.evidence?.length) {
      const sources = group(text('Nội dung đã cung cấp', 'Submitted information'));
      for (const source of state.evidence) {
        const quote = element('blockquote', source.content);
        quote.append(element('small', sourceName(source.source_type) + ' · ' + text('Chưa xác minh độc lập', 'Not independently verified')));
        sources.append(quote);
      }
    }
  }
  return {element, context, risk, render, text, renderMessage, suggestions};
})();
