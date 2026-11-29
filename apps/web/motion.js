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
})();
