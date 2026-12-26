(() => {
  'use strict';
  const search = document.querySelector('#search');
  const category = document.querySelector('#category');
  const sort = document.querySelector('#sort');
  const list = document.querySelector('#project-list');
  const count = document.querySelector('#result-count');
  const clear = document.querySelector('#clear');
  const empty = document.querySelector('#empty');
  if (!list || !search || !category || !sort) return;
  const cards = Array.from(list.querySelectorAll('.project-card'));
  const fold = value => String(value || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  let raf = 0;
  const run = () => {
    const terms = fold(search.value).trim().split(/\s+/).filter(Boolean);
    const domain = category.value;
    const ordered = cards.slice().sort((a, b) => {
      if (sort.value === 'title') return a.dataset.title.localeCompare(b.dataset.title);
      if (sort.value === 'oldest') return a.dataset.updated.localeCompare(b.dataset.updated);
      return b.dataset.updated.localeCompare(a.dataset.updated);
    });
    const fragment = document.createDocumentFragment();
    let visible = 0;
    ordered.forEach(card => {
      const haystack = fold(card.dataset.search);
      const show = (!domain || card.dataset.category === domain) && terms.every(t => haystack.includes(t));
      card.hidden = !show;
      if (show) visible += 1;
      fragment.appendChild(card);
    });
    list.appendChild(fragment);
    count.textContent = `${visible} of ${cards.length} projects`;
    empty.hidden = visible !== 0;
    const url = new URL(location.href);
    if (search.value.trim()) url.searchParams.set('q', search.value.trim()); else url.searchParams.delete('q');
    if (category.value) url.searchParams.set('domain', category.value); else url.searchParams.delete('domain');
    history.replaceState(null, '', url.pathname + url.search + url.hash);
  };
  const schedule = () => { cancelAnimationFrame(raf); raf = requestAnimationFrame(run); };
  search.addEventListener('input', schedule);
  category.addEventListener('change', schedule);
  sort.addEventListener('change', schedule);
  clear.addEventListener('click', () => { search.value = ''; category.value = ''; sort.value = 'recent'; search.focus(); run(); });
  document.addEventListener('keydown', e => {
    if (e.key === '/' && !['INPUT','TEXTAREA','SELECT'].includes(document.activeElement.tagName)) { e.preventDefault(); search.focus(); }
    if (e.key === 'Escape' && document.activeElement === search) { search.blur(); }
  });
  const params = new URLSearchParams(location.search);
  if (params.get('q')) search.value = params.get('q');
  if (params.get('domain')) category.value = params.get('domain');
  run();
})();
