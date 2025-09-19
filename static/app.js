document.addEventListener('alpine:init', () => {
  // Alpine stores can be added if needed
});

function showToast(message, type = 'success') {
  const container = document.getElementById('toast-container');
  if (!container) return;
  const el = document.createElement('div');
  el.className = `alert ${type === 'error' ? 'alert-error' : type === 'warning' ? 'alert-warning' : 'alert-success'} shadow`;
  el.innerHTML = `<span>${message}</span>`;
  container.appendChild(el);
  setTimeout(() => {
    el.classList.add('opacity-0');
    setTimeout(() => el.remove(), 300);
  }, 3000);
}

document.addEventListener('htmx:afterSwap', (e) => {
  const tgt = e.target;
  if (tgt && tgt.matches && tgt.matches('#toast-container')) {
    // auto-dismiss handled in server or here as needed
  }
});

window.App = { showToast };


