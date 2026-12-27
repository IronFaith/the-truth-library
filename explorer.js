(() => {
  const {churches, topics} = trailData;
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

  function answers(id, selected = '') {
    const {readings, label} = topics[id];
    return keys.map(k => `<button data-trace="${id}" data-focus="${k}"
      aria-label="${churches[k]}: ${label} — ${readings[k]}" ${selected ? `aria-pressed="${k === selected}"` : ''}>
      <span>${churches[k]}</span><b class="${readings[k] === 'Yes' ? 'positive' : ''}">${readings[k]}</b></button>`).join('');
  }

  function summary(t) {
    if (!t.binary) return 'Select a church to see its position and source.';
    const yes = keys.filter(k => t.readings[k] === 'Yes');
    const names = yes.length === keys.length ? 'All six' : yes.map(k => churches[k]).join(', ');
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
        ${topic === 'canon' ? '<a href="history.html">Look inside three ancient Bibles</a>' : ''}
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
    church = trigger.dataset.focus || '';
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
    const update = () => {
      const t = topics[sample.value];
      document.querySelector('.sample-picker span').textContent = t.label;
      document.querySelector('.sampler output').textContent = summary(t);
      document.querySelector('.sampler .sample-answers').innerHTML = answers(sample.value);
    };
    sample.onchange = () => {
      history.replaceState({...history.state, sample:sample.value}, '');
      update();
    };
    if (history.state?.sample) sample.value = history.state.sample;
    update();
  }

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
