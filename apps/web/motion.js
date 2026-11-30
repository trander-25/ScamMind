/* A one-time story reveal; main content is visible when JS or motion support is absent. */
(() => {
  const preference = matchMedia('(prefers-reduced-motion: reduce)');
  const seen = new WeakSet();
  const items = [...document.querySelectorAll('[data-reveal]')];
  if (!('IntersectionObserver' in window)) return;
  const observer = new IntersectionObserver(entries => {
    for (const entry of entries) if (entry.isIntersecting) show(entry.target);
  }, {threshold:.08, rootMargin:'0px 0px -4% 0px'});

  function show(item) {
    seen.add(item);
    if (item.classList.contains('reveal-pending')) {
      const finish = event => {
        if (event.target !== item || event.propertyName !== 'transform') return;
        item.classList.remove('reveal-armed');
        item.removeEventListener('transitionend', finish);
      };
      item.addEventListener('transitionend', finish);
    }
    item.classList.remove('reveal-pending');
    observer.unobserve(item);
  }
  function prepare() {
    if (preference.matches) {
      observer.disconnect();
      for (const item of items) item.classList.remove('reveal-pending', 'reveal-armed');
      return;
    }
    for (const item of items) {
      if (seen.has(item) || !item.getClientRects().length) continue;
      if (item.getBoundingClientRect().top < innerHeight - 16) {show(item);continue;}
      item.classList.add('reveal-armed', 'reveal-pending');
      observer.observe(item);
    }
  }
  // Route changes can make the landing visible after the common shell has loaded.
  new MutationObserver(() => requestAnimationFrame(prepare)).observe(document.documentElement,
    {attributes:true, attributeFilter:['data-view']});
  preference.addEventListener('change', prepare);
  document.addEventListener('focusin', event => {
    const pending = event.target.closest?.('.reveal-pending');
    if (pending) show(pending);
  });
  requestAnimationFrame(prepare);

  // Ambient decoration has its own lifecycle; it never drives navigation or feature state.
  const sections = [...document.querySelectorAll('[data-ambient]')];
  const hero = document.querySelector('.hero');
  const toggle = document.getElementById('ambient-toggle');
  if (!hero || !toggle || !sections.length) return;
  const visible = new Set();
  const finePointer = matchMedia('(hover: hover) and (pointer: fine)');
  let paused = false;
  let pointerFrame = 0;
  let pointerX = 0;
  let pointerY = 0;

  function resetPointer() {
    cancelAnimationFrame(pointerFrame);
    pointerFrame = 0;
    hero.style.removeProperty('--hero-x');
    hero.style.removeProperty('--hero-y');
  }
  function syncAmbient() {
    const enabled = !paused && !preference.matches && !document.hidden &&
      document.documentElement.dataset.view === 'home';
    for (const section of sections) section.toggleAttribute('data-ambient-active', enabled && visible.has(section));
    toggle.hidden = preference.matches;
    toggle.textContent = document.documentElement.lang === 'en'
      ? (paused ? 'Resume effects' : 'Pause effects')
      : (paused ? 'Bật hiệu ứng' : 'Tắt hiệu ứng');
    if (!enabled) resetPointer();
  }
  const ambientObserver = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (entry.isIntersecting) visible.add(entry.target);
      else visible.delete(entry.target);
    }
    syncAmbient();
    if (!visible.has(hero)) resetPointer();
  }, {threshold:0});
  for (const section of sections) ambientObserver.observe(section);
  toggle.addEventListener('click', () => {paused = !paused;syncAmbient();});
  hero.addEventListener('pointermove', event => {
    if (event.pointerType === 'touch' || !finePointer.matches || !hero.hasAttribute('data-ambient-active')) return;
    pointerX = event.clientX;pointerY = event.clientY;
    if (pointerFrame) return;
    pointerFrame = requestAnimationFrame(() => {
      pointerFrame = 0;
      const rect = hero.getBoundingClientRect();
      const x = Math.max(-1, Math.min(1, (pointerX - rect.left) / rect.width * 2 - 1));
      const y = Math.max(-1, Math.min(1, (pointerY - rect.top) / rect.height * 2 - 1));
      hero.style.setProperty('--hero-x', `${(x * 12).toFixed(2)}px`);
      hero.style.setProperty('--hero-y', `${(y * 8).toFixed(2)}px`);
    });
  }, {passive:true});
  hero.addEventListener('pointerleave', resetPointer);
  finePointer.addEventListener('change', resetPointer);
  preference.addEventListener('change', syncAmbient);
  document.addEventListener('visibilitychange', syncAmbient);
  new MutationObserver(syncAmbient).observe(document.documentElement,
    {attributes:true, attributeFilter:['data-view', 'lang']});
  syncAmbient();
})();
