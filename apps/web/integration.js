/* Copy examples only. Integration documentation never executes a request or reads credentials. */
document.addEventListener('click', async event => {
  const button = event.target.closest('[data-copy-code]');
  if (!button) return;
  const code = document.getElementById(button.dataset.copyCode);
  if (!code) return;
  try {
    await navigator.clipboard.writeText(code.textContent);
    button.textContent = window.scamLocale === 'en' ? 'Copied' : 'Đã sao chép';
  } catch {
    const range = document.createRange();
    range.selectNodeContents(code);
    const selection = getSelection();
    selection?.removeAllRanges();selection?.addRange(range);
    button.textContent = window.scamLocale === 'en' ? 'Code selected' : 'Đã chọn mã';
  }
  setTimeout(() => {button.textContent = window.scamLocale === 'en' ? 'Copy' : 'Sao chép';}, 1600);
});
