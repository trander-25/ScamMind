// Demo metadata only. Trusted partner controls are reconstructed on the server, not posted from this list.
window.ScamMindScenariosReady = fetch('/v1/demo/scenarios').then(response => {
  if (!response.ok) throw new Error('Demo scenarios unavailable');
  return response.json();
}).then(({scenarios}) => {
  if (!Array.isArray(scenarios) || !scenarios.length ||
      scenarios.some(item => !item.receiver_risk || !item.recipient_type || !Number.isInteger(item.balance))) {
    throw new Error('Demo scenarios are unavailable for this frontend version');
  }
  window.ScamMindScenarios = scenarios;
});
