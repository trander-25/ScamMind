// Demo metadata only. Trusted partner controls are reconstructed on the server, not posted from this list.
window.ScamMindScenariosReady = fetch('/v1/demo/scenarios').then(response => {
  if (!response.ok) throw new Error('Demo scenarios unavailable');
  return response.json();
}).then(value => { window.ScamMindScenarios = value.scenarios; });
