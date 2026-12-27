(() => {
  const {churches, topics, example} = trailData;
  const keys = Object.keys(churches);
  const binary = Object.entries(topics).filter(([, t]) => t.binary);
  const dialog = document.querySelector('#trace');
  const view = dialog.querySelector('#trace-view');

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
    for (const el of document.querySelectorAll('.matrix [data-col],.positions [data-church],.fork button')) {
      el.classList.toggle('mine', (el.dataset.col || el.dataset.church || el.dataset.focus) === key);
    }
    for (const box of document.querySelectorAll('[data-perspective]')) perspective(box);
  }
  document.addEventListener('churchchange', highlightChurch);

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

  const side = (name, text) => `<div><strong>${name}</strong><p>${text}</p></div>`;

  document.addEventListener('click', event => {
    const trigger = event.target.closest('[data-trace]');
    if (!trigger) return;
    const topic = trigger.dataset.trace;
    const church = trigger.dataset.focus || journey.church;
    const t = topics[topic];
    dialog.querySelector('h2').textContent = t.title;
    const claims = keys.map(k => side(churches[k], t.positions[k]));
    const focus = keys.includes(church) ? claims.splice(keys.indexOf(church), 1).join('') : '';
    const opinion = `<div class="weigh">${t.scripture}${t.challenges}</div>`;
    const reading = trigger.dataset.stage === '3';
    view.innerHTML = `${reading ? opinion : ''}
      <div class="story-evidence">${focus}</div>${t.history}
      <div class="story-evidence">${claims.join('')}</div>
      <div class="weigh">${t.passages}</div>
      ${reading ? '' : opinion}
      <div class="checks"><a href="${topic}.html">Full question</a>
      <a href="timeline.html#map-${topic}">Teaching map</a>${t.related}
      <a href="sources.html?page=topic-${topic}">All sources</a></div>`;
    view.append(exercise(t.exercise));
    dialog.showModal();
    view.scrollTop = 0;
  });
  dialog.querySelector('.dismiss').onclick = () => dialog.close();
  dialog.onclick = e => {
    if (e.target !== dialog) return;
    const r = dialog.getBoundingClientRect();
    if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) dialog.close();
  };

  highlightChurch();
  const sample = document.querySelector('#sample');
  if (sample && !document.querySelector('#welcome').hidden) {
    const story = sample.closest('.sampler');
    const params = new URL(location).searchParams;
    const local = params.get('view') === 'local';
    const independent = params.get('view') === 'independent' && keys.includes(params.get('with'));
    const requested = local || independent ? params.get('with') : params.get('left');
    // Old shared links with view=local alone refer to the Catholic / Grace example.
    const left = keys.includes(requested) ? requested : local ? 'roman-catholic' : '';
    const right = params.get('right');
    const paired = independent || local || (keys.includes(left) && keys.includes(right) && left !== right);
    const sections = [...story.querySelectorAll('[data-lesson]')];
    const title = story.querySelector('h1');
    const route = new URLSearchParams();
    if (paired) {
      if (independent || local) {
        route.set('view', independent ? 'independent' : 'local');
        route.set('with', left);
      } else {
        route.set('left', left);
        route.set('right', right);
      }
      title.textContent = `${churches[left]} and ${independent ? 'non-denominational churches' : local ? 'Grace Community' : churches[right]}`;
      document.title = title.textContent + ' · The Truth';
      story.querySelector('.mast img').hidden = true;
      story.querySelector('.mast p').textContent = independent ? 'Non-denominational churches have no single statement of faith. Check each question with your congregation.' :
        local ? 'Grace Community Church in California is one non-denominational example. Other churches may answer differently.' :
        'Both churches affirm Jesus is God. Compare their own documents alongside the Bible passages.';
      story.querySelector('.choose-pair').textContent = 'Change churches';
      story.querySelector('#resume').hidden = true;
      const finish = story.querySelector('.finish');
      finish.textContent = independent ? 'Check my own church' : 'See the comparison table';
      finish.href = independent ? 'explore.html?church=independent#worksheet' : local ?
        `explore.html?church=independent&with=${left}` : `traditions.html?left=${left}&right=${right}`;
      if ((local || independent) && left === 'roman-catholic') finish.insertAdjacentHTML('afterend',
        ' <a class="case-link" href="conclusions.html#local-choice">Our assessment of these options</a>');
      for (const section of sections) {
        const id = section.dataset.lesson;
        if (local && !example[id]) {
          section.remove();
          sample.querySelector(`[value="${id}"]`).remove();
          story.querySelector(`aside a[href="#${section.id}"]`).remove();
          continue;
        }
        const t = topics[id];
        section.querySelector('h2').textContent = t.title;
        section.querySelector('[data-perspective]').remove();
        const display = section.querySelector('.lesson-answer');
        display.classList.add('paired');
        display.innerHTML = side(churches[left], t.positions[left]) +
          (independent ? side('Ask your congregation', t.ask) :
            local ? side('Grace Community', example[id].position) : side(churches[right], t.positions[right]));
        if (independent && example[id]) display.lastElementChild.insertAdjacentHTML('beforeend',
          `<a href="index.html?lesson=${id}&view=local&with=${left}">One example: Grace Community</a>`);
        if (!independent) display.insertAdjacentHTML('afterend', `<p class="ask-both"><strong>Ask both:</strong> ${t.ask}</p>`);
      }
    }
    navigation(!paired && !params.has('lesson'));
    sample.onchange = () => {
      location.hash = sample.value ? 'belief-' + sample.value : 'top';
      sample.selectedIndex = 0;
    };
    function remember(section) {
      const id = section.dataset.lesson;
      if (route.get('lesson') === id) return;
      route.set('lesson', id);
      journey.lesson(route.toString(), topics[id].title);
    }
    const target = document.getElementById('belief-' + params.get('lesson'));
    if (target && !location.hash) {
      if (target !== sections[0]) target.scrollIntoView();
      remember(target);
    }
    function rememberAnchor() {
      const section = document.getElementById(location.hash.slice(1));
      if (section?.dataset.lesson) remember(section);
      if (paired) markArea('traditions');
    }
    rememberAnchor();
    window.addEventListener('hashchange', rememberAnchor);
    // Keep the resume link useful even when reading straight down the guide.
    document.addEventListener('scrollend', () => {
      if (scrollY < 100 || story.closest('[hidden]')) return;
      const line = document.querySelector('header').offsetHeight + 80;
      const section = sections.find(el => el.getBoundingClientRect().bottom > line);
      if (section && section.getBoundingClientRect().top <= line) remember(section);
    });
  }

  for (const picker of document.querySelectorAll('.chapter-picker select')) {
    picker.onchange = () => {
      if (picker.value) location.hash = picker.value;
      picker.selectedIndex = 0;
    };
  }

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
    check.innerHTML = binary.map(([s, t]) => `<div><button id="claim-${s}" data-trace="${s}">${t.label}</button>
      <div role="group" aria-labelledby="claim-${s}" data-claim="${s}">
      <button aria-pressed="false">Yes</button><button aria-pressed="false">No</button></div></div>`).join('');
    const inputs = [...check.querySelectorAll('[data-claim] button')];
    function compareLocal() {
      const chosen = inputs.filter(input => input.getAttribute('aria-pressed') === 'true');
      const total = chosen.length;
      jump.hidden = !total;
      jump.textContent = `See how your ${total === 1 ? 'answer compares' : total + ' answers compare'}`;
      if (!total) {
        overlap.textContent = 'Choose a documented answer to see which traditions share it. Tap a teaching to explore why.';
        return;
      }
      overlap.innerHTML = `<strong>${total} of ${binary.length} checked</strong> · Similarity on these statements does not establish ancestry.
        <div class="scores">${keys.map(k => {
          const score = chosen.filter(input => topics[input.parentElement.dataset.claim].readings[k] === input.textContent).length;
          return `<a href="explore.html?church=${k}">${churches[k]} <meter value="${score}" max="${total}"></meter>${score}/${total}</a>`;
        }).join('')}</div>`;
    }
    for (const input of inputs) input.onclick = () => {
      const clear = input.getAttribute('aria-pressed') === 'true';
      for (const button of input.parentElement.children) button.setAttribute('aria-pressed', !clear && button === input);
      compareLocal();
    };
    atlas.querySelector('#clear-check').onclick = () => {
      inputs.forEach(input => input.setAttribute('aria-pressed', 'false'));
      compareLocal();
      inputs[0].focus();
    };
    compareLocal();
  }

})();
