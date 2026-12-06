document.addEventListener('DOMContentLoaded', () => {
  const root = document.querySelector('[data-messages-page]');
  if (!root) return;
  const picker = document.getElementById('conversation-picker');
  if (picker && window.matchMedia('(min-width: 701px)').matches) picker.open = true;
  const status = document.getElementById('messages-status');
  status.hidden = false;
  let busy = false;
  async function markRead() {
    const form = document.querySelector('[data-read-form]');
    if (!form || document.hidden) return;
    const response = await fetch(form.action, {
      method: 'POST', credentials: 'same-origin', body: new FormData(form),
      headers: { 'X-Read-Receipt': '1' }
    });
    if (!response.ok || response.redirected) throw new Error('read');
    form.remove();
    document.querySelector('.conversation-link[aria-current] .unread-badge')?.remove();
  }
  async function refresh() {
    if (busy || document.hidden) return;
    busy = true;
    try {
      const response = await fetch(root.dataset.refreshUrl, { credentials: 'same-origin', cache: 'no-store' });
      if (!response.ok || response.redirected) throw new Error('refresh');
      const page = new DOMParser().parseFromString(await response.text(), 'text/html');
      const before = document.getElementById('thread-messages');
      const after = page.getElementById('thread-messages');
      if (before && after && before.dataset.version !== after.dataset.version) {
        before.replaceWith(after);
        status.textContent = 'Conversa actualitzada.';
      }
      // Preserve keyboard focus while updating the list and the composer draft.
      const links = document.getElementById('conversation-links');
      if (!links.contains(document.activeElement)) links.replaceChildren(...page.getElementById('conversation-links').childNodes);
      for (const id of ['read-controls', 'sending-state']) {
        const target = document.getElementById(id);
        if (target && !target.contains(document.activeElement)) target.replaceChildren(...page.getElementById(id).childNodes);
      }
      const composer = document.querySelector('.message-composer fieldset');
      if (composer) composer.disabled = page.querySelector('.message-composer fieldset').disabled;
      if (window.lucide) window.lucide.createIcons();
      await markRead();
      status.textContent = 'Missatges actualitzats. Es comproven cada 15 segons.';
    } catch {
      status.textContent = 'No hem pogut actualitzar. Torna-ho a provar amb Actualitzar.';
    } finally { busy = false; }
  }
  // Reads are explicit CSRF-protected commands, never side effects of a GET.
  refresh();
  window.setInterval(refresh, 15000);
  document.addEventListener('visibilitychange', () => { if (!document.hidden) refresh(); });
});
