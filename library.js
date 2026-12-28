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
    const {answers = []} = history.state || {};
    const screen = history.state?.screen || new URL(location).searchParams.get('start');
    let active = guide.querySelector('#welcome');
    if (screen === 'guide') active = guide.querySelector('#start');
    if (['find', 'catholic', 'church', 'identify'].includes(screen)) active = document.getElementById(screen);
    if (screen === 'evidence') {
      active = guide.querySelector('#biblical-start');
      showCase(history.state?.priority || 0);
    }
    if (screen === 'faith') active = guide.querySelector('#opening');
    if (screen === 'visit') {
      active = steps[answers.length] || result;
      if (active === result) recommend(answers);
    }
    for (const el of guide.querySelectorAll(':scope > div > :is(div,section)')) el.hidden = el !== active;
    navigation(active.id === 'welcome');
    markArea(active.id === 'welcome' ? '' : screen === 'catholic' ? 'traditions' :
      screen === 'faith' ? 'topics' : 'explore');
    const heading = active.querySelector(':scope > h2, h1, #verdict, [for=priority]');
    if (heading) document.title = heading.textContent + ' · The Truth';
    guide.classList.toggle('show-result', active === result || ['evidence', 'identify', 'catholic'].includes(screen));
    guide.parentElement.classList.toggle('in-guide', active.id !== 'welcome');
    if (focus) {
      active.querySelector(':not([hidden]) > [tabindex="-1"]')?.focus({preventScroll: true});
      window.scrollTo(0, 0);
    }
  }
  function go(state) {
    history.pushState({...state, guided:true}, '', `index.html?start=${state.screen}`);
    render(true);
  }
  guide.onclick = event => {
    const button = event.target.closest('button');
    if (!button) return;
    if (button.matches('[data-begin]')) {
      go({screen: 'visit', answers: []});
    }
    if (button.matches('[data-answer]')) {
      go({screen: 'visit', answers: [...(history.state?.answers || []), button.dataset.answer]});
    }
    if (button.matches('.go-back')) history.back();
  };
  window.addEventListener('popstate', () => {
    if (new URL(location).searchParams.has('start') || guide.parentElement.classList.contains('in-guide')) render(true);
  });
  render(false);
}

// Keep the selected entry in sight without shifting the whole document.
function markReference(index, current, label) {
  for (const link of index.querySelectorAll('a')) {
    if (link === current) link.setAttribute('aria-current', 'location');
    else link.removeAttribute('aria-current');
  }
  if (current && index.clientHeight && getComputedStyle(index).overflowY === 'auto') {
    if (current.offsetTop < index.scrollTop ||
        current.offsetTop + current.offsetHeight > index.scrollTop + index.clientHeight) {
      index.scrollTop = current.offsetTop - index.clientHeight / 3;
    }
  }
  let status = index.parentElement.querySelector('.reference-status');
  if (!status) {
    status = document.createElement('span');
    status.className = 'reference-status';
    status.setAttribute('role', 'status');
    index.after(status);
  }
  status.textContent = label;
}

