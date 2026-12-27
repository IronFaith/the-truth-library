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
      box.innerHTML = `<strong>Ask my congregation</strong> ${topics[id].ask}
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
      <span>${churches[k]}</span><b>${readings[k]}</b></button>`).join('');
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
    const heading = story.querySelector('h1');
    const startTitle = heading.textContent;
    const previous = story.querySelector('.previous');
    const onward = story.querySelector('.onward');
    const check = story.querySelector('.story-check');
    const sources = story.querySelector('.story-sources');
    const params = new URL(location).searchParams;
    const local = params.get('view') === 'local';
    const independent = params.get('view') === 'independent' && keys.includes(params.get('with'));
    const requested = local || independent ? params.get('with') : params.get('left');
    // Old shared links with view=local alone refer to the Catholic / Grace example.
    const left = keys.includes(requested) ? requested : local ? 'roman-catholic' : '';
    const right = params.get('right');
    const paired = independent || local || (keys.includes(left) && keys.includes(right) && left !== right);
    const order = [...sample.options].map(o => o.value).filter(s => !local || Object.hasOwn(example, s));
    for (const opt of [...sample.options]) if (!order.includes(opt.value)) opt.remove();
    const chart = independent ? 'explore.html?church=independent#worksheet' :
      local ? `explore.html?church=independent&with=${left}` :
      paired ? `traditions.html?left=${left}&right=${right}` : 'traditions.html';
    const entry = story.querySelector('.entry-links');
    const choose = entry.querySelector('.choose-pair');
    if (paired) {
      choose.textContent = 'Change churches';
      if (!independent) entry.insertAdjacentHTML('afterbegin', `<a class="pair-chart" href="${chart}">See this pair as a table</a>`);
    }
    const finish = independent ? 'Check my congregation’s answers' : paired ? 'Review both churches' : 'Choose two churches to compare';
    let index;

    function showLesson(id, move = false) {
      if (!order.includes(id)) id = order[0];
      index = order.indexOf(id);
      const t = topics[id];
      const last = index + 1 === order.length;
      choose.hidden = !paired && last;
      choose.href = `traditions.html?pair=1&topic=${id}`;
      if (paired && !independent) entry.querySelector('.pair-chart').hidden = last;
      sample.value = id;
      story.style.setProperty('--step', `${(index + 1) / order.length * 100}%`);
      story.querySelector('.tag').textContent = `${paired ? 'Compare' : 'Church beliefs'} · ${index + 1} of ${order.length}`;
      const opening = !paired && index === 0;
      heading.textContent = opening ? startTitle : t.title;
      story.querySelector('.mast img').hidden = !opening;
      const intro = story.querySelector('.story-intro');
      intro.hidden = paired && !((independent || local) && index === 0);
      intro.textContent = independent ? 'Non-denominational churches have no single statement of faith. Look for the answer on your church’s “What we believe” page or ask a leader.' :
        local ? 'Grace Community Church in California is one example. Other non-denominational churches may answer differently.' : t.intro;
      story.querySelector('.story-verse').innerHTML = t.observation;
      const display = story.querySelector('.sample-answers');
      const side = (name, text) => `<div><strong>${name}</strong><p>${text}</p></div>`;
      display.classList.toggle('paired', paired);
      display.innerHTML = paired ? side(churches[left], t.positions[left]) : '';
      if (independent) {
        display.insertAdjacentHTML('beforeend', side('Ask your non-denominational church', t.ask));
        if (example[id]) display.lastElementChild.insertAdjacentHTML('beforeend',
          `<details><summary>One example: Grace Community, California</summary><p>${example[id].position}</p>
            <a class="case-link" href="index.html?lesson=${id}&view=local&with=${left}">Compare ${churches[left]} and Grace Community</a></details>`);
      } else if (paired) {
        display.insertAdjacentHTML('beforeend', local ? side('Grace Community · One congregation', example[id].position) : side(churches[right], t.positions[right]));
      }
      const ask = story.querySelector('.ask-both');
      ask.hidden = !paired;
      if (paired) ask.innerHTML = `<strong>Ask both churches:</strong> ${independent ? 'How does Scripture support your answer?' : t.ask}`;
      story.querySelector('.open-map').href = `timeline.html#map-${id}`;
      story.querySelector('.related-case').innerHTML = t.related;
      story.querySelector('[data-perspective]').dataset.perspective = paired ? '' : id;
      sources.open = false;
      sources.querySelector('summary').textContent = paired ? 'More Bible passages and history' : 'What each church teaches and why';
      const evidence = story.querySelector('.story-evidence');
      evidence.innerHTML = (paired ? '' : keys.map(k => side(churches[k], t.positions[k])).join('')) +
        `<section class="weigh">${t.passages}</section>` + t.history;
      highlightChurch();
      const challenges = document.createElement('div');
      challenges.innerHTML = t.challenges;
      check.open = false;
      check.querySelector('div').innerHTML = `${t.scripture}
        <p><strong>Strongest objection:</strong> ${challenges.querySelector('p').innerHTML}</p>
        <p><strong>What could change our reading?</strong> ${challenges.querySelector('details:last-child p').innerHTML}</p>
        <a href="${id}.html#argument">Read the full argument</a>
        ${(independent || local) && left === 'roman-catholic' ? ' · <a href="conclusions.html#local-choice">Our assessment of these options</a>' : ''}`;
      previous.hidden = index === 0;
      onward.hidden = false;
      onward.textContent = last ? finish : 'Next: ' + topics[order[index + 1]].title;
      if (move) {
        const link = new URL(location);
        link.searchParams.set('lesson', id);
        history.pushState({guided:true, fromLesson:sample.dataset.current}, '', link);
        heading.focus({preventScroll:true});
        window.scrollTo(0, 0);
      }
      sample.dataset.current = id;
      if (!story.closest('[hidden]')) {
        document.title = heading.textContent + ' · The Truth';
        const started = paired || new URL(location).searchParams.has('lesson');
        navigation(!started);
        if (paired) markArea('traditions');
        if (started) {
          const route = new URLSearchParams({lesson:id});
          if (independent || local) {
            route.set('view', independent ? 'independent' : 'local');
            route.set('with', left);
          } else if (paired) {
            route.set('left', left);
            route.set('right', right);
          }
          journey.lesson(route.toString(), `${index + 1} of ${order.length} · ${t.title}`);
        }
        story.querySelector('#resume').hidden = started || !journey.hasLesson;
      }
    }
    function restoreLesson() {
      showLesson(new URL(location).searchParams.get('lesson'));
    }
    previous.onclick = () => {
      if (history.state?.fromLesson === order[index - 1]) history.back();
      else showLesson(order[index - 1], true);
    };
    onward.onclick = () => {
      if (index + 1 < order.length) showLesson(order[index + 1], true);
      else location.href = paired ? chart : 'traditions.html?pair=1';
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
      const key = keys.includes(requested) ? requested : '';
      against.value = key;
      independent.querySelector('#example').open = !!key || location.hash === '#example';
      independent.querySelector('.local-pair').hidden = !key;
      const guide = independent.querySelector('#local-guide');
      guide.hidden = !key;
      guide.href = `index.html?lesson=trinity&view=local&with=${key}`;
      independent.querySelector('#local-verdict').hidden = key !== 'roman-catholic';
      independent.querySelector('h2').textContent = key ? churches[key] + ' and Grace Community' : 'Non-denominational churches';
      if (!key) return;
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
      markArea(profile === independent && new URL(location).searchParams.has('with') ? 'traditions' : 'explore');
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
      history.pushState({guided:true}, '', 'explore.html?church=independent' + (against.value ? '&with=' + against.value : '#example'));
      showProfile(false);
    };
    window.addEventListener('popstate', () => showProfile(false));
    showProfile(false);
    if (!independent.hidden && ['#worksheet', '#example', '#affiliation'].includes(location.hash)) document.querySelector(location.hash).scrollIntoView();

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
