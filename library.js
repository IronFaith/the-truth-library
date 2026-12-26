const input = document.querySelector('#q');
const page = document.querySelector('#page');
const url = new URL(location);
const normalize = value => value.toLowerCase().normalize('NFD')
  .replace(/[\u0300-\u036f’']/g, '').replace(/[^a-z0-9]+/g, ' ').trim();

document.addEventListener('keydown', event => {
  if (event.key !== '/' || event.ctrlKey || event.altKey || event.metaKey ||
      event.target.matches('input,select,textarea')) return;
  event.preventDefault();
  if (!input) location.href = 'index.html#q';
  else input.focus();
});

if (input) {
  const filters = [...document.querySelectorAll('.filters button')];
  const cards = [...document.querySelectorAll('.entry, .sources li')];
  const status = document.querySelector('#status');
  const reset = document.querySelector('#reset');
  const more = document.querySelector('#more');
  const lookup = document.querySelector('#lookup');
  const records = cards.map(el => ({
    el, extra: !!el.closest('#more'),
    title: normalize(el.querySelector('h3, .ref').textContent),
    visible: normalize(el.textContent + ' ' + (el.dataset.alias || '')),
    full: ''
  }));
  let kind = filters.find(b => b.textContent === url.searchParams.get('category')) || filters[0];
  input.value = url.searchParams.get('q') || '';
  if (page && [...page.options].some(o => o.value === url.searchParams.get('page'))) {
    page.value = url.searchParams.get('page');
  }
  function update() {
    const q = input.value.trim();
    const words = normalize(q).split(' ').filter(Boolean);
    const filtered = kind !== filters[0];
    const hasFilters = !!(q || filtered || page?.value);
    filters.forEach(b => b.setAttribute('aria-pressed', b === kind));
    let total = 0, extras = 0;
    for (const {el, extra, title, visible, full} of records) {
      const matches = (!filtered || el.dataset.kind === kind.textContent) &&
        (!extra || q) && (!page?.value || el.dataset.pages.split(' ').includes(page.value)) &&
        words.every(w => visible.includes(w) || full.includes(w));
      el.hidden = !matches;
      if (!matches) continue;
      if (extra) extras++;
      total++;
      el.style.order = words.every(w => title.includes(w)) ? 0 :
        words.every(w => visible.includes(w)) ? 1 : 2;
    }
    if (more) {
      more.hidden = !extras;
      lookup.hidden = !q;
      lookup.href = 'sources.html?q=' + encodeURIComponent(q);
      lookup.textContent = `Find “${q}” in sources →`;
    }
    status.textContent = !hasFilters && !page ? '' : total ?
      `${total} ${page ? 'source' : 'page'}${total === 1 ? '' : 's'} found` :
      'No matches. Try fewer words or clear the filters.';
    reset.hidden = !hasFilters;
    for (const [key, value] of Object.entries({q, category: filtered && kind.textContent, page: page?.value})) {
      if (value) url.searchParams.set(key, value);
      else url.searchParams.delete(key);
    }
    if (url.search !== location.search) history.replaceState(null, '', url.pathname + url.search + location.hash);
  }
  for (const b of filters) b.onclick = () => { kind = b; update(); };
  reset.onclick = () => {
    kind = filters[0];
    input.value = '';
    if (page) page.value = '';
    update();
    input.focus();
  };
  input.oninput = update;
  input.form.onsubmit = event => {
    event.preventDefault();
    update();
    (document.querySelector('#browse') || status).scrollIntoView();
  };
  if (page) page.onchange = update;
  else fetch('search.json').then(r => r.json()).then(index => {
    for (const row of records) row.full = normalize(index[row.el.dataset.id]);
    update();
  }).catch(() => { input.placeholder = 'Search titles and summaries'; });
  update();
  if (location.hash === '#q') input.focus();
}
