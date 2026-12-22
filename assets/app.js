(function () {
  'use strict';

  const STORAGE_KEY = 'aerodisc.measurements.v2';
  const boxes = Array.from(document.querySelectorAll('input[data-check]'));
  const total = boxes.length;
  const fill = document.getElementById('progress-fill');
  const text = document.getElementById('progress-text');
  const resetBtn = document.getElementById('reset-checks');

  function read() {
    try {
      const parsed = JSON.parse(localStorage.getItem(STORAGE_KEY) || '{}');
      return parsed && typeof parsed === 'object' ? parsed : {};
    } catch (e) {
      return {};
    }
  }

  function write(state) {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
    } catch (e) {
      /* localStorage недоступен — просто не сохраняем */
    }
  }

  function update() {
    const done = boxes.filter((b) => b.checked).length;
    if (fill) fill.style.width = total ? `${(done / total) * 100}%` : '0%';
    if (text) text.textContent = `${done} / ${total} замеров`;
    boxes.forEach((b) => {
      const card = b.closest('[data-measure]');
      if (card) card.classList.toggle('is-done', b.checked);
    });
  }

  if (total) {
    const state = read();
    boxes.forEach((b) => {
      b.checked = Boolean(state[b.dataset.check]);
      b.addEventListener('change', () => {
        const next = read();
        if (b.checked) next[b.dataset.check] = true;
        else delete next[b.dataset.check];
        write(next);
        update();
      });
    });
    update();
    if (resetBtn) {
      resetBtn.addEventListener('click', () => {
        boxes.forEach((b) => { b.checked = false; });
        write({});
        update();
      });
    }
  }

  // Подсветка текущего раздела в меню
  const links = Array.from(document.querySelectorAll('.nav a[href^="#"]'));
  if ('IntersectionObserver' in window && links.length) {
    const byId = new Map(links.map((a) => [a.getAttribute('href').slice(1), a]));
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        links.forEach((a) => a.classList.remove('is-current'));
        const active = byId.get(entry.target.id);
        if (active) active.classList.add('is-current');
      });
    }, { rootMargin: '-30% 0px -60% 0px', threshold: 0.01 });
    byId.forEach((_, id) => {
      const el = document.getElementById(id);
      if (el) observer.observe(el);
    });
  }
})();
