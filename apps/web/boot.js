/* Runs before first paint: prevent the wrong route flashing, without waiting for the app. */
(() => {
  const routes = {'/protect':'personal', '/sandbox':'sandbox', '/developers':'developers'};
  const legacy = new URLSearchParams(location.search).get('view');
  const view = ['personal','sandbox','report'].includes(legacy) ? legacy : routes[location.pathname] || 'home';
  document.documentElement.dataset.view = view;
})();