// Every study has a direct section index and a continuous reading option.
const reader = document.querySelector('.reader');
if (reader) {
  const headings = [...reader.querySelectorAll(':scope > section > h2[id]')];
  if (headings.length > 1) {
    const layout = document.createElement('div');
    layout.className = 'reference-layout study-layout';
    const outline = document.createElement('aside');
    outline.className = 'reference-index';
    outline.setAttribute('aria-label', 'Contents');
    outline.innerHTML = '<strong class="tag">Contents</strong>';
    const selector = document.createElement('select');
    selector.className = 'section-jump';
    selector.setAttribute('aria-label', 'Jump to section');
    const entries = [...headings, {id:'read-all', textContent:'Read all'}];
    const links = entries.map(h => {
      const link = document.createElement('a');
      link.href = '#' + h.id;
      link.textContent = h.textContent;
      outline.append(link);
      selector.add(new Option(h.textContent, h.id));
      return link;
    });
    reader.before(layout);
    layout.append(outline, selector, reader);
    function displaySection() {
      const target = document.getElementById(location.hash.slice(1));
      const all = location.hash === '#read-all';
      const index = all ? headings.length : Math.max(0, headings.findIndex(h => h.parentElement.contains(target)));
      headings.forEach((h, i) => h.parentElement.hidden = !all && i !== index);
      markReference(outline, links[index], entries[index].textContent);
      selector.selectedIndex = index;
    }
    function jump(hash) {
      if (hash !== location.hash) history.pushState({guided:true}, '', hash);
      displaySection();
      layout.scrollIntoView();
    }
    selector.onchange = () => jump('#' + selector.value);
    outline.onclick = event => {
      const link = event.target.closest('a');
      if (!link || event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
      event.preventDefault();
      jump(link.hash);
    };
    displaySection();
    window.addEventListener('popstate', displaySection);
  }
  const families = reader.querySelectorAll('[data-family]');
  if (families.length) {
    function markFamily() {
      for (const row of families) row.classList.toggle('my-family', row.dataset.family === journey.church);
    }
    markFamily();
    document.addEventListener('churchchange', markFamily);
  }
}

// Utility links should not replace the fragment that identifies the open section.
if (document.querySelector('.reference-layout')) {
  for (const link of document.querySelectorAll('.skip, footer a[href="#top"]')) {
    link.onclick = event => {
      if (event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
      event.preventDefault();
      const main = document.querySelector('main');
      main.tabIndex = -1;
      main.focus({preventScroll:true});
      window.scrollTo(0, 0);
    };
  }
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

// Compare the named claims in teachings.md. A third group keeps differences in
// emphasis or scope from turning into invented yes/no disagreements.
const pairLabels = {different:'What changes?', nuance:'Different emphasis or scope', same:'Common ground'};
function pairGroups(left, right, reading) {
  const pair = [left, right];
  const includes = key => pair.includes(key);
  const both = (...keys) => pair.every(key => keys.includes(key));
  const one = (...keys) => keys.includes(left) !== keys.includes(right);
  const ancient = ['roman-catholic', 'eastern-orthodox'];
  const priority = ['infants','baptism','communion','perseverance','scripture','papacy','salvation',
                    'confession','canon','departed','purgatory','saints','mary','trinity'];
  function mode(id) {
    // The Communion readings distinguish change of substance, sacramental
    // union, spiritual reception by faith and memorial signs.
    if (reading(id, left) === reading(id, right)) return 'same';
    switch (id) {
      case 'salvation':
        if (both(...ancient)) return 'nuance';
        return one(...ancient) ? 'different' : 'same';
      case 'baptism': return includes('baptist') ? 'different' : 'nuance';
      case 'perseverance':
        if (includes('eastern-orthodox') || includes('anglican')) return 'nuance';
        return one('reformed','baptist') ? 'different' : 'same';
      case 'departed': return one('reformed','baptist') ? 'different' : 'nuance';
      case 'confession':
        if (one(...ancient)) return 'different';
        return both('reformed','baptist') || both('anglican','lutheran') ? 'same' : 'nuance';
      case 'mary': return both(...ancient) ? 'same' : 'different';
      default: return 'different';
    }
  }
  const groups = {different:[], nuance:[], same:[]};
  for (const id of priority) groups[mode(id)].push(id);
  return groups;
}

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
  const choosing = params.has('pair') || (!left && !topic);
  function path(values) {
    const query = new URLSearchParams(Object.entries(values).filter(([,v]) => v));
    return 'traditions.html' + (query.size ? '?' + query : '');
  }
  const title = compare.querySelector('h1');
  const overview = compare.querySelector('#overview');
  const groups = right && !choosing ? pairGroups(left, right, (id, key) =>
    overview.querySelector(`[data-trace="${id}"][data-focus="${key}"]`).parentElement.dataset.readingKey) : null;
  const start = topic ? topic.id.slice(6) : groups ? groups.different[0] : 'trinity';
  const lesson = `index.html?lesson=${start}`;
  compare.querySelector('#pair-picker').hidden = !choosing;
  compare.querySelector('#change').hidden = choosing;
  overview.hidden = !!topic;
  if (choosing) {
    const example = compare.querySelector('#choose-example');
    example.dataset.key = 'independent';
    const choices = [...links, example];
    const prompt = compare.querySelector('#pair-prompt');
    const initial = prompt.textContent;
    function pick(first) {
      const current = choices.find(a => a.dataset.key === first);
      prompt.textContent = current ? `Compare ${current.textContent} with…` : initial;
      for (const link of choices) {
        const key = link.dataset.key;
        const active = key === first;
        const local = first === 'independent' || key === 'independent';
        link.setAttribute('aria-current', active ? 'true' : 'false');
        link.href = !first || active ? path({pair:1, left:active ? '' : key, topic:params.get('topic')}) :
          local ? `${lesson}&view=independent&with=${first === 'independent' ? key : first}` :
          path({left:first, right:key, topic:topic?.id.slice(6)});
        if (!first && key === 'independent') link.href = path({pair:key, topic:params.get('topic')});
        link.onclick = event => {
          if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || (first && !active)) return;
          event.preventDefault();
          pick(active ? '' : key);
        };
      }
    }
    pick(left || (params.get('pair') === 'independent' ? 'independent' : ''));
  } else {
    title.textContent = selected.map(key => names.get(key)).join(' vs. ') || 'Compare churches';
    const guideLink = compare.querySelector('#guided-pair');
    guideLink.hidden = !right;
    guideLink.href = `${lesson}&left=${left}&right=${right}`;
    for (const link of overview.querySelectorAll('[data-topic]')) {
      link.href = path({left, right, topic:link.dataset.topic});
    }
    if (selected.length && !topic) {
      for (const row of overview.querySelectorAll('tr, .line')) {
        const cells = [...row.querySelectorAll(':scope > [data-col]')];
        cells.forEach(cell => cell.hidden = !selected.includes(cell.dataset.col));
        for (const key of selected) row.append(cells.find(cell => cell.dataset.col === key));
      }
      overview.style.setProperty('--cols', selected.length);
    }
    const change = compare.querySelector('#other-topic');
    change.hidden = !topic;
    change.href = path({left, right});
    const all = compare.querySelector('#all-churches');
    all.hidden = !left;
    all.href = path({topic:params.get('topic')});
    const pair = compare.querySelector('#other-church');
    pair.href = path({left, pair:1, topic:params.get('topic')});
    pair.hidden = !left;
    if (left) pair.textContent = 'Add a church to compare';
    if (right) pair.textContent = 'Change second church';
  }
  compare.classList.toggle('six', (choosing || !selected.length) && !topic);
  compare.classList.toggle('two', !!right);
  for (const section of compare.querySelectorAll('.teaching')) section.hidden = section !== topic;
  for (const row of compare.querySelectorAll('[data-church], .profile')) {
    const index = selected.indexOf(row.dataset.church || row.id);
    row.hidden = choosing ? row.classList.contains('profile') :
      (selected.length > 0 || row.classList.contains('profile')) && index < 0;
    row.classList.toggle('first', index === 0);
    row.classList.toggle('second', index === 1);
  }
  if (names.has(anchor)) document.getElementById(anchor).querySelector('details').open = true;
  if (!overview.hidden) {
    // Move the original evidence into the row. Direct topic links, including
    // links from the source index, still open their standalone comparison.
    const rows = [...overview.querySelectorAll('tbody tr')];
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
      target.colSpan = 1 + (choosing ? names.size : selected.length || names.size);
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
      row.dataset.mode = 'overview';
      row.onclick = event => {
        if (event.target.closest('button')) return;
        if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        if (window.getSelection().toString() && !event.target.closest('a')) return;
        toggleRow(row, link, section);
      };
    }
    if (groups) {
      const table = overview.querySelector('.matrix');
      const help = overview.querySelector('.matrix-help');
      help.textContent = 'Choose a teaching to read both documents and the Bible passages.';
      const heading = document.createElement('h2');
      heading.textContent = pairLabels.different;
      help.before(heading);
      for (const [mode, ids] of Object.entries(groups)) {
        if (!ids.length) continue;
        if (mode === 'nuance') {
          const label = table.tBodies[0].insertRow();
          label.className = 'group-label';
          const cell = document.createElement('th');
          cell.colSpan = 3;
          cell.textContent = pairLabels.nuance;
          label.append(cell);
        }
        const shared = document.createElement('div');
        if (mode === 'same') {
          shared.className = 'common-ground';
          shared.innerHTML = `<h2>${pairLabels.same}</h2>`;
          table.after(shared);
        }
        for (const id of ids) {
          const link = table.querySelector(`[data-topic="${id}"]`);
          const row = link.closest('tr');
          if (mode !== 'same') {
            row.dataset.mode = mode;
            table.tBodies[0].append(row);
            continue;
          }
          const values = [...row.querySelectorAll('td:not([hidden])')].map(el => el.dataset.readingKey);
          const common = {
            confession:[left,right].includes('lutheran') ? 'Private absolution offered' : 'No required priestly confession',
            salvation:'Acquittal by faith, not earned', perseverance:'Grace can be lost',
            mary:'Affirmed'
          };
          const value = values[0] === values[1] ? values[0] : common[id];
          const item = document.createElement('a');
          item.href = link.href;
          item.textContent = `${link.textContent}: ${value || values.join(' / ')}`;
          shared.append(item);
          row.remove();
        }
      }
      overview.querySelector('.scope').textContent = 'Common ground refers only to the point named. Open a link to check qualifications in both documents.';
    }
    const {openTopic} = history.state || {};
    const restored = rows.find(row => row.querySelector('a').dataset.topic === openTopic);
    if (restored?.isConnected && !restored.hidden) toggleRow(restored, restored.querySelector('a'), document.getElementById('topic-' + openTopic), true);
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
  const cards = [...document.querySelectorAll('.entry, .sources li')];
  const status = document.querySelector('#status');
  const reset = document.querySelector('#reset');
  const list = document.querySelector(page ? '.sources' : '#debates');
  const lookup = document.querySelector('#lookup');
  const category = document.querySelector('#category');
  const expand = document.querySelector('#show-sources');
  const summaries = document.querySelector('#summaries');
  if (summaries) {
    const wide = matchMedia('(min-width: 1150px) and (min-height: 900px)');
    const density = () => {
      summaries.checked = url.searchParams.has('answers') ? url.searchParams.get('answers') === '1' : wide.matches;
    };
    wide.onchange = density;
    density();
    summaries.onchange = () => {
      url.searchParams.set('answers', summaries.checked ? '1' : '0');
      history.replaceState(history.state, '', url.pathname + url.search + location.hash);
    };
  }
  if (category && [...category.options].some(o => o.value === url.searchParams.get('category'))) {
    category.value = url.searchParams.get('category');
  }
  const records = cards.map(el => ({
    el, extra: el.hasAttribute('data-extra'),
    title: normalize(el.getAttribute('title') || el.querySelector('h3, .ref').textContent),
    visible: normalize(el.textContent + ' ' + (el.dataset.alias || '')),
    full: ''
  }));
  input.value = url.searchParams.get('q') || '';
  if (page && url.searchParams.get('page') === 'index') url.searchParams.set('page', 'conclusions');
  if (page && [...page.options].some(o => o.value === url.searchParams.get('page'))) {
    page.value = url.searchParams.get('page');
  }
  function update() {
    const q = input.value.trim();
    const query = normalize(q);
    const words = query.split(' ').filter(Boolean);
    const selected = category.value;
    if (page) document.querySelector('#source-scope').textContent = page.value ? page.selectedOptions[0].text : '';
    const hasFilters = !!(q || selected || page?.value);
    reset.textContent = 'Clear';
    const results = [];
    for (const {el, extra, title, visible, full} of records) {
      const matches = (!selected || el.dataset.kind === selected) &&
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
    // Offer a short, mixed sample before a search. Keep every hit one action away.
    const showAll = !page || url.searchParams.get('show') === 'all';
    if (!showAll && !hasFilters) results.sort((a, b) => Number(b.el.hasAttribute('data-sample')) - Number(a.el.hasAttribute('data-sample')));
    const limit = showAll ? total :
      hasFilters ? 10 : results.filter(({el}) => el.hasAttribute('data-sample')).length;
    results.forEach(({el}, i) => {
      el.hidden = i >= limit;
      list.append(el);
    });
    if (expand) {
      document.querySelector('#source-sample').hidden = hasFilters || showAll;
      expand.hidden = total <= limit;
      expand.textContent = `Show all ${total} sources`;
      expand.onclick = () => {
        url.searchParams.set('show', 'all');
        update();
        list.querySelector('li:not([hidden]) .ref').focus({preventScroll:true});
      };
    }
    if (lookup) {
      lookup.hidden = !q;
      lookup.href = 'sources.html?q=' + encodeURIComponent(q);
      lookup.textContent = `Find “${q}” in sources`;
    }
    status.textContent = !hasFilters && !page ? '' : total > limit ?
      `${hasFilters ? 'Showing' : 'Selection:'} ${limit} of ${total} sources` : total ?
      `${total} ${page ? 'source' : 'page'}${total === 1 ? '' : 's'} found` :
      'No matches. Try fewer words or clear the filters.';
    reset.hidden = !hasFilters && !(page && url.searchParams.has('show'));
    for (const [key, value] of Object.entries({q, category:selected, page:page?.value})) {
      if (value) url.searchParams.set(key, value);
      else url.searchParams.delete(key);
    }
    if (url.search !== location.search) history.replaceState(null, '', url.pathname + url.search + location.hash);
  }
  function filter() {
    if (page) url.searchParams.delete('show');
    update();
  }
  reset.onclick = () => {
    category.value = '';
    input.value = '';
    if (page) page.value = '';
    filter();
    input.focus();
  };
  category.onchange = filter;
  input.oninput = () => {
    if (input.form.parentElement.getBoundingClientRect().top < 0) window.scrollTo(0, 0);
    filter();
  };
  input.form.onsubmit = event => {
    event.preventDefault();
    update();
    (document.querySelector('#browse') || status).scrollIntoView();
  };
  if (page) page.onchange = filter;
  else fetch('search.json').then(r => r.json()).then(index => {
    for (const row of records) row.full = normalize(index[row.el.dataset.id]);
    update();
  }).catch(() => { input.placeholder = 'Search titles and summaries'; });
  update();
  if (location.hash === '#q') input.focus({preventScroll:true});
}
