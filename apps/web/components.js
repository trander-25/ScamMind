/* UI primitives only: no API calls, session state or payment decisions. */
Object.assign(window, {ScamMindUI: (() => {
  /** @template {keyof HTMLElementTagNameMap} T
   * @param {T} tag @param {string} [text] @param {string} [className]
   * @returns {HTMLElementTagNameMap[T]} */
  function element(tag, text = '', className = '') {
    const item = document.createElement(tag);
    item.textContent = text;
    item.className = className;
    return item;
  }

  /** @param {string} name @param {string} [label] */
  function icon(name, label = '') {
    const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    const use = document.createElementNS(svg.namespaceURI, 'use');
    use.setAttribute('href', '#i-' + name);
    if (label) {svg.setAttribute('role', 'img');svg.setAttribute('aria-label', label);}
    else svg.setAttribute('aria-hidden', 'true');
    svg.append(use);
    return svg;
  }

  /** Native button; pass feature callbacks from the caller.
   * @param {{label:string, onClick?:(event:MouseEvent)=>void, variant?:string,
   * className?:string, disabled?:boolean, type?:'button'|'submit'|'reset'}} options */
  function button({label, onClick, variant = 'secondary', className = '', disabled = false, type = 'button'}) {
    const item = element('button', '', 'ui-button ' + className);
    if (label) item.append(element('span', label, 'button-label'));
    if (variant === 'primary' && label) {
      const arrow = icon('arrow');
      arrow.classList.add('button-arrow');
      item.append(arrow);
    }
    item.dataset.variant = variant;
    item.type = type;
    item.disabled = disabled;
    if (onClick) item.addEventListener('click', onClick);
    return item;
  }

  /** Label wraps its control; supports input and textarea without framework state.
   * @param {{label:string, id:string, value?:string|number, type?:string, maxLength?:number}} options */
  function field({label, id, value = '', type = 'text', maxLength = type === 'textarea' ? 64000 : 2000}) {
    const group = element('label', '', 'field');
    group.htmlFor = id;
    group.append(element('span', label));
    const input = element(type === 'textarea' ? 'textarea' : 'input');
    input.id = id;
    if (input instanceof HTMLInputElement) input.type = type;
    input.value = String(value);
    input.maxLength = maxLength;
    group.append(input);
    return group;
  }

  /** @param {string} label @param {string} [tone] @param {string} [className] */
  function badge(label, tone = 'brand', className = '') {
    const item = element('span', label, 'ui-badge ' + className);
    item.dataset.tone = tone;
    return item;
  }

  /** Update an existing live region, keeping its identity and focus stable.
   * @param {HTMLElement} target @param {string} message @param {string} [tone] */
  function alert(target, message, tone = 'error') {
    target.textContent = message;
    target.dataset.tone = tone;
    target.hidden = !message;
  }

  /** @param {HTMLButtonElement} active @param {HTMLButtonElement[]} tabs @param {boolean} [focus] */
  function selectTab(active, tabs, focus = false) {
    for (const tab of tabs) {
      const selected = tab === active;
      tab.setAttribute('aria-selected', String(selected));
      tab.tabIndex = selected ? 0 : -1;
      const panel = document.getElementById(tab.getAttribute('aria-controls') || '');
      if (panel) panel.hidden = !selected;
    }
    if (focus) active.focus();
  }

  /** @param {HTMLElement} target @param {string} value */
  function inline(target, value) {
    for (const part of value.split(/(\*\*[^*\n]+\*\*)/g)) {
      target.append(part.startsWith('**') && part.endsWith('**')
        ? element('strong', part.slice(2, -2)) : document.createTextNode(part));
    }
  }

  /** Small safe text grammar: paragraphs, bullets and bold. Never model HTML.
   * @param {HTMLElement} target @param {unknown} value */
  function renderMessage(target, value) {
    const fragment = document.createDocumentFragment();
    let list = null;
    for (const line of String(value || '').split('\n').map(value => value.trim())) {
      if (!line) {list = null;continue;}
      const bullet = line.match(/^(?:[-*•]|\d+[.)])\s+(.+)/);
      if (bullet) {
        if (!list) {list = element('ul');fragment.append(list);}
        const item = element('li');inline(item, bullet[1]);list.append(item);
      } else {
        list = null;const paragraph = element('p');inline(paragraph, line);fragment.append(paragraph);
      }
    }
    target.replaceChildren(fragment);
  }

  /** @type {Map<string, Promise<void>>} */
  const scripts = new Map();
  /** @param {string} src */
  function loadScript(src) {
    if (!scripts.has(src)) scripts.set(src, new Promise((resolve, reject) => {
      const script = document.createElement('script');
      script.src = src;
      script.onload = () => resolve();
      script.onerror = () => {scripts.delete(src);script.remove();reject(new Error('UI module unavailable'));};
      document.head.append(script);
    }));
    return scripts.get(src);
  }

  return {element, icon, button, field, badge, alert, selectTab, renderMessage, loadScript};
})()});
