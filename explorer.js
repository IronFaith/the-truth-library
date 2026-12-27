(() => {
  const {churches, topics, example} = trailData;
  const keys = Object.keys(churches);
  const binary = Object.entries(topics).filter(([, t]) => t.binary);
  const dialog = document.querySelector('#trace');
  const steps = [...dialog.querySelectorAll('.trail button')];
  const view = dialog.querySelector('#trace-view');
  const advance = dialog.querySelector('.trace-end button');
  let topic, church, step;

  function select(buttons, index) {
    buttons.forEach((b, i) => b.setAttribute('aria-pressed', i === index));
  }

  function perspective(box) {
    const id = box.dataset.perspective;
    const key = journey.church;
    box.hidden = !id || !key;
    box.replaceChildren();
    if (box.hidden) return;
    if (keys.includes(key)) {
      box.innerHTML = `<strong>My church · ${churches[key]}</strong> ${topics[id].positions[key]}`;
    } else if (key === 'independent') {
      const ask = example[id]?.ask || topics[id].title;
      box.innerHTML = `<strong>Ask my congregation</strong> ${ask}
        <a href="explore.html?church=independent#worksheet">Check local beliefs</a>`;
    } else if (key === 'unsure') {
      box.innerHTML = '<a href="index.html?start=identify">Use clues from a service to identify my church</a>';
    } else box.hidden = true;
  }

  function highlightChurch() {
    const key = journey.church;
    for (const el of document.querySelectorAll('.matrix [data-col],.positions [data-church],.fork button,.sampler [data-focus]')) {
      el.classList.toggle('mine', (el.dataset.col || el.dataset.church || el.dataset.focus) === key);
    }
    for (const box of document.querySelectorAll('[data-perspective]')) {
      if (!box.closest('#chronicle section[hidden]')) perspective(box);
    }
    const link = document.querySelector('.map-links > a:last-child');
    if (link) link.textContent = key ? 'Change my church' : 'Set my church';
  }
  document.addEventListener('churchchange', highlightChurch);

  function answers(id, selected = '') {
    const {readings, label} = topics[id];
    return keys.map(k => `<button data-trace="${id}" data-focus="${k}"
      aria-label="${churches[k]}: ${label} — ${readings[k]}" ${selected ? `aria-pressed="${k === selected}"` : ''}>
      <span>${churches[k]}</span><b class="${readings[k] === 'Yes' ? 'positive' : ''}">${readings[k]}</b></button>`).join('');
  }

  function summary(t) {
    if (!t.binary) return 'Select a church to see its position and source.';
    const yes = keys.filter(k => t.readings[k] === 'Yes');
    if (yes.length === keys.length) return '6 of 6 say yes';
    const names = yes.map(k => churches[k]).join(', ');
    return `${yes.length} of ${keys.length} say yes · ${names}`;
  }

  function exercise({ref, url, direct, inference, note}) {
    const box = document.createElement('section');
    box.className = 'exercise';
    box.innerHTML = `<a href="${url}" target="_blank" rel="noopener">${ref} · Read in a new tab</a>
      <h3>Which claim is in the passage itself?</h3><div></div><p role="status" hidden></p>`;
    const options = [direct, inference];
    if (Math.random() < .5) options.reverse();
    for (const answer of options) {
      const option = document.createElement('button');
      option.textContent = answer;
      option.onclick = () => {
        const buttons = [...box.querySelectorAll('button')];
        select(buttons, buttons.indexOf(option));
        const feedback = box.querySelector('p');
        feedback.textContent = (answer === direct ? 'Yes. ' : 'That takes another step. ') + note;
        feedback.hidden = false;
      };
      box.querySelector('div').append(option);
    }
    return box;
  }

  function showStep(index, focus = true) {
    step = index;
    const t = topics[topic];
    select(steps, step);
    dialog.style.setProperty('--progress', `${step * 100 / (steps.length - 1)}%`);
    advance.textContent = steps[step + 1] ? 'Next: ' + steps[step + 1].textContent : 'Done';
    if (step === 0) {
      view.innerHTML = `<p class="trace-count">${summary(t)}</p>
        <div class="sample-answers">${answers(topic, church)}</div>
        <div class="source-case" aria-live="polite"></div>
        <details class="roots"><summary>Compare two ways to read the evidence</summary>
        <div class="short-answer">${t.sides}</div></details>`;
      showChurch(church);
    } else if (step === 1) {
      view.innerHTML = `<div class="weigh">${t.passages}</div>`;
      view.prepend(exercise(t.exercise));
    } else if (step === 2) {
      view.innerHTML = `${t.history}${t.timeline}
        ${document.querySelector('#chronicle') ? '' : `<a class="open-map" href="timeline.html#map-${topic}">View teaching map</a>`}
        ${topic === 'canon' ? '<a href="history.html">Look inside three ancient Bibles</a>' : ''} ${t.related}
        <div class="history-point">A witness tells us when a belief was recorded. It may be older.</div>`;
      const timeline = view.querySelector('details');
      if (timeline) timeline.open = true;
    } else {
      view.innerHTML = `<div class="weigh">${t.scripture}${t.challenges}</div>
        <a href="sources.html?page=topic-${topic}">Check the church documents</a>`;
    }
    view.scrollTop = 0;
    if (focus) view.focus({preventScroll:true});
  }

  function showChurch(key) {
    church = key;
    select([...view.querySelectorAll('[data-focus]')], keys.indexOf(key));
    const box = view.querySelector('.source-case');
    box.innerHTML = key ? `<strong>${churches[key]}</strong><p>${topics[topic].positions[key]}</p>
      <a href="explore.html?church=${key}">Explore this tradition</a>` :
      'Choose any church above for its explanation and source.';
  }

  document.addEventListener('click', event => {
    const trigger = event.target.closest('[data-trace]');
    if (!trigger) return;
    if (dialog.open) {
      showChurch(trigger.dataset.focus);
      return;
    }
    topic = trigger.dataset.trace;
    church = trigger.dataset.focus || (keys.includes(journey.church) ? journey.church : '');
    const t = topics[topic];
    dialog.querySelector('h2').textContent = t.binary ? t.label : t.title;
    dialog.querySelector('.trace-end a').href = topic + '.html';
    showStep(Number(trigger.dataset.stage || 0), false);
    dialog.showModal();
  });
  dialog.querySelector('.dismiss').onclick = () => dialog.close();
  dialog.onclick = e => {
    if (e.target !== dialog) return;
    const r = dialog.getBoundingClientRect();
    if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) dialog.close();
  };
  steps.forEach((b, i) => b.onclick = () => showStep(i, false));
  advance.onclick = () => step === steps.length - 1 ? dialog.close() : showStep(step + 1);

  const sample = document.querySelector('#sample');
  if (sample) {
    const story = sample.closest('.sampler');
    const modes = [...story.querySelectorAll('.story-tools button')];
    const heading = story.querySelector('h2');
    const previous = story.querySelector('.previous');
    const onward = story.querySelector('.onward');
    const check = story.querySelector('.story-check');
    const captions = new Map([...sample.options].map(o => [o.value, o.text]));
    let local, order, index;

    function showLesson(id, move = false) {
      order = [...captions.keys()].filter(s => !local || Object.hasOwn(example, s));
      if (!order.includes(id)) id = order[0];
      index = order.indexOf(id);
      const t = topics[id];
      select(modes, local ? 1 : 0);
      for (const opt of sample.options) opt.hidden = opt.disabled = !order.includes(opt.value);
      sample.value = id;
      story.style.setProperty('--step', `${(index + 1) / order.length * 100}%`);
      story.querySelector('.story-title span').textContent = `${index + 1} of ${order.length}`;
      heading.textContent = local || !t.binary ? t.title : captions.get(id);
      const summaryLine = story.querySelector('output');
      const display = story.querySelector('.sample-answers');
      display.classList.toggle('paired', local);
      if (local) {
        summaryLine.innerHTML = '<a href="explore.html?church=independent">Grace Community is one example</a>';
        display.innerHTML = `<div><strong>Catholic</strong><p>${t.positions['roman-catholic']}</p></div>
          <div><strong>Grace Community</strong><p>${example[id].position}</p></div>`;
      } else {
        summaryLine.textContent = t.binary ? summary(t) : 'Choose a church for its source';
        display.innerHTML = answers(id);
      }
      story.querySelector('.open-map').href = `timeline.html#map-${id}`;
      story.querySelector('.related-case').innerHTML = t.related;
      story.querySelector('[data-perspective]').dataset.perspective = local ? '' : id;
      highlightChurch();
      const evidence = story.querySelector('.story-evidence');
      evidence.innerHTML = `<div>${t.scripture}</div><div>${t.history}</div>`;
      // Keep source links alongside the findings, even in the short view.
      evidence.firstElementChild.querySelector('strong').textContent = 'Scripture · Our reading';
      evidence.lastElementChild.querySelector('strong').textContent = 'History';
      const challenges = document.createElement('div');
      challenges.innerHTML = t.challenges;
      check.open = false;
      check.querySelector('div').innerHTML = `${challenges.querySelector('p').outerHTML}
        <p><strong>What could change our reading?</strong> ${challenges.querySelector('details:last-child p').innerHTML}</p>
        <a href="${id}.html#evidence">Read the passages in context</a>`;
      previous.hidden = index === 0;
      onward.textContent = index + 1 === order.length ? 'Compare all answers' : 'Next: ' + captions.get(order[index + 1]);
      if (move) {
        const link = new URL(location);
        link.searchParams.set('lesson', id);
        if (local) link.searchParams.set('view', 'local');
        else link.searchParams.delete('view');
        history.replaceState(history.state, '', link);
        if (story.getBoundingClientRect().top < document.querySelector('header').offsetHeight ||
            onward.getBoundingClientRect().bottom > innerHeight) story.scrollIntoView();
      }
    }
    function restoreLesson() {
      const params = new URL(location).searchParams;
      local = params.get('view') === 'local';
      showLesson(params.get('lesson'));
    }
    modes.forEach((button, n) => button.onclick = () => {
      local = n === 1;
      showLesson(sample.value, true);
    });
    previous.onclick = () => {
      showLesson(order[index - 1], true);
      if (previous.hidden) heading.focus({preventScroll:true});
    };
    onward.onclick = () => {
      if (index + 1 < order.length) showLesson(order[index + 1], true);
      else location.href = local ? 'explore.html?church=independent' : 'traditions.html';
    };
    sample.onchange = () => showLesson(sample.value, true);
    window.addEventListener('popstate', restoreLesson);
    restoreLesson();
  }

  const chronicle = document.querySelector('#chronicle');
  if (chronicle) {
    const scenes = [...chronicle.querySelectorAll('#scenes > section')];
    const maps = [...chronicle.querySelectorAll('#maps > section')];
    const panels = [...scenes, ...maps];
    const switches = chronicle.querySelector('.switches');
    const picker = chronicle.querySelector('.chapter-picker');
    const rail = chronicle.querySelector('#epochs');
    const plates = chronicle.querySelector('.plates');
    let lastScene;
    switches.hidden = picker.hidden = plates.hidden = false;
    for (const control of picker.querySelectorAll('select')) control.onchange = () => location.hash = control.value;

    function showPanel(move) {
      const panel = panels.find(el => '#' + el.id === location.hash) || scenes[0];
      const mapping = maps.includes(panel);
      const topic = panel.dataset.subject;
      const era = Number(panel.dataset.era);
      if (!mapping) lastScene = panel;
      const related = scenes.find(s => s.dataset.subject === topic);
      for (const el of panels) el.hidden = panel !== el;
      chronicle.querySelector('.folio').hidden = rail.hidden = mapping;
      chronicle.querySelector('#maps').hidden = !mapping;
      switches.children[0].href = '#' + (lastScene || related).id;
      switches.children[1].href = '#map-' + topic;
      for (const [i, link] of [...switches.children].entries()) {
        link.setAttribute('aria-current', String(i === Number(mapping)));
        picker.children[i].hidden = i !== Number(mapping);
      }
      picker.children[Number(mapping)].querySelector('select').value = panel.id;
      for (const [i, link] of [...rail.children].entries()) {
        link.setAttribute('aria-current', i === era ? 'step' : 'false');
        plates.children[i].hidden = i !== era;
      }
      const heading = panel.querySelector('h2');
      document.title = heading.textContent + (mapping ? ' · Teaching map' : ' · Church history') + ' · The Truth';
      perspective(panel.querySelector('[data-perspective]'));
      if (move) heading.focus({preventScroll:true});
      window.scrollTo(0, 0);
    }
    window.addEventListener('hashchange', () => {
      if (!['#top', '#main'].includes(location.hash)) showPanel(true);
    });
    showPanel(false);
  }
  if (!sample) highlightChurch();

  const atlas = document.querySelector('#atlas');
  if (atlas) {
    const chooser = atlas.querySelector('select');
    const profiles = [...atlas.querySelectorAll('[data-profile]')];
    const against = atlas.querySelector('#against');
    const independent = against.closest('[data-profile]');
    function showExample() {
      const requested = new URL(location).searchParams.get('with');
      const key = keys.includes(requested) ? requested : 'roman-catholic';
      against.value = key;
      independent.querySelector('#catholic-note').hidden = key !== 'roman-catholic';
      independent.querySelector('#local-verdict').hidden = key !== 'roman-catholic';
      independent.querySelector('h2').textContent = churches[key] + ' vs. non-denominational';
      independent.querySelector('.column-names strong').textContent = churches[key];
      for (const row of independent.querySelectorAll('[data-example]')) {
        const t = topics[row.dataset.example];
        row.querySelector('summary b').textContent = t.readings[key];
        row.querySelector('.sources-pair p').innerHTML = t.positions[key];
        row.querySelector('[data-trace]').dataset.focus = key;
      }
    }
    function showProfile(focus) {
      const key = new URL(location).searchParams.get('church');
      const profile = profiles.find(el => el.dataset.profile === key);
      atlas.querySelector('#branches').hidden = !!profile;
      atlas.querySelector('#profiles-map').hidden = !profile;
      for (const el of profiles) el.hidden = profile !== el;
      chooser.value = key || '';
      chooser.hidden = profile === independent;
      markArea(profile === independent ? 'traditions' : 'explore');
      if (profile === independent) showExample();
      const heading = profile?.querySelector('h2') || atlas.querySelector('h1');
      document.title = heading.textContent + ' · The Truth';
      if (focus) {
        window.scrollTo(0, 0);
        heading.tabIndex = -1;
        heading.focus({preventScroll:true});
      }
    }
    function navigate(href) {
      history.pushState({guided:true}, '', href);
      showProfile(true);
    }
    atlas.addEventListener('click', e => {
      const a = e.target.closest('a[href^="explore.html"]');
      if (!a || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      navigate(a.href);
    });
    chooser.onchange = () => navigate('explore.html?church=' + chooser.value);
    against.onchange = () => {
      history.pushState({guided:true}, '', 'explore.html?church=independent&with=' + against.value);
      showProfile(false);
    };
    window.addEventListener('popstate', () => showProfile(false));
    showProfile(false);
    if (!independent.hidden && location.hash === '#worksheet') atlas.querySelector('#worksheet').scrollIntoView();

    // These are observations of a congregation, not the visitor's preferences.
    const check = atlas.querySelector('#local-check');
    const overlap = atlas.querySelector('#overlap');
    const jump = atlas.querySelector('#see-overlap');
    check.innerHTML = binary.map(([s, t]) => `<div><button data-trace="${s}">${t.label}</button>
      <select aria-label="${t.label}" data-claim="${s}"><option value="">Unknown</option><option>Yes</option><option>No</option></select></div>`).join('');
    const inputs = [...check.querySelectorAll('select')];
    function compareLocal() {
      const chosen = inputs.filter(input => input.value);
      const total = chosen.length;
      jump.hidden = !total;
      jump.textContent = `See how your ${total === 1 ? 'answer compares' : total + ' answers compare'}`;
      if (!total) {
        overlap.textContent = 'Choose a documented answer to see which traditions share it. Tap a teaching to explore why.';
        return;
      }
      overlap.innerHTML = `<strong>${total} of ${inputs.length} checked</strong> · Similarity on these statements does not establish ancestry.
        <div class="scores">${keys.map(k => {
          const score = chosen.filter(input => topics[input.dataset.claim].readings[k] === input.value).length;
          return `<a href="explore.html?church=${k}">${churches[k]} <meter value="${score}" max="${total}"></meter>${score}/${total}</a>`;
        }).join('')}</div>`;
    }
    check.onchange = compareLocal;
    atlas.querySelector('#clear-check').onclick = () => {
      inputs.forEach(input => input.value = '');
      compareLocal();
      inputs[0].focus();
    };
    compareLocal();
  }

  const lab = document.querySelector('#history-lab');
  if (lab) {
    const buttons = [...lab.querySelectorAll('.witnesses button')];
    const panels = lab.querySelectorAll('.witness-view section');
    buttons.forEach((button, i) => button.onclick = () => {
      select(buttons, i);
      panels.forEach((panel, n) => panel.hidden = n !== i);
    });
    buttons[0].click();
    const choices = [...lab.querySelectorAll('.challenge button')];
    choices.forEach((button, i) => button.onclick = () => {
      select(choices, i);
      const response = lab.querySelector('.challenge p');
      response.hidden = false;
      response.textContent = ['It shows copying, but consider this:', 'Exactly. Here’s a useful test:', 'Try this example:'][i] +
        ' Alexandrinus also contains writings attributed to Clement. Binding texts together doesn’t give them equal authority. Compare explicit lists and how churches used each book.';
    });
  }
})();
