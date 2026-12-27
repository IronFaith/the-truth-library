const input = document.querySelector('#q');
const page = document.querySelector('#page');
const url = new URL(location);
const normalize = value => value.toLowerCase().normalize('NFD')
  .replace(/[\u0300-\u036f’']/g, '').replace(/[^a-z0-9]+/g, ' ').trim();

const menu = document.querySelector('#menu');
const back = document.querySelector('#back');
const home = document.querySelector('.brand');
const previous = document.referrer && new URL(document.referrer);
const internal = previous && previous.origin === location.origin &&
  new URL('.', previous).href === new URL('.', location).href;
function navigation(atHome = false) {
  if (atHome) home.setAttribute('aria-current','page');
  else home.removeAttribute('aria-current');
  back.hidden = atHome;
}
navigation();
function markArea(area) {
  for (const link of document.querySelectorAll('[data-area]')) {
    if (link.dataset.area === area) link.setAttribute('aria-current', 'true');
    else link.removeAttribute('aria-current');
  }
}
menu.addEventListener('focusout', event => {
  if (event.relatedTarget && !menu.contains(event.relatedTarget)) menu.open = false;
});
back.onclick = event => {
  if (internal || history.state?.guided) {
    event.preventDefault();
    history.back();
  }
};
document.addEventListener('click', event => {
  if (!menu.contains(event.target) || event.target.closest('a')) menu.open = false;
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && menu.open) {
    menu.open = false;
    menu.querySelector('summary').focus();
  }
  if (event.key !== '/' || event.ctrlKey || event.altKey || event.metaKey || document.querySelector('dialog[open]') ||
      event.target.matches('input,select,textarea')) return;
  event.preventDefault();
  if (!input) location.href = 'topics.html#q';
  else input.focus();
});

const guide = document.querySelector('#guide');
if (guide) {
  for (const button of guide.querySelectorAll('.row-question button')) {
    button.onclick = () => {
      const panel = document.getElementById(button.getAttribute('aria-controls'));
      panel.hidden = !panel.hidden;
      button.setAttribute('aria-expanded', !panel.hidden);
      button.textContent = panel.hidden ? 'Sources' : 'Hide sources';
    };
  }
  // Preserve old search bookmarks after moving the index to Topics.
  if (url.searchParams.has('q') || url.searchParams.has('category') ||
      ['#q', '#browse'].includes(url.hash)) {
    location.replace('topics.html' + url.search + url.hash);
  }
  const steps = [...guide.querySelectorAll('.visit-step')];
  const profiles = [...guide.querySelectorAll('template[data-name]')];
  const result = guide.querySelector('#result');
  const priority = guide.querySelector('#priority');
  function showCase(index) {
    priority.selectedIndex = index;
    guide.querySelector('#first-visit').hidden = index !== 0;
    guide.querySelectorAll('.visit-case').forEach((el, i) => el.hidden = i + 1 !== index);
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
    const matches = ranked.filter(item => item.score === best).map(item => item.profile);
    const verdict = guide.querySelector('#verdict');
    const pick = guide.querySelector('#pick');
    const alternatives = guide.querySelector('#alternatives');
    verdict.textContent = !best ? 'No preferences selected' :
      `${best} of ${answered} ${answered === 1 ? 'answer matches' : 'answers match'} · ${matches.length > 1 ? 'Tied starting points' : 'First visit'}`;
    alternatives.replaceChildren();
    pick.replaceChildren();
    if (!best) {
      journey.match(null);
      pick.innerHTML = `<h2>Start with something you can see.</h2>
        <p>At a baptism, who goes into the water? Baptists wait for someone to choose faith. The other five churches also baptize babies. Ask each church why.</p>
        <div class="choices"><a href="traditions.html?topic=infants">Compare baptism in all six churches</a>
        <a href="index.html?start=identify">Identify a church by its service</a>
        <a href="traditions.html">Compare all teachings</a></div>`;
      return;
    }
    function display(profile) {
      pick.replaceChildren(profile.content.cloneNode(true));
      pick.querySelectorAll('[data-position]').forEach((li, i) => {
        if (answers[i] === 'skip') li.remove();
        else if (li.dataset.position !== answers[i]) {
          li.className = 'different';
          li.prepend('Different from your answer — ');
        }
      });
      const reasons = [...pick.querySelectorAll('[data-position]')].map(li => li.textContent);
      journey.match({id:profile.id.slice(6), score:best, total:answered, tied:matches.length > 1, reasons});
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
    if (matches.length > 1) {
      const intro = document.createElement('p');
      intro.textContent = 'These fit equally well. Choose one to see what to test.';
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
    const choice = matches.find(profile => profile.id === history.state.pick);
    if (matches.length === 1 || choice) display(choice || matches[0]);
    else journey.match(null);
  }

  function render(focus) {
    const {step, answers = []} = history.state || {};
    const screen = history.state?.screen || new URL(location).searchParams.get('start');
    let active = guide.querySelector('#welcome');
    if (screen === 'guide') active = guide.querySelector('#start');
    if (['find', 'catholic', 'church', 'identify'].includes(screen)) active = document.getElementById(screen);
    if (screen === 'evidence') {
      active = guide.querySelector('#biblical-start');
      showCase(history.state?.priority || 0);
    }
    if (screen === 'faith') active = guide.querySelector('#opening');
    if (screen === 'followup' && step !== undefined) {
      active = guide.querySelector('#followup');
      for (const el of active.querySelectorAll('[data-question]')) el.hidden = el.dataset.question !== step;
    }
    if (screen === 'visit') {
      active = steps[answers.length] || result;
      if (active === result) recommend(answers);
    }
    for (const el of guide.querySelectorAll(':scope > div > :is(div,section)')) el.hidden = el !== active;
    navigation(active.id === 'welcome');
    markArea(active.id === 'welcome' ? '' : screen === 'catholic' ? 'traditions' :
      ['faith', 'followup'].includes(screen) ? 'topics' : 'explore');
    const heading = active.querySelector('[data-question]:not([hidden]) h2, :scope > h2, h1, #verdict, [for=priority]');
    if (heading) document.title = heading.textContent + ' · The Truth';
    guide.classList.toggle('show-result', active === result || ['evidence', 'identify', 'catholic'].includes(screen));
    guide.parentElement.classList.toggle('in-guide', active.id !== 'welcome');
    if (focus) {
      active.querySelector(':not([hidden]) > [tabindex="-1"]')?.focus({preventScroll: true});
      window.scrollTo(0, 0);
    }
  }
  function go(state) {
    history.pushState({...state, guided:true}, '', `index.html?start=${state.screen === 'followup' ? 'faith' : state.screen}`);
    render(true);
  }
  guide.onclick = event => {
    const button = event.target.closest('button');
    if (!button) return;
    if (button.matches('[data-begin]')) {
      steps.forEach(el => el.querySelector('.hint').open = false);
      go({screen: 'visit', answers: []});
    }
    if (button.matches('[data-step]')) go({screen: 'followup', step: button.dataset.step});
    if (button.matches('[data-answer]')) {
      go({screen: 'visit', answers: [...(history.state?.answers || []), button.dataset.answer]});
    }
    if (button.matches('.go-back')) history.back();
  };
  window.addEventListener('popstate', () => render(true));
  render(false);
}

// The same controls page through debates, research chapters and discussion slides.
const reader = document.querySelector('.reader');
if (reader) {
  const parts = [...reader.querySelectorAll(':scope > [data-label]')];
  const brief = !!reader.closest('.brief');
  const controls = document.createElement('div');
  controls.className = 'reader-controls';
  controls.innerHTML = brief ? '<div role="group" aria-label="Question sections"></div>' :
    '<select aria-label="Jump to section"></select><button type="button">Show all</button>';
  reader.prepend(controls);
  const pager = document.createElement('div');
  pager.className = 'pager';
  pager.innerHTML = '<button>Previous</button><span role="status"></span><button>Next</button>';
  reader.append(pager);
  const selector = controls.querySelector('select');
  const buttons = [];
  let current = 0;
  const families = reader.querySelectorAll('[data-family]');
  if (families.length) {
    function markFamily() {
      for (const row of families) row.classList.toggle('my-family', row.dataset.family === journey.church);
    }
    markFamily();
    document.addEventListener('churchchange', markFamily);
  }
  function show(index, move = false) {
    current = index;
    parts.forEach((part, n) => {
      part.hidden = index !== -1 && n !== index;
      buttons[n]?.setAttribute('aria-pressed', index === n);
    });
    if (selector) {
      selector.value = String(index);
      controls.querySelector('button').textContent = index < 0 ? 'One at a time' : 'Show all';
    }
    pager.hidden = index < 0;
    if (!brief) {
      const intro = reader.parentElement.querySelectorAll(':scope > p');
      for (const paragraph of intro) paragraph.hidden = index > 0;
    }
    pager.firstElementChild.disabled = index <= 0;
    pager.lastElementChild.disabled = index === parts.length - 1;
    pager.lastElementChild.textContent = brief && parts[index+1] ? 'Next: ' + parts[index+1].dataset.label : 'Next';
    pager.querySelector('span').textContent = `${reader.dataset.unit} ${index+1} of ${parts.length}`;
    reader.style.setProperty('--read', `${(index+1)*100/parts.length}%`);
    if (move) {
      const target = new URL(location);
      if (!brief || !target.hash.startsWith('#read-')) {
        target.hash = index < 0 ? '' : brief ? parts[index].id : parts[index].querySelector('h2').id;
      }
      history.replaceState({...history.state, part:index}, '', target);
      reader.scrollIntoView({block:'start'});
    }
  }
  parts.forEach((part, n) => {
    if (selector) selector.add(new Option(part.dataset.label, n));
    else {
      const button = document.createElement('button');
      button.textContent = part.dataset.label;
      button.setAttribute('aria-controls', part.id);
      button.onclick = () => show(n, true);
      controls.firstElementChild.append(button);
      buttons.push(button);
    }
  });
  if (selector) {
    selector.add(new Option('All sections', -1));
    selector.onchange = () => show(Number(selector.value), true);
    controls.querySelector('button').onclick = () => show(current < 0 ? 0 : -1, true);
  }
  function turn(offset) {
    show(current + offset, true);
    (buttons[current] || selector).focus({preventScroll:true});
  }
  pager.firstElementChild.onclick = () => turn(-1);
  pager.lastElementChild.onclick = () => turn(1);
  function restorePart() {
    const fragment = document.getElementById(location.hash.slice(1));
    const match = parts.findIndex(part => part.contains(fragment));
    show(match >= 0 ? match : history.state?.part ?? 0);
    if (match >= 0) reader.scrollIntoView();
  }
  restorePart();
  window.addEventListener('hashchange', restorePart);
}

const library = document.querySelector('#library');
if (library) {
  const buttons = [...library.querySelectorAll('.switches button')];
  buttons.forEach((button, i) => button.onclick = () => {
    buttons.forEach(b => b.setAttribute('aria-pressed', b === button));
    for (const item of library.querySelectorAll('.entry')) {
      const discussion = item.dataset.kind.startsWith('Discussion');
      item.hidden = i === 1 ? discussion : i === 2 && !discussion;
    }
    history.replaceState({...history.state, format:i}, '');
  });
  buttons[history.state?.format || 0].click();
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
  const links = [...compare.querySelectorAll('[data-key]')];
  const names = new Map(links.map(a => [a.dataset.key, a.textContent]));
  const params = url.searchParams;
  const anchor = location.hash.slice(1);
  const left = names.has(anchor) ? anchor : names.has(params.get('left')) ? params.get('left') : '';
  const right = left && left !== params.get('right') && names.has(params.get('right')) ? params.get('right') : '';
  const selected = [left, right].filter(Boolean);
  const topic = document.getElementById('topic-' + params.get('topic'));
  const choosing = params.has('pair');
  function path(values) {
    const query = new URLSearchParams(Object.entries(values).filter(([,v]) => v));
    return 'traditions.html' + (query.size ? '?' + query : '');
  }
  const title = compare.querySelector('h1');
  const overview = compare.querySelector('#overview');
  const map = compare.querySelector('#church-map');
  if (left) {
    map.href += '?church=' + left;
    map.textContent = 'Explore ' + names.get(left);
  }
  const guideLink = compare.querySelector('#guided-pair');
  guideLink.hidden = !!left && !right;
  if (right) guideLink.href += `&left=${left}&right=${right}`;
  compare.querySelector('#pair-picker').hidden = !choosing;
  compare.querySelector('#change').hidden = choosing;
  compare.querySelector(':scope > .scope').hidden = choosing;
  overview.hidden = choosing || !!topic;
  if (choosing) {
    const local = !left && params.get('pair') === 'independent';
    const example = compare.querySelector('#choose-example');
    const start = topic ? topic.id.slice(6) : 'trinity';
    const lesson = `index.html?lesson=${start}`;
    const withLocal = key => `${lesson}&view=independent&with=${key}`;
    example.hidden = local;
    if (left) example.href = withLocal(left);
    else example.href = path({pair:'independent', topic:params.get('topic')});
    title.textContent = local ? 'Compare a non-denominational church with…' :
      left ? `Compare ${names.get(left)} with…` : 'Which church should we look at first?';
    for (const link of links) {
      link.hidden = link.dataset.key === left;
      link.href = local ? withLocal(link.dataset.key) : left ? `${lesson}&left=${left}&right=${link.dataset.key}` :
        path({left:link.dataset.key, pair:1, topic:params.get('topic')});
    }
  } else {
    title.textContent = selected.map(key => names.get(key)).join(' vs. ') || 'Compare churches';
    for (const link of overview.querySelectorAll('[data-topic]')) {
      link.href = path({left, right, topic:link.dataset.topic});
    }
    if (selected.length && !topic) {
      for (const row of overview.querySelectorAll('tr, .line')) {
        const cells = [...row.querySelectorAll('[data-col]')];
        cells.forEach(cell => cell.hidden = !selected.includes(cell.dataset.col));
        for (const key of selected) row.append(cells.find(cell => cell.dataset.col === key));
      }
      overview.style.setProperty('--cols', selected.length);
      overview.querySelector('.matrix-help').textContent = 'Select a teaching to read the reasons, Bible passages and church documents.';
    }
    const change = compare.querySelector('#other-topic');
    change.hidden = !topic;
    change.href = path({left, right});
    const all = compare.querySelector('#all-churches');
    all.hidden = !left;
    all.href = path({topic:params.get('topic')});
    const pair = compare.querySelector('#other-church');
    pair.href = path({left, pair:1, topic:params.get('topic')});
    if (left) pair.textContent = 'Add a church to compare';
    if (right) pair.textContent = 'Change second church';
  }
  compare.classList.toggle('six', !selected.length && !choosing && !topic);
  compare.classList.toggle('two', !!right);
  for (const section of compare.querySelectorAll('.teaching')) section.hidden = choosing || section !== topic;
  for (const row of compare.querySelectorAll('[data-church], .profile')) {
    const index = selected.indexOf(row.dataset.church || row.id);
    row.hidden = choosing || ((selected.length > 0 || row.classList.contains('profile')) && index < 0);
    row.classList.toggle('first', index === 0);
    row.classList.toggle('second', index === 1);
  }
  if (names.has(anchor)) document.getElementById(anchor).querySelector('details').open = true;
  if (!overview.hidden) {
    // Move the original evidence into the row. Direct topic links, including
    // links from the source index, still open their standalone comparison.
    const rows = [...overview.querySelectorAll('tbody tr')];
    const controls = overview.querySelector('#show-rows');
    let opened;
    function closeRow() {
      if (!opened) return;
      const {link, section, holder} = opened;
      link.setAttribute('aria-expanded', 'false');
      section.hidden = true;
      document.querySelector('#comparison').append(section);
      holder.remove();
      opened = null;
    }
    function toggleRow(row, link, section, restoring = false) {
      const closing = opened?.link === link;
      closeRow();
      history.replaceState({...history.state, openTopic:closing ? null : link.dataset.topic}, '');
      if (closing) return;
      const holder = document.createElement('tr');
      holder.className = 'inline-case';
      const target = holder.insertCell();
      target.colSpan = 1 + (selected.length || names.size);
      target.append(section);
      section.hidden = false;
      row.after(holder);
      link.setAttribute('aria-expanded', 'true');
      opened = {link, section, holder};
      if (restoring) return;
      const top = row.getBoundingClientRect().top;
      const offset = document.querySelector('header').offsetHeight + overview.querySelector('thead').offsetHeight;
      if (top < offset || top > innerHeight / 2) window.scrollBy(0, top - offset - 4);
    }
    for (const row of rows) {
      const link = row.querySelector('[data-topic]');
      const section = document.getElementById('topic-' + link.dataset.topic);
      link.setAttribute('aria-expanded', 'false');
      link.setAttribute('aria-controls', section.id);
      const values = [...row.querySelectorAll('[data-reading-key]:not([hidden])')].map(cell => cell.dataset.readingKey);
      const count = row.querySelector('th small');
      if (count) {
        count.hidden = values.length === 1;
        count.textContent = `${values.filter(v => v === 'Yes').length} of ${values.length} say yes`;
      }
      row.dataset.mode = new Set(values).size === 1 ? 'same' : 'different';
      row.onclick = event => {
        if (event.target.closest('button')) return;
        if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        if (window.getSelection().toString() && !event.target.closest('a')) return;
        toggleRow(row, link, section);
      };
    }
    if (selected.length !== 1) {
      controls.hidden = false;
      overview.querySelector('.matrix-help').textContent = 'Select any answer to trace its evidence. Filters compare short answers, not biblical accuracy.';
      const buttons = [...controls.querySelectorAll('button')];
      for (const button of buttons) {
        const mode = button.dataset.mode;
        const matches = row => mode === 'all' || row.dataset.mode === mode;
        button.append(` (${rows.filter(matches).length})`);
        button.onclick = () => {
          closeRow();
          history.replaceState({...history.state, filter:mode, openTopic:null}, '');
          for (const b of buttons) b.setAttribute('aria-pressed', b === button);
          for (const row of rows) row.hidden = !matches(row);
          overview.querySelector('table').hidden = !rows.some(matches);
        };
      }
    }
    const {filter, openTopic} = history.state || {};
    if (filter && !controls.hidden) [...controls.children].find(b => b.dataset.mode === filter)?.click();
    const restored = rows.find(row => row.querySelector('a').dataset.topic === openTopic);
    if (restored && !restored.hidden) toggleRow(restored, restored.querySelector('a'), document.getElementById('topic-' + openTopic), true);
  }
}
revealSection();

const position = document.querySelector('#position');
if (position) {
  const next = document.querySelector('#next');
  if (url.searchParams.get('from') === 'catholic') {
    back.href = 'index.html?start=catholic';
    const question = document.createElement('a');
    question.href = back.href;
    question.className = 'crumb';
    question.textContent = 'Catholic and Protestant questions';
    position.replaceChildren(question);
    const nextQuestion = next.querySelector('.next a');
    if (!nextQuestion.search) nextQuestion.search = '?from=catholic';
  }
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
  const list = document.querySelector(page ? '.sources' : '#debates');
  const lookup = document.querySelector('#lookup');
  const load = document.querySelector('#load');
  const groups = document.querySelector('#groups');
  let allQuestions = groups && url.searchParams.get('category') === 'All';
  let limit = 12;
  const records = cards.map(el => ({
    el, extra: el.hasAttribute('data-extra'),
    title: normalize(el.querySelector('h3, .ref').textContent),
    visible: normalize(el.textContent + ' ' + (el.dataset.alias || '')),
    full: ''
  }));
  let kind = filters.find(b => b.textContent === url.searchParams.get('category')) || filters[0];
  input.value = url.searchParams.get('q') || '';
  if (page && url.searchParams.get('page') === 'index') url.searchParams.set('page', 'conclusions');
  if (page && [...page.options].some(o => o.value === url.searchParams.get('page'))) {
    page.value = url.searchParams.get('page');
  }
  function update(event) {
    if (event?.target !== load) limit = 12;
    const q = input.value.trim();
    const query = normalize(q);
    const words = query.split(' ').filter(Boolean);
    const filtered = kind !== filters[0];
    if (page) document.querySelector('#source-scope').textContent = page.value ? page.selectedOptions[0].text : '';
    const hasFilters = !!(q || filtered || page?.value || allQuestions);
    if (groups) {
      groups.hidden = hasFilters;
      document.querySelector('#debates').hidden = !hasFilters;
      document.querySelector('#question-filters').hidden = !hasFilters || !!q;
      reset.textContent = q ? 'Clear search' : 'Change topic';
    }
    filters.forEach(b => b.setAttribute('aria-pressed', b === kind));
    const results = [];
    for (const {el, extra, title, visible, full} of records) {
      const matches = (!filtered || el.dataset.kind === kind.textContent) &&
        (!extra || q) && (!page?.value || el.dataset.pages.split(' ').includes(page.value)) &&
        words.every(w => visible.includes(w) || full.includes(w));
      el.hidden = !matches;
      if (!matches) continue;
      const rank = title === query ? 0 : words.every(w => title.includes(w)) ? 1 :
        words.every(w => visible.includes(w)) ? 2 : 3;
      results.push({el, rank});
    }
    const total = results.length;
    results.sort((a, b) => a.rank - b.rank);
    // Keep keyboard traversal in the same order as the ranked matches.
    for (const {el} of results) list.append(el);
    if (load) {
      results.slice(limit).forEach(({el}) => el.hidden = true);
      load.hidden = total <= limit;
      load.textContent = `Show ${Math.min(12, total - limit)} more sources`;
    }
    if (lookup) {
      lookup.hidden = !q;
      lookup.href = 'sources.html?q=' + encodeURIComponent(q);
      lookup.textContent = `Find “${q}” in sources`;
    }
    status.textContent = !hasFilters && !page ? '' : total ?
      `${total} ${page ? 'source' : 'page'}${total === 1 ? '' : 's'} found` :
      'No matches. Try fewer words or clear the filters.';
    reset.hidden = !hasFilters;
    for (const [key, value] of Object.entries({q, category: (filtered || allQuestions) && kind.textContent, page: page?.value})) {
      if (value) url.searchParams.set(key, value);
      else url.searchParams.delete(key);
    }
    if (url.search !== location.search) history.replaceState(null, '', url.pathname + url.search + location.hash);
  }
  for (const b of filters) b.onclick = () => {
    kind = b;
    if (groups) allQuestions = b === filters[0];
    update();
  };
  reset.onclick = () => {
    if (groups) {
      allQuestions = false;
    }
    kind = filters[0];
    input.value = '';
    if (page) page.value = '';
    update();
    input.focus();
  };
  input.oninput = () => {
    if (groups && input.value.trim()) {
      kind = filters[0];
      allQuestions = false;
    }
    update();
  };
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
  if (location.hash === '#q') input.focus({preventScroll:true});
}
