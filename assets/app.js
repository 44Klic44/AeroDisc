(function () {
  'use strict';

  const STORAGE_KEY = 'aerodisc.measurements.v1';
  const checkboxes = Array.from(document.querySelectorAll('#measure-grid input[type="checkbox"][data-check]'));
  const countEl = document.getElementById('check-count');
  const totalEl = document.getElementById('check-total');
  const resetBtn = document.getElementById('reset-checks');

  function readState() {
    try {
      const raw = window.localStorage.getItem(STORAGE_KEY);
      const parsed = raw ? JSON.parse(raw) : {};
      return parsed && typeof parsed === 'object' ? parsed : {};
    } catch (error) {
      return {};
    }
  }

  function writeState(state) {
    try {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
    } catch (error) {
      /* localStorage может быть отключён — чек-лист продолжит работать без сохранения */
    }
  }

  function updateCounter() {
    const done = checkboxes.filter((box) => box.checked).length;
    if (countEl) countEl.textContent = String(done);
    if (totalEl) totalEl.textContent = String(checkboxes.length);
  }

  if (checkboxes.length) {
    const state = readState();
    for (const box of checkboxes) {
      box.checked = Boolean(state[box.dataset.check]);
      box.addEventListener('change', () => {
        const next = readState();
        if (box.checked) next[box.dataset.check] = true;
        else delete next[box.dataset.check];
        writeState(next);
        updateCounter();
      });
    }
    updateCounter();

    if (resetBtn) {
      resetBtn.addEventListener('click', () => {
        for (const box of checkboxes) box.checked = false;
        writeState({});
        updateCounter();
      });
    }
  }

  // Подсветка активного раздела в навигации
  const navLinks = Array.from(document.querySelectorAll('.nav a[href^="#"]'));
  const sections = navLinks
    .map((link) => document.querySelector(link.getAttribute('href')))
    .filter(Boolean);

  if ('IntersectionObserver' in window && sections.length) {
    const byId = new Map(navLinks.map((link) => [link.getAttribute('href').slice(1), link]));
    const observer = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          if (!entry.isIntersecting) continue;
          for (const link of navLinks) link.classList.remove('is-current');
          const active = byId.get(entry.target.id);
          if (active) active.classList.add('is-current');
        }
      },
      { rootMargin: '-35% 0px -55% 0px', threshold: 0.01 }
    );
    for (const section of sections) observer.observe(section);
  }
})();
