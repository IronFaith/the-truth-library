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
    const selected = keys.includes(church);
    const focus = selected ? side(churches[church], t.positions[church]) : '';
    const claims = keys.filter(k => k !== church).map(k => side(churches[k], t.positions[k]));
    const opinion = `<div class="weigh">${t.assessment}${t.challenges}</div>`;
    const reading = trigger.dataset.stage === '3';
    view.innerHTML = `<div class="story-evidence">${focus}</div>
      ${t.observation}${reading ? opinion : ''}
      ${t.history}
      <div class="story-evidence">${claims.join('')}</div>
      ${reading ? '' : opinion}
      <details class="argument"><summary>More passages and context</summary><div class="weigh">${t.scripture}${t.passages}</div></details>
      <a class="case-link" href="method.html#grade-the-inference">How we judge each claim</a>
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
    const directory = story.querySelector('.directory');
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
          story.querySelector(`aside a[href="#${section.id}"]`).remove();
          continue;
        }
        const t = topics[id];
        section.querySelector('h2 span').textContent = t.title;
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
      if (!local && !independent) {
        const list = sample.querySelector('.subject-links');
        sample.querySelector('.tag').remove();
        const groups = pairGroups(left, right, (id, key) => topics[id].readings[key]);
        for (const [mode, ids] of Object.entries(groups)) {
          if (!ids.length) continue;
          const label = document.createElement('strong');
          label.textContent = pairLabels[mode];
          list.append(label);
          for (const id of ids) list.append(list.querySelector(`[href="#belief-${id}"]`));
        }
        list.append(list.querySelector('#all-beliefs'));
        const order = Object.values(groups).flat();
        sections.sort((a,b) => order.indexOf(a.dataset.lesson) - order.indexOf(b.dataset.lesson));
        story.querySelector('.lesson-list').prepend(...sections);
      }
    }
    navigation(!paired && !params.has('lesson'));
    function remember(section) {
      const id = section.dataset.lesson;
      if (route.get('lesson') === id) return;
      route.set('lesson', id);
      journey.lesson(route.toString(), topics[id].title);
    }
    const contents = [...sample.querySelectorAll('a')];
    const resume = story.querySelector('#resume');
    function displayLesson() {
      const all = location.hash === '#all-beliefs';
      directory.hidden = paired || params.has('lesson') || all || location.hash.startsWith('#belief-');
      story.classList.toggle('home-index', !directory.hidden);
      if (!paired) story.querySelector('.mast').classList.toggle('reference-status', directory.hidden);
      const target = sections.find(el => el.isConnected && '#' + el.id === location.hash) ||
        sections.find(el => el.isConnected && el.dataset.lesson === params.get('lesson')) || sections.find(el => el.isConnected);
      sections.forEach(el => el.hidden = !all && el !== target);
      const current = contents.find(link => link.hash === (all ? '#all-beliefs' : '#' + target.id));
      markReference(sample, current, all ? 'All beliefs' : target.querySelector('h2').textContent);
      if (!all && (params.has('lesson') || location.hash.startsWith('#belief-'))) remember(target);
      resume.hidden = paired || params.has('lesson') || !!location.hash || !resume.hasAttribute('data-saved');
      if (all || !directory.hidden) story.querySelector('.choose-pair').href = 'traditions.html?pair=1';
      else story.querySelector('.choose-pair').href = `traditions.html?pair=1&topic=${target.dataset.lesson}`;
      if (paired) markArea('traditions');
    }
    function selectLesson(link) {
      if (link.hash !== location.hash) history.pushState({guided:true}, '', link.href);
      displayLesson();
      const first = story.querySelector('[data-lesson]:not([hidden])');
      const top = first.getBoundingClientRect().top;
      if (top < 53 || top > innerHeight - 160) {
        story.querySelector('.reference-layout').scrollIntoView();
      }
      if (first.getBoundingClientRect().top > innerHeight - 160) first.scrollIntoView();
    }
    sample.onclick = event => {
      const link = event.target.closest('a');
      if (!link || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      selectLesson(link);
    };
    displayLesson();
    window.addEventListener('popstate', displayLesson);
    // Keep the resume link useful even when reading straight down the guide.
    document.addEventListener('scrollend', () => {
      if (location.hash !== '#all-beliefs' || scrollY < 100 || story.closest('[hidden]')) return;
      const line = document.querySelector('header').offsetHeight + 80;
      const section = sections.find(el => el.getBoundingClientRect().bottom > line);
      if (section && section.getBoundingClientRect().top <= line) remember(section);
    });
  }

  const chronicle = document.querySelector('#chronicle');
  if (chronicle) {
    const scenes = [...chronicle.querySelectorAll('#scenes section')];
    const maps = [...chronicle.querySelectorAll('#maps section')];
    function showMoment() {
      const hash = location.hash.slice(1);
      const map = maps.find(el => el.id === hash);
      const scene = scenes.find(el => map ? el.dataset.subject === map.dataset.subject : el.id === hash) || scenes[0];
      const index = scenes.indexOf(scene);
      scenes.forEach(el => el.hidden = el !== scene);
      maps.forEach(el => el.hidden = el.dataset.subject !== scene.dataset.subject);
      for (const plate of chronicle.querySelectorAll('[data-plate]')) plate.hidden = plate.dataset.plate !== scene.dataset.era;
      const reading = chronicle.querySelector('.history-reading');
      const first = chronicle.querySelector(map ? '#maps' : '#scenes');
      if (reading.firstElementChild !== first) reading.prepend(first);
      const current = chronicle.querySelectorAll('#epochs a')[Number(scene.dataset.era)];
      for (const link of chronicle.querySelectorAll('#epochs a')) {
        if (link === current) link.setAttribute('aria-current', 'step');
        else link.removeAttribute('aria-current');
      }
      const outline = chronicle.querySelector('aside');
      markReference(outline, outline.querySelector(`a[href="#${scene.id}"]`), (map || scene).querySelector('h2').textContent);
      for (const [id, item] of [['earlier', scenes[index-1]], ['later', scenes[index+1]]]) {
        const link = document.getElementById(id);
        link.hidden = !item;
        if (item) {
          link.href = '#' + item.id;
          link.textContent = (id === 'earlier' ? 'Earlier: ' : 'Later: ') + item.querySelector('.tag').textContent.split(' · ')[0];
        }
      }
    }
    function jump(hash) {
      if (hash !== location.hash) history.pushState({guided:true}, '', hash);
      showMoment();
      if (chronicle.querySelector('.history-reading').getBoundingClientRect().top < 90) window.scrollTo(0, 0);
    }
    chronicle.onclick = event => {
      const link = event.target.closest('a[href^="#"]');
      if (!link || event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
      event.preventDefault();
      jump(link.hash);
    };
    for (const picker of chronicle.querySelectorAll('.chapter-picker select')) {
      picker.onchange = () => {
        if (picker.value) jump('#' + picker.value);
        picker.selectedIndex = 0;
      };
    }
    showMoment();
    window.addEventListener('popstate', showMoment);
  }

  const atlas = document.querySelector('#atlas');
  if (atlas) {
    const branches = [...atlas.querySelectorAll('[data-branch]')];
    const profiles = [...atlas.querySelectorAll('[data-profile]')];
    const against = atlas.querySelector('#against');
    const independent = against.closest('[data-profile]');
    const picker = atlas.querySelector('#tree-topic');
    const reading = atlas.querySelector('#tree-reading');
    const lenses = [...reading.querySelectorAll('[data-lens]')];
    const overview = atlas.querySelector('#common');
    const moments = [...atlas.querySelectorAll('[data-moment]')];
    const topicLink = (href, topic) => {
      const url = new URL(href, location);
      url.searchParams.delete('era');
      if (topic) url.searchParams.set('topic', topic);
      else url.searchParams.delete('topic');
      return url.href;
    };
    function showTeaching(profile, topic) {
      const active = lenses.find(el => el.dataset.lens === topic);
      const id = active?.dataset.lens || '';
      const t = topics[id];
      const key = profile?.dataset.profile;
      picker.value = id;
      reading.hidden = !active;
      atlas.classList.toggle('by-teaching', !!active);
      const answers = t?.binary ? ['Yes', 'No'] : [...new Set(Object.values(t?.readings || {}))];
      const root = atlas.querySelector('#profiles-map');
      root.href = topicLink(root.href, id);
      for (const branch of branches) {
        const answer = branch.querySelector('.branch-answer');
        const value = t?.readings[branch.dataset.branch];
        branch.href = topicLink(branch.href, id);
        answer.hidden = !active;
        answer.textContent = value || 'Ask locally';
        // Equal wording gets the same tint. The label carries the meaning on its own.
        if (value) branch.dataset.group = answers.indexOf(value);
        else delete branch.dataset.group;
      }
      for (const link of atlas.querySelectorAll('.profile-title a')) link.href = topicLink(link.href, id);
      for (const lens of lenses) lens.hidden = lens !== active;
      if (!active) return '';
      const local = profile === independent;
      const anchor = local ? profile.querySelector('h2') : profile?.querySelector('.profile-title');
      if (anchor) anchor.after(reading);
      else overview.append(reading);
      active.querySelector('.overall').hidden = !!profile;
      const note = active.querySelector('.specific');
      note.hidden = !profile;
      note.innerHTML = local ? `<strong>Ask locally:</strong> ${t.ask}` : t.positions[key] || '';
      active.querySelector('[data-trace]').dataset.focus = local ? '' : key || '';
      active.querySelector('.clear-topic').href = topicLink(location.href, '');
      return t.label + (t.readings[key] ? ': ' + t.readings[key] : '');
    }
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
    function showProfile() {
      const params = new URL(location).searchParams;
      const key = params.get('church');
      const moment = moments.find(el => el.dataset.moment === params.get('era'));
      const profile = moment ? null : profiles.find(el => el.dataset.profile === key);
      overview.hidden = !!profile || !!moment;
      for (const el of moments) el.hidden = el !== moment;
      for (const el of profiles) el.hidden = profile !== el;
      markArea(profile === independent && params.has('with') ? 'traditions' : 'explore');
      if (profile === independent) showExample();
      const teaching = showTeaching(profile, moment ? '' : params.get('topic'));
      const heading = (moment || profile)?.querySelector('h2') || atlas.querySelector('h1');
      const title = teaching ? `${heading.textContent} · ${teaching}` : heading.textContent;
      const current = moment ? atlas.querySelector(`[data-era-link="${moment.dataset.moment}"]`) :
        branches.find(link => link.dataset.branch === key);
      markReference(atlas.querySelector('#branches'), current, title);
      document.title = title + ' · The Truth';
    }
    function navigate(href) {
      if (location.href !== href) history.pushState({guided:true}, '', href);
      showProfile();
      const panel = atlas.querySelector('.profiles');
      const tree = atlas.querySelector('#branches');
      const offset = panel.offsetLeft === tree.offsetLeft ? Math.max(53, tree.getBoundingClientRect().bottom) : 53;
      if (panel.getBoundingClientRect().top < offset || panel.getBoundingClientRect().top > innerHeight - 140) {
        atlas.querySelector('.reference-layout').scrollIntoView();
      }
    }
    atlas.addEventListener('click', e => {
      const button = e.target.closest('[data-tree-topic]');
      if (button) {
        navigate(topicLink(location.href, button.dataset.treeTopic));
        picker.focus({preventScroll:true});
        return;
      }
      const a = e.target.closest('a[data-branch], #profiles-map, a.clear-topic, a[href^="explore.html"]');
      if (!a || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      navigate(a.href);
      if (a.hidden || a.closest('[hidden]') || a.closest('.tree-examples')) picker.focus({preventScroll:true});
    });
    picker.onchange = () => {
      const target = new URL(location);
      target.hash = '';
      navigate(topicLink(target, picker.value));
    };
    against.onchange = () => {
      const href = 'explore.html?church=independent' + (against.value ? '&with=' + against.value : '#example');
      history.pushState({guided:true}, '', topicLink(href, picker.value));
      showProfile();
    };
    window.addEventListener('popstate', showProfile);
    showProfile();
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
