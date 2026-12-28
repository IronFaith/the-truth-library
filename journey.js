// Keep a reader's reflections separate from the site's editorial conclusions.
const journey = (() => {
  const key = 'the-truth-library.journey.v1';
  const labels = {agree:'I agree', disagree:'I disagree', unsure:'Still unsure'};
  const slug = document.body.dataset.page;
  const journal = document.querySelector('#journey');
  const reflection = document.querySelector('.reflection');
  const resume = document.querySelector('#resume');
  const picker = document.querySelector('#my-church');
  let currentChurch;
  let saved, available = true;
  function load() {
    saved = {read:[], responses:{}, churches:[]};
    try {
      const data = JSON.parse(localStorage.getItem(key));
      if (Array.isArray(data?.read) && Array.isArray(data.churches) && data.responses) saved = data;
    } catch {
      available = false;
    }
  }
  function store() {
    try {
      localStorage.setItem(key, JSON.stringify(saved));
    } catch {
      available = false;
    }
    render();
  }
  function render() {
    if (resume) {
      resume.toggleAttribute('data-saved', !!saved.lesson);
      resume.hidden = !saved.lesson || !!location.hash || new URL(location).searchParams.has('lesson');
      if (saved.lesson) {
        resume.href = 'index.html?' + saved.lesson.query;
        resume.textContent = 'Resume ' + saved.lesson.label;
      }
    }
    if (currentChurch !== saved.church) {
      currentChurch = saved.church;
      document.dispatchEvent(new Event('churchchange'));
    }
    for (const button of document.querySelectorAll('[data-mine]')) {
      const mine = button.dataset.mine === saved.church;
      button.setAttribute('aria-pressed', mine);
      button.textContent = mine ? 'My church · Remove' : 'Set as my church';
      if (!available) button.textContent += ' (this page only)';
    }
    document.querySelectorAll('[data-save]').forEach(btn => {
      const selected = saved.churches.includes(btn.dataset.save);
      btn.setAttribute('aria-pressed', selected);
      if (!journal) btn.textContent = !available ? 'Saving unavailable' : selected ? 'Saved in My Journey' : 'Save for a visit';
    });
    if (reflection) {
      const answer = saved.responses[slug];
      reflection.querySelectorAll('button').forEach(btn => btn.setAttribute('aria-pressed', answer === btn.dataset.response));
      reflection.querySelector('small').textContent = !available ? 'Browser storage unavailable. Changes last only on this page.' :
        answer ? 'Saved in My Journey. Select again to undo.' : 'Optional. Your response stays in this browser.';
    }
    if (!journal) return;
    picker.value = saved.church || '';
    if (picker.selectedIndex < 0) picker.value = '';
    const profile = document.querySelector('#my-profile');
    profile.hidden = !picker.value;
    profile.href = picker.value === 'unsure' ? 'index.html?start=identify' : 'explore.html?church=' + picker.value;
    profile.textContent = picker.value === 'unsure' ? 'Identify my church by its services' :
      picker.value === 'independent' ? 'Check what my congregation teaches' : 'Explore this tradition';
    if (!available) document.querySelector('#storage-note').textContent = 'Storage is unavailable. Changes last only on this page.';
    const readings = document.querySelector('#readings');
    const items = [...readings.children];
    let first, unresolved;
    for (const item of items) item.hidden = true;
    for (const id of saved.read) {
      const item = items.find(li => li.dataset.reading === id);
      if (!item) continue;
      const response = saved.responses[id];
      item.hidden = false;
      readings.append(item);
      item.querySelector('span').textContent = labels[response] || 'Opened';
      if (!first) first = item;
      if (!unresolved && response === 'unsure') unresolved = item;
      const link = item.querySelector('a');
      link.hash = /^#read-[a-z-]+$/.test(saved.paths?.[id]) ? saved.paths[id] : '';
      item.querySelector('button').onclick = () => {
        saved.read = saved.read.filter(value => value !== id);
        delete saved.responses[id];
        if (saved.paths) delete saved.paths[id];
        if (saved.follow) delete saved.follow[id];
        store();
      };
    }
    document.querySelector('#empty').hidden = !!first;
    const plans = [...document.querySelectorAll('[data-plan]')];
    const chosen = plans.filter(el => saved.churches.includes(el.dataset.plan));
    const opened = items.filter(item => !item.hidden);
    const unsure = opened.filter(item => saved.responses[item.dataset.reading] === 'unsure');
    const toggle = journal.querySelector('#unsure-only');
    const stats = journal.querySelectorAll('.journey-stats a');
    function filter(only) {
      toggle.hidden = !unsure.length;
      toggle.setAttribute('aria-pressed', only);
      toggle.textContent = only ? 'Show all opened questions' : 'Show only “Still unsure”';
      opened.forEach(item => item.hidden = only && !unsure.includes(item));
    }
    filter(!!unsure.length && toggle.getAttribute('aria-pressed') === 'true');
    toggle.onclick = () => filter(toggle.getAttribute('aria-pressed') !== 'true');
    stats.forEach((link, i) => {
      link.querySelector('b').textContent = [opened, unsure, chosen][i].length;
      if (i < 2) link.onclick = () => filter(i === 1 && !!unsure.length);
    });
    const pair = document.querySelector('#compare-saved');
    pair.hidden = chosen.length < 2;
    pair.href = chosen.length === 2 ?
      `traditions.html?left=${chosen[0].dataset.plan}&right=${chosen[1].dataset.plan}` : 'traditions.html';
    pair.textContent = chosen.length === 2 ? 'Compare these two churches' : 'Compare all six churches';
    const match = saved.match;
    const plan = plans.find(el => el.dataset.plan === match?.id);
    for (const el of plans) el.hidden = el !== plan && !chosen.includes(el);
    const card = document.querySelector('#match');
    card.hidden = !plan;
    if (plan) {
      card.querySelector('p').textContent = `${plan.querySelector('h3').textContent} matches ${match.score} of ${match.total} answers. ${match.tied ? 'You selected it from equally close matches. ' : ''}This reflects your preferences, not a judgment about which teaching is true.`;
    }
    card.querySelector('ul').replaceChildren(...(match?.reasons || []).map(reason => {
      const li = document.createElement('li');
      li.textContent = reason;
      return li;
    }));
    const next = document.querySelector('#continue-link');
    const reading = (unresolved || first)?.querySelector('a');
    const follow = saved.follow?.[first?.dataset.reading];
    const suggestion = items.find(item => item.dataset.reading === follow?.id);
    if (unresolved || (reading && !plan && !chosen.length)) {
      next.href = reading.href;
      next.textContent = (unresolved ? 'Revisit: ' : 'Continue: ') + reading.textContent;
      if (!unresolved && suggestion && !opened.includes(suggestion) && saved.responses[first.dataset.reading]) {
        next.href = suggestion.querySelector('a').href;
        next.hash = /^#read-[a-z-]+$/.test(follow.hash) ? follow.hash : '';
        next.textContent = 'Read next: ' + suggestion.querySelector('a').textContent;
      }
    } else if (plan || chosen.length) {
      next.href = plan ? '#match' : '#plans';
      next.textContent = 'Prepare for a visit: ' + (plan || chosen[0]).querySelector('h3').textContent;
    } else if (saved.lesson) {
      next.href = 'index.html?' + saved.lesson.query;
      next.textContent = 'Resume ' + saved.lesson.label;
    } else {
      next.href = 'index.html';
      next.textContent = 'Read what churches believe';
    }
  }
  load();
  function chooseChurch(value) {
    if (value) saved.church = value;
    else delete saved.church;
    store();
  }
  if (picker) picker.onchange = () => chooseChurch(picker.value);
  if (reflection) {
    saved.read = [slug, ...saved.read.filter(id => id !== slug)];
    saved.paths ||= {};
    saved.paths[slug] = location.hash.startsWith('#read-') ? location.hash : '';
    const path = document.getElementById(location.hash.slice(1));
    const next = (path?.content || document.querySelector('#next')).querySelector('.next a');
    saved.follow ||= {};
    if (next) {
      const target = new URL(next.getAttribute('href'), location);
      saved.follow[slug] = {id:target.pathname.split('/').pop().split('.')[0], hash:target.hash};
    }
    store();
    reflection.onclick = event => {
      const value = event.target.dataset.response;
      if (!value) return;
      if (saved.responses[slug] === value) delete saved.responses[slug];
      else saved.responses[slug] = value;
      if (!saved.read.includes(slug)) saved.read.unshift(slug);
      store();
    };
  }
  document.addEventListener('click', event => {
    const mine = event.target.dataset.mine;
    if (mine) chooseChurch(saved.church === mine ? '' : mine);
    const id = event.target.dataset.save;
    if (!id) return;
    if (saved.churches.includes(id)) saved.churches = saved.churches.filter(k => k !== id);
    else saved.churches.push(id);
    store();
  });
  if (journal) document.querySelector('#forget').onclick = () => {
    try { localStorage.removeItem(key); } catch { available = false; }
    load();
    render();
    journal.querySelector('details').open = false;
    document.querySelector('#continue-link').focus();
  };
  window.addEventListener('storage', event => {
    if (event.key === key || event.key === null) { load(); render(); }
  });
  window.addEventListener('pageshow', event => {
    if (event.persisted) { load(); render(); }
  });
  render();
  return {
    get church() { return currentChurch; },
    lesson(query, label) {
      saved.lesson = {query, label};
      store();
    },
    match(value) {
      saved.match = value;
      store();
    }
  };
})();
