/* ═══════════════════════════════════════════════════════════════════════
   Biblioverse — Global JS
   Handles: avatar dropdown, message dismissal, download dropdown,
            navbar scroll behaviour, star rating hover
   ═══════════════════════════════════════════════════════════════════════ */

document.addEventListener('DOMContentLoaded', () => {

  // ─── Avatar dropdown ─────────────────────────────────────────────────
  const trigger  = document.getElementById('avatar-trigger');
  const dropdown = document.getElementById('avatar-dropdown');

  if (trigger && dropdown) {
    trigger.addEventListener('click', (e) => {
      e.stopPropagation();
      const open = dropdown.classList.toggle('is-open');
      trigger.setAttribute('aria-expanded', open);
      dropdown.setAttribute('aria-hidden', !open);
    });

    document.addEventListener('click', () => {
      dropdown.classList.remove('is-open');
      trigger.setAttribute('aria-expanded', 'false');
      dropdown.setAttribute('aria-hidden', 'true');
    });
  }

  // ─── Message dismissal ────────────────────────────────────────────────
  document.querySelectorAll('.message__close').forEach(btn => {
    btn.addEventListener('click', () => {
      btn.closest('.message')?.remove();
    });
  });

  // Auto-dismiss messages after 5 s
  setTimeout(() => {
    document.querySelectorAll('.message').forEach(msg => {
      msg.style.opacity = '0';
      msg.style.transition = 'opacity 0.4s ease';
      setTimeout(() => msg.remove(), 400);
    });
  }, 5000);

  // ─── Download dropdown ────────────────────────────────────────────────
  const downloadBtns = document.querySelectorAll('[data-download-trigger]');
  downloadBtns.forEach(btn => {
    const dropdown = btn.nextElementSibling;
    if (!dropdown) return;

    btn.addEventListener('click', (e) => {
      e.stopPropagation();
      dropdown.classList.toggle('is-open');
    });

    document.addEventListener('click', () => {
      dropdown.classList.remove('is-open');
    });
  });

  // ─── Navbar scroll shadow ─────────────────────────────────────────────
  const navbar = document.getElementById('navbar');
  if (navbar) {
    window.addEventListener('scroll', () => {
      navbar.style.borderBottomColor = window.scrollY > 10
        ? 'hsla(220, 20%, 100%, 0.12)'
        : 'hsla(220, 20%, 100%, 0.07)';
    }, { passive: true });
  }

  // Re-run Lucide after any dynamic icon injection
  if (typeof lucide !== 'undefined') {
    lucide.createIcons();
  }

});
