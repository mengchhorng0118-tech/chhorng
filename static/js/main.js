/* =================================================================
   MedCore Clinic — Main JavaScript
================================================================= */

document.addEventListener('DOMContentLoaded', function () {

  // ── Sidebar toggle ─────────────────────────────────────────────
  const sidebar = document.getElementById('mc-sidebar');
  const toggleBtn = document.getElementById('mcSidebarToggle');

  if (toggleBtn && sidebar) {
    toggleBtn.addEventListener('click', function () {
      if (window.innerWidth <= 576) {
        sidebar.classList.toggle('mc-show-mobile');
      } else {
        sidebar.classList.toggle('mc-collapsed');
        localStorage.setItem('mcSidebarCollapsed', sidebar.classList.contains('mc-collapsed'));
      }
    });
  }

  // Restore sidebar state
  if (sidebar && localStorage.getItem('mcSidebarCollapsed') === 'true' && window.innerWidth > 576) {
    sidebar.classList.add('mc-collapsed');
  }

  // ── Nav entrance animation ──────────────────────────────────────
  const navItems = document.querySelectorAll('#mcSidebarNav .mc-nav-item');
  navItems.forEach(function (el) {
    const delay = parseInt(el.dataset.delay || 0, 10) * 40;
    setTimeout(function () { el.classList.add('mc-visible'); }, delay);
  });

  // ── Notification badge ──────────────────────────────────────────
  function fetchNotifCount() {
    const url = document.body.dataset.notifUrl;
    if (!url) return;
    fetch(url)
      .then(r => r.json())
      .then(data => {
        const dot  = document.getElementById('mc-notif-dot');
        const cnt  = document.getElementById('sidebar-notif-count');
        if (dot)  dot.style.display  = data.count > 0 ? 'block' : 'none';
        if (cnt) {
          if (data.count > 0) {
            cnt.textContent = data.count;
            cnt.style.display = 'inline';
          } else {
            cnt.style.display = 'none';
          }
        }
      })
      .catch(() => {});
  }
  fetchNotifCount();

  // ── KPI count-up ────────────────────────────────────────────────
  document.querySelectorAll('[data-countup]').forEach(function (el) {
    const target = parseFloat(el.dataset.countup);
    const isMoney = el.dataset.money === '1';
    if (isNaN(target) || target === 0) return;
    let current = 0;
    const steps = 50;
    const inc = target / steps;
    let count = 0;
    const timer = setInterval(function () {
      current = Math.min(current + inc, target);
      count++;
      el.textContent = isMoney
        ? '$' + current.toFixed(2)
        : Math.round(current).toLocaleString();
      if (count >= steps) {
        el.textContent = isMoney ? '$' + target.toFixed(2) : target.toLocaleString();
        clearInterval(timer);
      }
    }, 18);
  });

  // ── Auto-dismiss alerts ─────────────────────────────────────────
  document.querySelectorAll('.alert.alert-dismissible').forEach(function (el) {
    setTimeout(function () {
      const a = bootstrap.Alert.getOrCreateInstance(el);
      if (a) a.close();
    }, 4500);
  });

  // ── Confirm delete / logout (data-confirm attribute) ──────────────
  document.querySelectorAll('[data-confirm]').forEach(function (el) {
    el.addEventListener('click', function (e) {
      if (!confirm(el.dataset.confirm)) e.preventDefault();
    });
  });

  // ── BMI calculator ──────────────────────────────────────────────
  const wt = document.getElementById('id_weight');
  const ht = document.getElementById('id_height');
  const bm = document.getElementById('id_bmi');
  if (wt && ht && bm) {
    function calcBMI() {
      const w = parseFloat(wt.value), h = parseFloat(ht.value);
      if (w > 0 && h > 0) bm.value = (w / ((h / 100) ** 2)).toFixed(2);
    }
    wt.addEventListener('input', calcBMI);
    ht.addEventListener('input', calcBMI);
  }

  // ── Invoice line total ──────────────────────────────────────────
  const qty = document.getElementById('id_quantity');
  const prc = document.getElementById('id_unit_price');
  if (qty && prc) {
    function updateLine() {
      const q = parseFloat(qty.value) || 0, p = parseFloat(prc.value) || 0;
      const preview = document.getElementById('line-total-preview');
      if (preview) preview.textContent = '$' + (q * p).toFixed(2);
    }
    qty.addEventListener('input', updateLine);
    prc.addEventListener('input', updateLine);
  }

  // ── Bootstrap tooltips ─────────────────────────────────────────
  document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach(function (el) {
    new bootstrap.Tooltip(el);
  });

});
