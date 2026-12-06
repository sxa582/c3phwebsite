(() => {
  'use strict';
  const menu = document.querySelector('.menu-button');
  const nav = document.querySelector('#site-nav');
  const closeMenu = (returnFocus = false) => {
    nav.classList.remove('open');
    menu.setAttribute('aria-expanded', 'false');
    menu.setAttribute('aria-label', 'Open navigation');
    if (returnFocus) menu.focus();
  };
  menu.textContent = '';
  menu.setAttribute('aria-label', 'Open navigation');
  menu.addEventListener('click', () => {
    const expanded = menu.getAttribute('aria-expanded') !== 'true';
    nav.classList.toggle('open', expanded);
    menu.setAttribute('aria-expanded', String(expanded));
    menu.textContent = expanded ? 'Close' : '';
    menu.setAttribute('aria-label', expanded ? 'Close navigation' : 'Open navigation');
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && nav.classList.contains('open')) closeMenu(true);
  });
  document.addEventListener('click', event => {
    if (!event.target.closest('.nav-shell')) closeMenu();
  });
  nav.addEventListener('click', event => {
    if (event.target.closest('a')) closeMenu();
  });
  const desktop = window.matchMedia('(min-width: 961px)');
  desktop.addEventListener('change', () => closeMenu());
  document.querySelectorAll('[data-current-year]').forEach(el => { el.textContent = new Date().getFullYear(); });

  const filters = document.querySelector('#publication-filters');
  if (!filters) return;
  const search = document.querySelector('#publication-search');
  const investigator = document.querySelector('#publication-investigator');
  const year = document.querySelector('#publication-year');
  const cards = [...document.querySelectorAll('.pub-card')];
  const count = document.querySelector('#publication-count');
  const empty = document.querySelector('#publication-empty');
  const pager = document.querySelector('.publication-pagination');
  const prev = document.querySelector('#publication-prev');
  const next = document.querySelector('#publication-next');
  const pageLabel = document.querySelector('#publication-page');
  const pageSize = 25;
  let page = 1;
  const params = new URLSearchParams(location.search);
  search.value = params.get('q') || '';
  if ([...investigator.options].some(o => o.value === params.get('investigator'))) investigator.value = params.get('investigator');
  if ([...year.options].some(o => o.value === params.get('year'))) year.value = params.get('year');
  const normalize = value => value.normalize('NFKD').replace(/[\u0300-\u036f]/g, '').toLowerCase().trim();
  const searchable = new Map(cards.map(card => [card, normalize(card.dataset.search)]));
  function filter(resetPage = true, updateUrl = true) {
    if (resetPage) page = 1;
    const words = normalize(search.value).split(/\s+/).filter(Boolean);
    const matches = cards.filter(card => (!investigator.value || card.dataset.investigators.split(' ').includes(investigator.value)) && (!year.value || card.dataset.year === year.value) && words.every(word => searchable.get(card).includes(word)));
    const pages = Math.max(1, Math.ceil(matches.length / pageSize));
    page = Math.min(page, pages);
    cards.forEach(card => { card.hidden = true; });
    matches.slice((page - 1) * pageSize, page * pageSize).forEach(card => { card.hidden = false; });
    count.textContent = matches.length ? `${matches.length} matching publications · Showing ${(page - 1) * pageSize + 1}–${Math.min(page * pageSize, matches.length)}` : '0 matching publications';
    empty.hidden = matches.length !== 0;
    pager.hidden = matches.length <= pageSize;
    prev.disabled = page === 1;
    next.disabled = page === pages;
    pageLabel.textContent = `Page ${page} of ${pages}`;
    if (updateUrl) {
      const query = new URLSearchParams();
      if (search.value.trim()) query.set('q', search.value.trim());
      if (investigator.value) query.set('investigator', investigator.value);
      if (year.value) query.set('year', year.value);
      history.replaceState(null, '', location.pathname + (query.size ? '?' + query : '') + location.hash);
    }
  }
  filters.addEventListener('submit', event => event.preventDefault());
  search.addEventListener('input', () => filter());
  investigator.addEventListener('change', () => filter());
  year.addEventListener('change', () => filter());
  filters.addEventListener('reset', event => {
    event.preventDefault();
    search.value = ''; investigator.value = ''; year.value = '';
    filter(); search.focus();
  });
  const changePage = delta => {
    page += delta; filter(false);
    count.scrollIntoView({block:'center',behavior:'instant'});
    count.tabIndex = -1; count.focus({preventScroll:true});
  };
  prev.addEventListener('click', () => changePage(-1));
  next.addEventListener('click', () => changePage(1));
  document.querySelectorAll('[data-chart-year]').forEach(button => {
    button.addEventListener('click', () => {
      year.value = button.dataset.chartYear;
      investigator.value = button.dataset.chartInvestigator;
      search.value = ''; filter();
      filters.scrollIntoView({block:'center',behavior:'instant'});
      year.focus({preventScroll:true});
    });
  });
  filter(true, false);
})();
