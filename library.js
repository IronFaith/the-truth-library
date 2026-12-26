const input = document.querySelector('#q');
const page = document.querySelector('#page');
const url = new URL(location);
const normalize = value => value.toLowerCase().normalize('NFD')
  .replace(/[\u0300-\u036f’']/g, '').replace(/[^a-z0-9]+/g, ' ').trim();

document.addEventListener('keydown', event => {
  if (event.key !== '/' || event.ctrlKey || event.altKey || event.metaKey ||
      event.target.matches('input,select,textarea')) return;
  event.preventDefault();
  if (!input) location.href = 'topics.html#q';
  else input.focus();
});

const guide = document.querySelector('#guide');
if (guide) {
  // Preserve old search bookmarks after moving the index to Topics.
  if (url.searchParams.has('q') || url.searchParams.has('category') ||
      ['#q', '#browse'].includes(url.hash)) {
    location.replace('topics.html' + url.search + url.hash);
  }
  const steps = [...guide.querySelectorAll('.visit-step')];
  const profiles = [...guide.querySelectorAll('template[data-name]')];
  const result = guide.querySelector('#result');
  guide.querySelector('.start-actions').hidden = false;
  const explore = document.querySelector('#explore');
  explore.hidden = false;
  explore.onclick = () => go({screen: 'faith'});
  const priority = guide.querySelector('#priority');
  function showCase(index) {
    priority.selectedIndex = index;
    guide.querySelectorAll('.visit-case').forEach((el, i) => el.hidden = i !== index);
  }
  priority.onchange = () => {
    history.replaceState({...history.state, priority: priority.selectedIndex}, '');
    showCase(priority.selectedIndex);
  };

  function compareLink(first, second) {
    const positions = [...first.content.querySelectorAll('[data-position]')];
    const different = positions.find(li =>
      !second.content.querySelector(`[data-position="${li.dataset.position}"]`));
    // Template contents have no document base URL until inserted into the page.
    let topic = new URL(different.querySelector('a').getAttribute('href'), location.href).searchParams.get('topic');
    if ([first, second].every(el => el.id === 'visit-roman-catholic' || el.id === 'visit-eastern-orthodox')) {
      topic = 'papacy';
    }
    return `traditions.html?left=${first.id.slice(6)}&right=${second.id.slice(6)}&topic=${topic}`;
  }

  function recommend(answers) {
    const answered = answers.filter(a => a !== 'skip').length;
    const ranked = profiles.map(profile => {
      const positions = [...profile.content.querySelectorAll('[data-position]')];
      const score = positions.filter((li, i) => li.dataset.position === answers[i]).length;
      return {profile, score};
    }).sort((a, b) => b.score - a.score);
    const best = ranked[0].score;
    const matches = best ? ranked.filter(item => item.score === best).map(item => item.profile)
      : [document.querySelector('#visit-lutheran'), document.querySelector('#visit-baptist')];
    const verdict = guide.querySelector('#verdict');
    const pick = guide.querySelector('#pick');
    const alternatives = guide.querySelector('#alternatives');
    verdict.textContent = !best ? 'No preference yet · Two contrasting visits' :
      `${best} of ${answered} ${answered === 1 ? 'answer matches' : 'answers match'} · ${matches.length > 1 ? 'Tied starting points' : 'First visit'}`;
    function display(profile) {
      pick.replaceChildren(profile.content.cloneNode(true));
      pick.querySelectorAll('[data-position]').forEach((li, i) => {
        if (answers[i] === 'skip') li.remove();
        else if (li.dataset.position !== answers[i]) {
          li.className = 'different';
          li.prepend('Different from your answer — ');
        }
      });
      const usual = document.getElementById('visit-' + profile.dataset.compare);
      const authority = document.querySelector(`#visit-${answers[0] === 'pope' ? 'roman-catholic' : 'eastern-orthodox'}`);
      const other = ['pope', 'council'].includes(answers[0]) && authority !== profile ? authority : usual;
      const contrast = pick.querySelector('.contrast');
      if (matches.length > 1) {
        contrast.remove();
      } else {
        if (other !== usual) contrast.textContent = 'It fits your view of authority more closely. ';
        contrast.prepend(`Also consider ${other.dataset.name}. `);
        const compare = document.createElement('a');
        compare.href = compareLink(profile, other);
        compare.textContent = 'Compare these two';
        contrast.append(' ', compare);
      }
      alternatives.querySelectorAll('button').forEach(btn =>
        btn.setAttribute('aria-pressed', btn.textContent === profile.dataset.name));
    }
    alternatives.replaceChildren();
    if (matches.length > 1) {
      const intro = document.createElement('p');
      intro.textContent = best ? 'These fit equally well. Choose one to see what to test.' :
        'Try a Lutheran service and a Baptist service. Ask both what baptism does. These are contrasting examples, not a match.';
      alternatives.append(intro);
      for (const profile of matches) {
        const button = document.createElement('button');
        button.textContent = profile.dataset.name;
        button.onclick = () => {
          history.replaceState({...history.state, pick: profile.id}, '');
          display(profile);
        };
        alternatives.append(button);
      }
      if (matches.length === 2) {
        const pair = document.createElement('a');
        pair.href = compareLink(...matches);
        pair.textContent = 'Compare side by side';
        alternatives.append(pair);
      }
    }
    display(matches.find(profile => profile.id === history.state.pick) || matches[0]);
  }

  function render(focus) {
    const {screen, step, answers = []} = history.state || {};
    let active = guide.querySelector('#welcome');
    if (screen === 'evidence') {
      active = guide.querySelector('#biblical-start');
      showCase(history.state.priority || 0);
    }
    if (screen === 'faith') active = guide.querySelector('#opening');
    if (screen === 'followup') {
      active = guide.querySelector('#followup');
      for (const el of active.querySelectorAll('[data-question]')) el.hidden = el.dataset.question !== step;
    }
    if (screen === 'visit') {
      active = steps[answers.length] || result;
      if (active === result) recommend(answers);
    }
    for (const el of guide.querySelectorAll(':scope > div > :is(div,section)')) el.hidden = el !== active;
    guide.classList.toggle('show-result', active === result || screen === 'evidence');
    guide.parentElement.classList.toggle('in-guide', !!screen);
    if (focus) {
      active.querySelector(':not([hidden]) > [tabindex="-1"]').focus({preventScroll: true});
      window.scrollTo(0, 0);
    }
  }
  function go(state) {
    history.pushState(state, '');
    render(true);
  }
  document.querySelectorAll('a[href="index.html"]').forEach(link => {
    link.onclick = event => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      go({});
    };
  });
  guide.onclick = event => {
    const button = event.target.closest('button');
    if (!button) return;
    if (button.matches('[data-begin]')) go({screen: 'visit', answers: []});
    if (button.matches('#biblical')) go({screen: 'evidence'});
    if (button.matches('[data-step]')) go({screen: 'followup', step: button.dataset.step});
    if (button.matches('[data-answer]')) {
      go({screen: 'visit', answers: [...history.state.answers, button.dataset.answer]});
    }
    if (button.matches('.go-back')) history.back();
  };
  window.addEventListener('popstate', () => render(true));
  const start = url.searchParams.get('start');
  if (['evidence', 'visit', 'faith'].includes(start)) {
    history.replaceState({}, '', url.pathname);
    go({screen: start, answers: []});
  } else render(false);
}

function revealSection() {
  const section = document.getElementById(location.hash.slice(1));
  const details = section?.closest('details');
  if (details) {
    details.open = true;
    section.scrollIntoView();
  }
}
window.addEventListener('hashchange', revealSection);

const compare = document.querySelector('#compare');
if (compare) {
  const [left, right, topic] = compare.querySelectorAll('select');
  const allProfiles = compare.querySelector('#profiles');
  const overview = compare.querySelector('#overview');
  function fillOverview() {
    const items = overview.querySelector('div');
    items.replaceChildren();
    for (const option of topic.options) {
      const section = document.getElementById('topic-' + option.value);
      const row = section.querySelector(`[data-church="${left.value}"] div`);
      const link = document.createElement('a');
      link.href = `traditions.html?left=${left.value}&topic=${option.value}`;
      link.textContent = option.text;
      items.append(link, row.firstChild.textContent.trim());
    }
  }
  overview.ontoggle = () => {
    if (overview.open) fillOverview();
  };
  for (const select of [left, right, topic]) {
    const requested = url.searchParams.get(select.id);
    if ([...select.options].some(o => o.value === requested)) select.value = requested;
  }
  const linked = document.getElementById(location.hash.slice(1));
  if (linked?.classList.contains('profile')) {
    left.value = linked.id;
    linked.querySelector('details').open = true;
  }
  function fillComparison(event) {
    if (!left.value && event?.target === right && right.value) {
      left.value = right.value;
      right.value = '';
    }
    if (!left.value || right.value === left.value) right.value = '';
    for (const option of right.options) option.disabled = !!left.value && option.value === left.value;
    const selected = [left.value, right.value].filter(Boolean);
    overview.hidden = selected.length !== 1;
    if (overview.hidden) overview.open = false;
    else {
      overview.querySelector('summary').textContent =
        `See all ${topic.length} teachings: ${left.selectedOptions[0].text}`;
      if (overview.open) fillOverview();
    }
    compare.classList.toggle('two', selected.length === 2);
    for (const section of compare.querySelectorAll('.teaching')) {
      section.hidden = section.id !== 'topic-' + topic.value;
      if (section.hidden) continue;
      for (const row of section.querySelectorAll('[data-church]')) {
        const index = selected.indexOf(row.dataset.church);
        row.hidden = selected.length > 0 && index < 0;
        row.style.order = index;
      }
    }
    allProfiles.hidden = !selected.length;
    for (const profile of allProfiles.querySelectorAll('.profile')) {
      profile.hidden = !selected.includes(profile.id);
      profile.style.order = selected.indexOf(profile.id);
    }
    compare.querySelector('.turn span').textContent = `${topic.selectedIndex+1} of ${topic.length}`;
    for (const s of [left, right, topic]) {
      if (s.value) url.searchParams.set(s.id, s.value);
      else url.searchParams.delete(s.id);
    }
    if (event) history.replaceState(null, '', url.pathname + url.search);
  }
  compare.querySelector('.picker').hidden = false;
  compare.querySelector('.turn').hidden = false;
  for (const select of [left, right, topic]) select.onchange = fillComparison;
  for (const button of compare.querySelectorAll('.turn button')) {
    button.onclick = event => {
      topic.selectedIndex = (topic.selectedIndex + (button.id === 'prev' ? -1 : 1) + topic.length) % topic.length;
      fillComparison(event);
      compare.querySelector('.picker').scrollIntoView({block:'start'});
    };
  }
  fillComparison();
}
revealSection();

const position = document.querySelector('#position');
if (position) {
  const next = document.querySelector('#next');
  const originalPosition = position.innerHTML;
  const originalNext = next.innerHTML;
  function setPath() {
    const template = document.getElementById(location.hash.slice(1));
    if (template instanceof HTMLTemplateElement) {
      const steps = template.content.cloneNode(true);
      position.replaceChildren(steps.firstElementChild);
      next.replaceChildren(steps);
    } else {
      position.innerHTML = originalPosition;
      next.innerHTML = originalNext;
    }
  }
  setPath();
  window.addEventListener('hashchange', setPath);
}

if (input) {
  const filters = [...document.querySelectorAll('.filters button')];
  const cards = [...document.querySelectorAll('.entry, .sources li')];
  const status = document.querySelector('#status');
  const reset = document.querySelector('#reset');
  const more = document.querySelector('#more');
  const lookup = document.querySelector('#lookup');
  const load = document.querySelector('#load');
  let limit = 12;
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
  function update(event) {
    if (event?.target !== load) limit = 12;
    const q = input.value.trim();
    const words = normalize(q).split(' ').filter(Boolean);
    const filtered = kind !== filters[0];
    const hasFilters = !!(q || filtered || page?.value);
    filters.forEach(b => b.setAttribute('aria-pressed', b === kind));
    let total = 0, extras = 0;
    const visibleSources = [];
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
      if (page) visibleSources.push(el);
    }
    if (load) {
      visibleSources.sort((a,b) => a.style.order - b.style.order);
      visibleSources.slice(limit).forEach(el => el.hidden = true);
      load.hidden = total <= limit;
      load.textContent = `Show ${Math.min(12, total - limit)} more sources`;
    }
    if (more) {
      more.hidden = !extras;
      lookup.hidden = !q;
      lookup.href = 'sources.html?q=' + encodeURIComponent(q);
      lookup.textContent = `Find “${q}” in sources`;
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
  if (load) load.onclick = event => {
    limit += 12;
    update(event);
  };
  update();
  if (location.hash === '#q') input.focus();
}
