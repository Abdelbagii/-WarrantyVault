/**
 * WarrantyVault — app.js
 * Shared JavaScript: sidebar toggle, delete confirm, stat counter animation
 */

/* ── Mobile sidebar ── */
function toggleSidebar() {
  const sidebar = document.getElementById('sidebar');
  const overlay = document.getElementById('overlay');
  sidebar.classList.toggle('open');
  overlay.classList.toggle('show');
}

/* ── Delete confirmation ── */
function confirmDelete(name) {
  return confirm(`Delete "${name}"?\n\nThis cannot be undone.`);
}

/* ── Animate stat counters on page load ── */
function animateCounters() {
  document.querySelectorAll('.stat-value').forEach(el => {
    const target = parseInt(el.textContent, 10);
    if (isNaN(target) || target === 0) return;
    let current  = 0;
    const step   = Math.ceil(target / 30);
    const timer  = setInterval(() => {
      current = Math.min(current + step, target);
      el.textContent = current;
      if (current >= target) clearInterval(timer);
    }, 18);
  });
}

if (document.querySelector('.stat-grid')) {
  animateCounters();
}

/* ── Highlight table row on hover (repair table) ── */
document.querySelectorAll('.repair-table tbody tr').forEach(row => {
  row.style.transition = 'background .15s ease';
});
