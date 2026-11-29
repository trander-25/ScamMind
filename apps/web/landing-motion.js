(() => {
  const pointerMotion = matchMedia('(hover: hover) and (pointer: fine) and (prefers-reduced-motion: no-preference)');

  for (const surface of document.querySelectorAll('[data-spotlight]')) {
    const parallax = surface.hasAttribute('data-parallax');
    let frame = 0;

    function reset() {
      cancelAnimationFrame(frame);
      surface.removeAttribute('data-tracking');
    }

    surface.addEventListener('pointermove', event => {
      if (!pointerMotion.matches || event.pointerType !== 'mouse') return;
      cancelAnimationFrame(frame);
      frame = requestAnimationFrame(() => {
        const bounds = surface.getBoundingClientRect();
        const x = event.clientX - bounds.left;
        const y = event.clientY - bounds.top;
        surface.style.setProperty('--spot-x', x + 'px');
        surface.style.setProperty('--spot-y', y + 'px');
        if (parallax) {
          surface.style.setProperty('--art-x', (x / bounds.width - .5) * 16 + 'px');
          surface.style.setProperty('--art-y', (y / bounds.height - .5) * 16 + 'px');
          surface.setAttribute('data-tracking', '');
        }
      });
    }, {passive: true});
    surface.addEventListener('pointerleave', reset, {passive: true});
    pointerMotion.addEventListener('change', reset);
  }
})();
