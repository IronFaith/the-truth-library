"""Build the public reading library from Markdown. No server or client framework."""
from pathlib import Path
from urllib.parse import parse_qs, quote, urlsplit
from html import escape as esc
import json
import re
import shutil

from bs4 import BeautifulSoup
from markdown_it import MarkdownIt

from engraving import landscape
import reference
import explorer
import guide
import timeline
import visits

out = Path('_site')
if out.exists():
    shutil.rmtree(out)
out.mkdir()
for asset in ('library.js', 'journey.js', 'book.svg'):
    shutil.copy(asset, out)


def write(name, text):
    (out / name).write_text(text, encoding='utf-8')


def read(name):
    return Path(name).read_text(encoding='utf-8')


write('hill.svg', landscape())
write('style.css', read('style.css') + '\n' + read('explorer.css'))
refs = read('references.md')
md = MarkdownIt().enable('table')
pages = {}
sources = {}
groups = {}
studies = {
    'witnesses': ('Research', 'Follow Paul’s account, compare the Gospels and test rival explanations of the resurrection.'),
    'authority': ('Research', 'How six churches defend their authority, and what could correct each one.'),
    'canon-study': ('Research', 'Dated witnesses, manuscripts and tests against Esther, Hebrews and Revelation.'),
    'exclusion-study': ('Research', 'Why the Reformers disagreed and what six printed Bibles reveal about omission.'),
    'prayer-study': ('Research', 'Prayer for the dead, appeals to saints and the timing of purification.'),
    'collections': ('Source guide', 'Annotated archives, historical texts, repositories and a separate reading queue.'),
    'handout': ('Discussion · 10 min', 'A short group reading with questions about the canon.'),
    'slides': ('Discussion · 30 min', 'Eight sections with expandable speaker notes for a longer conversation.'),
}


def passage_url(ref):
    version = 'NABRE' if 'Maccabees' in ref else 'ESV'
    return f'https://www.biblegateway.com/passage/?search={quote(ref)}&version={version}'


def verse(m):
    return f'[{m[1]}]({passage_url(m[1])})'


def source_type(url):
    host = urlsplit(url).netloc
    if 'biblegateway' in host or re.search(r'usccb.org/bible/[^/]+/[1-9]', url):
        return 'Scripture'
    if 'doi.org' in host:
        return 'Reading queue'
    if any(x in host for x in ('vatican', 'hanover.edu', 'churchofengland', 'oca.org', 'opc.org', 'gracechurch.org',
                               'crivoice', 'bookofconcord', 'crcna', 'sbc.net', 'ewtn', 'founders.org')):
        return 'Church teaching'
    if any(x in url for x in ('/fathers/', 'lexundria', 'earlychristianwritings.com/text/', 'stilkunst', 'ccel.org',
                               'augustinus', 'livius', 'sefaria', 'classics.mit', 'sourcebooks.fordham.edu',
                               'archive.org/download/')):
        return 'Historical texts'
    return 'Research & editions'


def article(slug, category, title, text, summary=''):
    body = BeautifulSoup(md.render(re.sub(r'\{([^{}]+)\}', verse, text) + '\n\n' + refs), 'html.parser')
    if not title:
        title = body.h1.extract().get_text(strip=True)
    if not summary:
        summary = body.p.get_text()
    if re.search(r'\]\[|\]\(', body.get_text()):
        raise ValueError('Unresolved link: ' + slug)
    for h in body.select('h2,h3'):
        h['id'] = re.sub('[^a-z0-9]+', '-', h.get_text().lower()).strip('-')
    for table in body.select('table'):
        table.wrap(body.new_tag('div', attrs={'class': 'scroll', 'tabindex': '0',
                   'role': 'region', 'aria-label': 'Comparison table, scroll horizontally'}))
    index_sources(slug, body)
    pages[slug] = dict(title=title, category=category, summary=summary, body=str(body),
                       text=' '.join(body.stripped_strings))


def index_sources(slug, body):
    for a in body.select('a[href^="https:"]'):
        url = a['href']
        if 'github.com/IronFaith/' in url:
            continue
        ref = parse_qs(urlsplit(url).query)
        label = a.get_text(' ', strip=True)
        if 'archive.org/download/' in url:
            row = a.find_parent('li')
            if row and row.parent.name == 'ul' and row.strong:
                label = row.strong.get_text(strip=True) + ' · ' + label
            elif 'statementbycommi' in url:
                label = 'Bible Society circular · 1827 · ' + label
            elif 'britishbiblesoc' in url:
                label = 'Canton · Bible Society history I · ' + label
            elif '1559calv' in url:
                label = 'Calvin · Institutes · 1559 · ' + label.removeprefix('1559 ')
            elif '1545-biblia' in url:
                label = 'Luther · Maccabees prefaces · 1545 · ' + label
        if 'biblegateway' in url:
            label = ref['search'][0] + ' · ' + ref['version'][0]
        source = sources.setdefault(url, dict(labels=[], uses=[], kind=source_type(url)))
        if slug in studies:
            heading = a.find_previous('h2')
            if heading:
                source.setdefault('chapters', {}).setdefault(slug, heading['id'])
        if slug not in source['uses']:
            source['uses'].append(slug)
        if label not in source['labels']:
            source['labels'].append(label)


for block in re.split(r'^# ', read('debates.md'), flags=re.M)[1:]:
    header, text = block.split('\n', 1)
    slug, category, title = header.split(' | ')
    assert slug not in pages and re.fullmatch('[a-z-]+', slug)
    groups.setdefault(category, []).append(slug)
    article(slug, category, title, text)

debates = list(pages)
profile_text, teaching_text = read('traditions.md'), read('teachings.md')
article('traditions', 'Church guide', 'Compare churches', profile_text + '\n\n' + teaching_text,
        'Check a teaching in one church or compare it across six traditions, with sources.')
article('method', 'Method', '', read('method.md'))
for slug, (kind, summary) in studies.items():
    article(slug, kind, '', read('studies/' + slug + '.md'), summary)

nav = {'explore': 'Churches', 'traditions': 'Compare', 'topics': 'Questions'}
directory = {
    'Find a church': [
        ('index.html?start=guide', 'Help me get started'),
        ('explore.html', 'Church family tree'),
        ('index.html?start=identify', 'Identify my church'),
        ('index.html?start=find', 'Plan a visit'),
        ('journey.html', 'My Journey')],
    'Compare beliefs': [
        ('traditions.html', 'All six churches'),
        ('traditions.html?pair=1', 'Choose two churches'),
        ('explore.html?church=independent', 'Check a non-denominational church'),
        ('index.html?start=catholic', 'Catholic vs. Protestant'),
        ('conclusions.html', 'Our conclusions')],
    'Study the evidence': [
        ('topics.html', 'All questions'),
        ('timeline.html', 'Church history & teaching maps'),
        ('history.html', 'Bible manuscripts'),
        ('studies.html', 'Studies & discussion guides'),
        ('sources.html', 'Source library'),
        ('method.html', 'How we weigh evidence')],
}
menu = ''.join(f'<section><strong class="tag">{label}</strong>' +
               ''.join(f'<a href="{href}">{esc(name)}</a>' for href, name in items) +
               '</section>' for label, items in directory.items())
glass = '<svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="10" cy="10" r="7"/><path d="m15 15 6 6"/></svg>'
brand = '<a class="brand" href="index.html"><img src="book.svg" width="40" height="40" alt="">The Truth</a>'


def shell(slug, title, active, content, desc):
    interactive = 'data-trace=' in content
    scripts = '<script defer src="explorer.js"></script>' if interactive else ''
    area = {'history':'studies', 'timeline':'studies', 'sources':'studies', 'method':'studies', 'conclusions':'traditions'}.get(active, active)
    links = ''.join(f'<a href="{s}.html" data-area="{s}"' +
                    (f' aria-current="{"page" if slug == s else "true"}"' if area == s else '') +
                    f'>{label}</a>' for s, label in nav.items())
    write(slug + '.html', f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} · The Truth</title><meta name="description" content="{esc(desc)}">
<link rel="icon" href="book.svg"><link rel="stylesheet" href="style.css">
<script defer src="journey.js"></script><script defer src="library.js"></script>{scripts}</head>
<body id="top" data-page="{slug}"><a class="skip" href="#main">Skip to content</a>
<header><div class="wrap">{brand}<nav aria-label="Main">{links}</nav>
<div class="utilities">
<a id="back" hidden href="index.html">Back</a>
<a href="topics.html#q" aria-label="Search">{glass}</a>
<details id="menu"><summary>Menu</summary><div>{menu}</div></details>
</div></div></header>
<main class="wrap" id="main">{content}</main>{explorer.trace_dialog() if interactive else ''}
<footer><div class="wrap"><a href="index.html">Home</a><a href="studies.html">Library</a>
<a href="journey.html">My Journey</a><a href="#top">Back to top</a></div></footer></body></html>''')


def search_box(placeholder):
    return f'''<form class="search" role="search">{glass}<input id="q" name="q" type="search"
 placeholder="{placeholder}" aria-label="{placeholder}" autocomplete="off"><kbd>/</kbd></form>'''


def card(slug, short=''):
    p = pages[slug]
    extra = ' data-extra' if slug not in debates else ''
    title = re.sub(r'^\d+[a-z]? · ', '', p['title'])
    alias = f' data-alias="{esc(title)}" title="{esc(title)}"' if short else ''
    return f'''<a class="entry" data-id="{slug}" data-kind="{esc(p['category'])}"{extra}{alias} href="{slug}.html">
<span class="tag">{esc(p['category'])}</span><h3>{reference.icon(slug) if short else ''}{esc(short or title)}</h3><p>{esc(guide.findings.get(slug, p['summary']))}</p>
</a>'''


def publisher(url):
    host = urlsplit(url).netloc.removeprefix('www.')
    return {
        'vatican.va': 'Vatican', 'history.hanover.edu': 'Hanover College · Council of Trent',
        'opc.org': 'Orthodox Presbyterian Church', 'bookofconcord.org': 'Book of Concord',
        'churchofengland.org': 'Church of England', 'oca.org': 'Orthodox Church in America',
        'bfm.sbc.net': 'Southern Baptist Convention', 'founders.org': 'Founders Ministries · 1689 confession',
        'crivoice.org': 'CRI/Voice · Jerusalem, 1672', 'newadvent.org': 'New Advent · historical text',
        'archive.org': 'Internet Archive · scan',
        'biblegateway.com': 'Bible Gateway · ' + parse_qs(urlsplit(url).query).get('version', [''])[0],
    }.get(host, host)


def source_link(link):
    address = link['href']
    return f'<a href="{esc(address)}"><small>{esc(publisher(address))}</small><span>{esc(link.get_text())}</span></a>'


def short_answers():
    answers = {}
    rows = {}

    def render(text):
        fragment = BeautifulSoup(md.render(re.sub(r'\{([^{}]+)\}', verse, text) + '\n\n' + refs), 'html.parser')
        assert not re.search(r'\]\[|\]\(', fragment.get_text()), text
        return fragment

    opening, *blocks = re.split(r'^## ', read('answers.md'), flags=re.M)
    verdict = render(opening)
    lead = verdict.p.extract()
    for block in blocks:
        header, text = block.split('\n', 1)
        slug, label, question = header.split(' | ')
        assert slug in debates and slug not in answers
        summary, text = text.strip().split('\n\n', 1)
        left, right = summary.split(' | ')
        fragment = render(text)
        catholic, protestant, assessment, documents, visit = fragment.select('p')
        assert all(p.strong for p in (catholic, protestant, assessment))
        index_sources(slug, fragment)
        first, *other = documents.select('a')
        assert other
        sides = f'''<div class="sides"><div>{catholic}{source_link(first)}</div>
<div>{protestant}{source_link(other[0])}</div></div>'''
        answer = f'{sides}<div class="takeaway">{assessment}</div>'
        answers[slug] = (answer, documents, visit)
        pages[slug]['text'] += f' Catholic vs Christian Protestant {label} {question} ' + fragment.get_text(' ', strip=True)
        rows[slug] = f'''<div class="line"><div class="row-question"><a href="{slug}.html?from=catholic">{esc(question)}</a>
<button aria-expanded="false" aria-controls="check-{slug}">Sources</button></div>
<div>{esc(left)}</div><div>{esc(right)}</div></div>
<div class="row-case" id="check-{slug}" hidden>{documents}
<a href="{slug}.html?from=catholic">Read the answer and objections</a></div>'''
        pages[slug]['title'] = question
    order = ('scripture', 'canon', 'purgatory', 'departed', 'saints', 'salvation')
    assert rows.keys() == set(order)
    judgment = f'''<div class="verdict">{lead}
{verdict}<a href="sources.html?page=conclusions">Sources for this judgment</a></div>'''
    return answers, judgment, f'''<div class="contrast-table"><div class="line column-names"><span>Question</span><strong>Catholic</strong><strong>Protestant views</strong></div>
{''.join(rows[k] for k in order)}</div>
<p class="scope">Choose a question for the passages and church documents. Protestant summaries reflect the examples here, not every congregation.</p>'''


answers, judgment, quick = short_answers()
profiles = BeautifulSoup(pages['traditions']['body'], 'html.parser')
subjects = visits.read_subjects(profiles, pages)
example = explorer.local_example()
questions = explorer.local_questions(example)
exercises = {}
for row in read('exercises.md').splitlines():
    if not row or row.startswith('#'):
        continue
    slug, ref, direct, inference, note = row.split(' | ')
    assert slug in subjects and slug not in exercises
    url = passage_url(ref)
    exercises[slug] = dict(ref=ref, url=url, version=parse_qs(urlsplit(url).query)['version'][0],
                           direct=direct, inference=inference, note=note)
assert exercises.keys() == subjects.keys() and example.keys() <= subjects.keys()


def passage_note(ref, observation, kind='Explicit'):
    version = 'NABRE' if 'Maccabees' in ref else 'ESV'
    return f'''<div class="passage-note">{reference.badge(kind)}
<a href="{esc(passage_url(ref))}">{esc(ref)} · {version}</a><span>{esc(observation)}</span></div>'''


observations = {s: passage_note(item['ref'], item['direct']) for s, item in exercises.items()}
lesson_notes = dict(observations)
lesson_notes['canon'] = passage_note('Hebrews 11:35', 'The hope of resurrection may echo the martyrs in 2 Maccabees 7. The verse gives no list of biblical books.', 'Disputed')
lesson_notes['perseverance'] += passage_note('Hebrews 6:4-12', 'The writer also warns about falling away.')
lesson_notes['scripture'] += passage_note('Acts 17:10-12', 'The Bereans check Paul’s message against Scripture.')
lesson_notes['departed'] += passage_note('2 Maccabees 12:38-46', 'The writer approves of prayer for the dead. Churches disagree on this book’s authority.')
lesson_notes['saints'] = passage_note('1 Timothy 2:1-6', 'Paul calls for prayer for others and names Christ as the one mediator.') + passage_note(
    exercises['saints']['ref'], exercises['saints']['direct'] + ' Churches disagree on this book’s authority.')


def render_note(text):
    return md.render(re.sub(r'\{([^{}]+)\}', verse, text) + '\n\n' + refs)


sections = {
    'explore': ('Find my church', 'Explore six traditions or compare a local church’s beliefs.',
                 explorer.explorer(render_note, example, lesson_notes, subjects)),
    'timeline': ('Church history & teaching maps', 'Follow a timeline of Christian beliefs from the early churches through the Reformation and beyond.',
                 timeline.render(read('timeline.md'), render_note, subjects, exercises)),
    'history': ('Bible & history', 'Explore Greek manuscripts, the canon and the books of Maccabees.', explorer.history()),
    'conclusions': ('Our conclusions', 'Where does the evidence lead? Test the reasons to visit each church.',
                    explorer.conclusions(judgment)),
}
for slug, (title, desc, content) in sections.items():
    assert slug not in pages, slug
    document = BeautifulSoup(content, 'html.parser')
    if slug == 'explore':
        era_targets = {a['href']: panel['data-moment'] for panel in document.select('[data-moment]')
                       for a in panel.select('a[href^="https:"]')}
        tree_targets = {a['href']: panel['data-lens'] for panel in document.select('[data-lens]')
                        for a in panel.select('a[href^="https:"]')}
    for link in document.select('a[href*="google.com/maps/"]'):
        link.decompose()
    if slug == 'timeline':
        timeline_targets = {}
        for panel in document.select('section[data-subject]'):
            for a in panel.select('a[href^="https:"]'):
                timeline_targets.setdefault(a['href'], panel['id'])
    index_sources(slug, document)
    shell(slug, title, slug, content, desc)
status = '<p id="status" role="status"></p><button hidden id="reset">Show all</button>'
home = re.sub(r'\{([^{}]+)\}', lambda m: f'<a href="{esc(passage_url(m[1]))}">{esc(m[1])}</a>', guide.home(quick, explorer.preview(subjects, lesson_notes)))
shell('index', 'What does your church believe?', 'index', home,
      'Compare six churches, read the Bible passages and check the original church documents.')
group_labels = {'Foundations': 'Jesus and Christianity', 'Authority': 'Churches and the Bible',
                'Salvation': 'Faith and salvation', 'Sacraments': 'Baptism, Communion and confession',
                'Prayer & worship': 'Prayer, saints and life after death'}
assert guide.findings.keys() == reference.symbols.keys() == reference.summaries.keys() == set(debates)
question_grid = [item for row in guide.question_rows for item in row]
assert sorted(key for key, _ in question_grid) == sorted(debates)
tools = {}
for group, items in directory.items():
    for href, name in items:
        if '?' in href or href in ('journey.html', 'sources.html', 'studies.html'):
            tools[f'tool-{len(tools)}'] = href, name, group
tools['local-comparison'] = 'index.html?lesson=trinity&view=independent&with=roman-catholic', 'Catholic and non-denominational churches', 'Compare beliefs'
for key, church in visits.churches.items():
    tools[f'profile-{key}'] = f'explore.html?church={key}', church['name'], 'Church profile'
tool_cards = ''.join(f'<a class="entry" data-extra data-id="{key}" href="{href}"><h3>{esc(label)}</h3><p>{group}</p></a>'
                     for key, (href, label, group) in tools.items())
shell('topics', 'All questions', 'topics', f'''
<section id="browse" class="atlas"><div class="question-heading"><h1>Questions</h1>
<label><input type="checkbox" id="summaries" aria-controls="debates"> Short answers</label></div>
<div class="question-tools">{search_box('Search the library')}
<select id="category" aria-label="Filter questions by topic"><option value="">All topics</option>
{''.join(f'<option value="{esc(k)}">{v}</option>' for k, v in group_labels.items())}</select>
</div>
{status}<a id="lookup" hidden href="sources.html">Search the source library</a>
<div class="grid" id="debates">{''.join(card(s, short) for s, short in question_grid)}{tool_cards}
{''.join(f'<a class="entry" data-extra data-id="{s}" href="{s}.html"><h3>{t}</h3><p>{d}</p></a>' for s, (t,d,_) in sections.items())}
{''.join(card(s) for s in pages if s not in debates)}</div>
</section>''',
      'Read short answers, compare Christian traditions and follow the biblical and historical evidence.')


def evidence_guides():
    result = {}
    for block in re.split(r'^# ', read('evidence.md'), flags=re.M)[1:]:
        slug, *rows, objection, test = block.strip().splitlines()
        assert slug in debates and slug not in result
        assert objection.startswith('Objection | ') and test.startswith('Test | ')
        comparison = ''
        if slug not in answers:
            marker, left, first, right, second = rows.pop(0).split(' | ')
            assert marker == 'Compare', slug
            comparison = f'''<div class="short-answer"><div class="sides">
<div><p><strong>{esc(left)}</strong>{esc(first)}</p></div>
<div><p><strong>{esc(right)}</strong>{esc(second)}</p></div></div></div>'''
        assert len(rows) >= 2, slug
        passages = []
        for row in rows:
            kind, ref, takeaway, context = row.split(' | ')
            counter = kind == 'Counterpoint'
            if counter:
                kind = 'Explicit'
            if slug not in observations:
                observations[slug] = passage_note(ref, takeaway, kind)
            url = passage_url(ref)
            version = parse_qs(urlsplit(url).query)['version'][0]
            passages.append(f'''<div class="passage">{reference.badge(kind)}
<a href="{esc(url)}">{esc(ref)} · {version}</a>
<p>{'<em>Counterpoint:</em> ' if counter else ''}<strong>{esc(takeaway)}</strong> <span class="context">{esc(context)}</span></p></div>''')
        definition, voices, _, _ = reference.summaries[slug]
        panel = f'''{comparison}<section class="weigh">
<div class="definition"><strong>What is it?</strong> {esc(definition)}</div>
<div class="voices"><strong>{"Who teaches it?" if slug in subjects else "Who holds these views?"}</strong> {esc(voices)}</div>
<div class="evidence-heading"><h2>Biblical evidence</h2><a href="method.html#grade-the-inference">How we judge each claim</a></div>
{''.join(passages)}
{reference.assessment(slug)}
<div class="challenge-note"><h3>Strongest objection</h3><p>{esc(objection.split(' | ')[1])}</p></div>
<div class="challenge-note"><h3>What would change this reading?</h3><p>{esc(test.split(' | ')[1])}</p></div></section>'''
        parsed = BeautifulSoup(panel, 'html.parser')
        index_sources(slug, BeautifulSoup(observations[slug], 'html.parser'))
        index_sources(slug, parsed)
        pages[slug]['text'] += ' ' + parsed.get_text(' ', strip=True)
        result[slug] = panel
    assert set(result) == set(debates)
    return result


evidence_panels = evidence_guides()
search = {s: p['text'] for s, p in pages.items()}
for s, (t, d, content) in sections.items():
    search[s] = t + ' ' + d + ' ' + BeautifulSoup(content, 'html.parser').get_text(' ', strip=True)
search['explore'] += ' nondenominational non denominational independent'
for key, (href, label, group) in tools.items():
    search[key] = label + ' ' + group
    if href.endswith('independent'):
        search[key] += ' nondenominational independent differences comparison Grace Community Church'
    if href.endswith('catholic'):
        search[key] += ' Why Protestant over Catholic? Catholics and Christians differences comparison'
write('search.json', json.dumps(search, ensure_ascii=False))

# Only trusted, build-time markup goes into the evidence viewer. Extract the same
# passages, qualifications and citations shown in the full static articles.
trails = {}
for slug, label, readings in visits.readings():
    title, scripture, history, positions = subjects[slug]
    panel = BeautifulSoup(evidence_panels[slug], 'html.parser')
    trails[slug] = dict(title=title, label=label, readings=readings, binary=slug in visits.claims,
                        assessment=reference.assessment(slug), observation=lesson_notes[slug],
                        ask=questions[slug], positions=positions, scripture=str(scripture), history=str(history),
                        exercise=exercises[slug], related=explorer.case_link(slug),
                        passages=''.join(map(str, panel.select('.passage'))),
                        challenges=''.join(map(str, panel.select('.challenge-note'))))
trail_data = json.dumps(dict(churches=visits.labels, topics=trails, example=example), ensure_ascii=False)
write('explorer.js', 'const trailData = ' + trail_data + ';\n' + read('explorer.js'))


def brief(slug, page):
    # The detailed case and the short reference use the same passage records.
    body = BeautifulSoup(page['body'], 'html.parser')
    paragraphs = body.find_all('p', recursive=False)
    lead, reason, *rest = paragraphs
    sections = []
    for p in rest:
        heading = p.find('strong', recursive=False)
        assert heading, f'Add a short bold section heading to {slug}'
        label = heading.extract().get_text().rstrip('.:')
        if label == 'Discuss':
            label = 'Question for discussion'
        sections.append(f'<h3>{esc(label)}</h3>{p}')
    topic = {'jesus': 'trinity', 'succession': 'scripture'}.get(slug, slug)
    church_link = (f'<a href="explore.html?topic={topic}">Family tree</a><a href="traditions.html?topic={topic}">Compare all six churches</a>'
                   if topic in subjects else '')
    trace = f'''<div data-perspective="{slug}" hidden></div>
<button class="trace-link" data-trace="{slug}">Church documents and history</button>''' if slug in subjects else ''
    evidence = f'{lead}{reason}'
    application = ''
    if slug in answers:
        answer, documents, visit = answers[slug]
        evidence = f'<div class="short-answer">{answer}</div>{evidence}<p><strong>Compare the church statements</strong></p>{documents}'
        application = f'{visit}<a href="index.html?start=find">Help me choose a church</a>'
    panel = BeautifulSoup(evidence_panels[slug], 'html.parser')
    passages = panel.select_one('.weigh').extract()
    contexts = []
    for passage in passages.select('.passage'):
        contexts.append(f'<p>{passage.a} {passage.select_one(".context").extract()}</p>')
    if slug in exercises and exercises[slug]['url'] not in [a['href'] for a in passages.select('a')]:
        passages.select_one('.assessment').insert_before(BeautifulSoup(lesson_notes[slug], 'html.parser'))
    history = subjects[slug][2] if slug in subjects else ''
    return f'''<article class="brief"><div id="position"><a class="crumb" href="topics.html?category={quote(page["category"])}">Questions / {esc(group_labels[page["category"]])}</a></div>
<h1>{reference.icon(slug)}{esc(page["title"])}</h1>
<div class="reader" data-unit="Part">
<section id="answer" data-label="Answer"><div id="evidence">{passages}</div>{history}
<div class="checks">{trace}{church_link}{explorer.case_link(slug)}</div>
{guide.timeline(slug)}
<details class="argument" id="argument"><summary>Full study and discussion</summary>
{panel}<h3>Passages in context</h3>{''.join(contexts)}
{evidence}<div class="evidence">{"".join(sections)}</div></details>
<a class="citations" href="sources.html?page={slug}">Sources for this answer</a></section>
<section id="reflect" data-label="Reflect">{application}
<fieldset class="reflection"><legend>Where do you stand on our reading?</legend>
<div class="switches"><button data-response="agree">I agree</button><button data-response="disagree">I disagree</button>
<button data-response="unsure">Still unsure</button></div>
<small role="status"></small></fieldset></section></div>
{guide.reading(slug, pages)}</article>'''


def chapters(body, slug):
    """Keep headings and anchors intact for direct links, print and script-free reading."""
    if slug == 'handout':
        for n, p in enumerate(body.find_all('p', recursive=False)[1:], 1):
            if p.strong:
                h = body.new_tag('h2', id=f'part-{n}')
                h.string = p.strong.extract().get_text().rstrip('.:')
                p.insert_before(h)
    unit = 'Slide' if slug == 'slides' else 'Section'
    reader = body.new_tag('div', attrs={'class':'reader', 'data-unit':unit})
    for h in body.find_all('h2', recursive=False):
        section = body.new_tag('section', attrs={'data-label':h.get_text(strip=True)})
        while h.next_sibling and h.next_sibling.name != 'h2':
            section.append(h.next_sibling.extract())
        section.insert(0, h.extract())
        for items in section.find_all('ul', recursive=False):
            if slug not in ('authority', 'witnesses') and h['id'] != 'what-printers-actually-did':
                continue
            items['class'] = 'record-map'
            for item in items.find_all('li', recursive=False):
                heading = item.strong.extract()
                text = body.new_tag('div')
                for child in list(item.contents):
                    text.append(child.extract())
                item.extend([heading, text])
                if slug == 'authority':
                    family = item.a['href'].removeprefix('#')
                    assert family in visits.churches
                    item['data-family'] = family
        if slug == 'authority' and h['id'] in visits.churches:
            link = body.new_tag('a', href='explore.html?church=' + h['id'], attrs={'class':'case-link'})
            link.string = 'Explore this church’s teachings'
            section.append(link)
        reader.append(section)
    body.append(reader)
    return str(body)


shell('journey', 'My Journey', 'journey', guide.journey({s: pages[s]['title'] for s in debates}),
      'Keep track of open questions, revisit your reading and plan a church visit on this device.')
guide_doc = BeautifulSoup(visits.compare(profiles, subjects), 'html.parser')
for group in guide_doc.select('.source-links'):
    links = group.select('a')
    group.clear()
    for link in links:
        group.append(link)
        link.append(guide_doc.new_tag('small'))
        link.small.string = publisher(link['href'])
guide_html = str(guide_doc)
guide_sources = {}
for section in guide_doc.select('.teaching, .profile'):
    key = section['id']
    if key.startswith('topic-'):
        label = subjects[key[6:]][0]
        target = 'traditions.html?topic=' + key[6:]
    else:
        label = visits.churches[key]['name']
        target = 'traditions.html#' + key
    for link in section.select('a[href^="https:"]'):
        if link['href'] in sources:
            guide_sources.setdefault(link['href'], {})[key] = (target, label)
for slug, p in pages.items():
    if slug == 'traditions':
        shell(slug, p['title'], slug, guide_html, p['summary'])
        continue
    if slug in debates:
        shell(slug, p['title'], 'topics', brief(slug, p), p['summary'])
        continue
    active = 'studies' if slug in studies else slug
    content = BeautifulSoup(p['body'], 'html.parser')
    heading = 'Maccabees discussion' if slug == 'slides' else esc(re.sub(r'^\d+[a-z]? · ', '', p['title']))
    body = f'''<article class="study atlas">
<div class="crumb"><a href="studies.html">Library</a> / {esc(p['category'])}</div>
<h1>{heading}</h1>{chapters(content, slug)}
<div class="section-links"><a href="sources.html?page={slug}">Sources for this page</a>
<a href="studies.html">All studies</a><a href="traditions.html">Compare churches</a></div></article>'''
    shell(slug, p['title'], active, body, p['summary'])

shell('studies', 'Library', 'studies', '''<section class="atlas" id="library"><h1>Library</h1>
<div class="choices"><a href="timeline.html"><span>Church history<small>Timeline &amp; teaching maps</small></span></a>
<a href="history.html"><span>Explore Bible manuscripts<small>Compare three ancient copies</small></span></a>
<a href="sources.html"><span>Search sources<small>Passages, documents and historical texts</small></span></a>
<a href="method.html"><span>Research method<small>How we weigh evidence</small></span></a></div>
<h2>Studies &amp; discussion guides</h2>
<div class="grid">''' + ''.join(map(card, studies)) + '</div></section>', 'Long-form evidence and printable group discussions.')

# A link in a paragraph may say only “chapter VI”. Give the standalone index
# a document title, especially when several sections share a single URL.
names = {
    'augustine.html': 'Augustine · On Christian Doctrine, dating and canon list',
    'athanasius.html': 'Athanasius · Festal Letter 39, Greek and English',
    'jerome.html': 'Jerome · Preface to Kings, Latin and dating',
    'canon4.html': 'Bible Research · Canon comparison table',
    'carthage.html': 'Carthage · Dating the African canon list',
    'canon-of-scripture': 'Orthodox Church in America · Canon of Scripture Q&A',
    '03279a.htm': 'Apostolic Canons · Dating and form of the collection',
    '1302.htm': 'Augustine · Enchiridion 69, 110',
    '1316.htm': 'Augustine · Care of the Dead §3',
    '120118.htm': 'Augustine · City of God XVIII.36',
    '0406.htm': 'Tertullian · On Monogamy 10',
    '0109.htm': 'Ignatius · Smyrnaeans 6–8',
    '0126.htm': 'Justin Martyr · First Apology 46, 61, 66–67',
    '0714.htm': 'Didache · Baptism and confession, 7 and 14',
    '1010.htm': '1 Clement · Faith, succession and Paul, 32–33, 42–44, 47',
    '3811.htm': 'Chalcedon (451) · Definition of faith and canon 15',
    '250103.htm': 'Eusebius · Church History III.3, 10, 25',
    '250106.htm': 'Eusebius · Church History VI.25, quoting Origen',
    'articles-religion': 'Church of England · Articles of Religion',
    'creeddositheus.html': 'Jerusalem (1672) · Confession of Dositheus',
    'wcf.html': 'Westminster Confession of Faith',
    'bfm2000': 'Southern Baptist Convention · Baptist Faith and Message 2000',
    'canons-dort': 'Canons of Dort · Election and perseverance',
    'of-new-obedience': 'Augsburg Confession VI · New obedience',
    'of-god': 'Augsburg Confession I · God',
    'of-the-son-of-god': 'Augsburg Confession III · The Son of God',
    '__P17.HTM': 'Catholic Catechism 242, 245–248 · The Son and the Holy Spirit',
    '__P2N.HTM': 'Catholic Catechism 1030–1032 · Purgatory and prayer for the dead',
    '__P9H.HTM': 'Catholic Catechism 2683 · Asking saints to pray',
    'vat-ii_const_19651118_dei-verbum_en.html': 'Vatican II · Dei Verbum 8–10, Scripture and Tradition',
    '__P3K.HTM': 'Catholic Catechism 1250–1252 · Infant baptism',
    'of-the-church': 'Augsburg Confession VII · The Church',
    'of-the-lords-supper': 'Augsburg Confession X · The Lord’s Supper',
    'of-baptism': 'Augsburg Confession IX · Baptism',
    'of-confession': 'Augsburg Confession XI · Confession',
    'of-justification': 'Augsburg Confession IV · Justification',
    'of-repentance': 'Augsburg Confession XII · Repentance',
    'of-worship-of-saints': 'Augsburg Confession XXI · Worship of saints',
    'institutes.v.vi.html': 'Calvin · Institutes III.5.8, indulgences and purgatory',
    '1makk-vorrede.php': 'Luther · 1545 preface to 1 Maccabees',
    '2makk-vorrede.php': 'Luther · 1545 preface to 2 Maccabees',
    'holy-eucharist': 'Orthodox Church in America · Holy Eucharist',
    'holy-spirit': 'Orthodox Church in America · Holy Spirit',
    'jerome_preface_solomon.htm': 'Jerome · Prologue to the Books of Solomon',
    'jerome_preface_kings.htm': 'Jerome · Preface to Kings',
    '__P41.HTM': 'Catholic Catechism 1367 · Eucharistic sacrifice',
    'vat-ii_const_19641121_lumen-gentium_en.html': 'Vatican II · Lumen Gentium 16, 20–22, 56, 59–62',
    'canons-29-36-of-the-breviarium-of-the-council-of-hippo-393': 'Hippo · Latin rule 36 and translation',
}
records = []
source_notes = {
    'lateran4.asp': 'Canon 21 sets a yearly rule for confession after the age of discretion. It does not date the first practice of confession.',
    'hf_p-vi_spe_19651207_common-declaration.html': 'Sections 2–4 recall the 1054 censures and distinguish the individuals concerned from the churches.',
    '__P2N.HTM': 'Sections 1030–32 define final purification for the saved and explain why Catholics pray for the dead.',
    '__P9H.HTM': 'Section 2683 explicitly encourages asking saints to intercede.',
    'ct04.html': 'Look for “Machabees” in the Old Testament list. Trent names both books.',
    'ct06.html': 'Chapters 7–8 explain why Catholics include renewal in justification while denying anyone earns initial grace.',
    'vat-ii_const_19651118_dei-verbum_en.html': 'Sections 8–10 explain how Rome understands Scripture, Tradition and the authority to interpret them.',
    'wcf.html': 'See I.2–3 for the book list, XXI.4 for prayer for the dead and XXXII.1 for holiness at death.',
    'articles-religion': 'Article VI distinguishes books used for instruction from those used to establish doctrine. XXII addresses purgatory and saints.',
    'of-the-mass': 'Paragraph 94 distinguishes prayer for the dead from offering the Lord’s Supper for them.',
    'of-the-lords-supper': 'Article X says Christ’s body and blood are truly present and given to those who eat.',
    'of-worship-of-saints': 'Article XXI distinguishes imitating the saints’ faith from calling on them.',
    'the-mass': 'Part II, article II, paragraphs 12–15 give the Lutheran objection to purgatory.',
    'chapter-1-the-holy-scriptures': 'Paragraphs 2–3 list the accepted books and exclude the Apocrypha.',
    'chapter-22-religious-worship-and-the-sabbath-day': 'Paragraphs 2–4 identify the recipient of worship and exclude prayer for the dead.',
    'chapter-31-state-humanity-after-death-resurrection-of-dead': 'Paragraph 1 places the righteous in paradise, made perfect in holiness at death.',
    'funeral-service': 'See Commendation and Farewell for the prayer entrusting the deceased to God’s mercy.',
}
source_titles = {s: p['title'] for s, p in pages.items()}
source_titles.update({s: item[0] for s, item in sections.items()})
source_roles = {
    'Scripture': 'Read the surrounding verses to check the interpretation.',
    'Church teaching': 'This documents what a church teaches, not whether that teaching is biblical.',
    'Historical texts': 'This witnesses to a belief or event in its own setting, not necessarily its origin.',
    'Research & editions': 'Check the edition, author and underlying evidence before drawing a conclusion.',
    'Reading queue': 'A lead for further study. Its argument has not been verified here.',
}
# One disputed question traced from passages to historical and confessional sources.
source_sample = {'2 Maccabees 12:38-46', '1 Corinthians 3:5-17', '1302.htm', '__P2N.HTM', 'wcf.html'}
for url, data in sources.items():
    host = urlsplit(url).netloc.removeprefix('www.')
    key = urlsplit(url).path.rstrip('/').split('/')[-1]
    label = names.get(key, max(data['labels'], key=len))
    if host == 'earlychristianwritings.com' and '/text/' not in url and key != 'mark-prior.html':
        work = key.removesuffix('.html').replace('1corinthians', '1 Corinthians').title()
        label = f'Early Christian Writings · {work} · dating'
    if host == 'gracechurch.org' and key == 'doctrinal-statement':
        label = 'Grace Community Church · ' + label.removeprefix('Grace: ')
    guide_uses = guide_sources.get(url, {})
    links = []
    for s in data['uses']:
        if s == 'traditions':
            continue
        if s == 'timeline':
            links.append(f'<a href="timeline.html#{timeline_targets[url]}">{esc(source_titles[s])}</a>')
        elif s == 'explore' and host == 'pewresearch.org':
            links.append('<a href="explore.html?church=independent#affiliation">Non-denominational affiliation</a>')
        elif s == 'explore' and host == 'gracechurch.org':
            links.append('<a href="explore.html?church=independent#example">Non-denominational example</a>')
        elif s == 'explore' and url in tree_targets:
            links.append(f'<a href="explore.html?topic={tree_targets[url]}">Church family tree</a>')
        elif s == 'explore' and url in era_targets:
            links.append(f'<a href="explore.html?era={era_targets[url]}">Family history</a>')
        else:
            href = s + '.html'
            if chapter := data.get('chapters', {}).get(s):
                href += '#' + chapter
            links.append(f'<a href="{href}">{esc(source_titles[s])}</a>')
    links.extend(f'<a href="{target}">Guide: {esc(title)}</a>' for target, title in guide_uses.values())
    uses = ' · '.join(links)
    assert uses, url
    aliases = ' '.join(data['labels'] + list(guide_uses))
    note = source_notes.get(key)
    if 'biblegateway' in host:
        note = {
            '1 Corinthians 3:5-17': 'Verses 13–15 distinguish the work that burns from the builder who is saved.',
            '1 Corinthians 10:14-22': 'Verse 16 calls the cup and bread a participation in Christ’s blood and body. Paul does not specify how.',
            'Matthew 16:13-20': 'Jesus gives Peter the keys in verse 19. Whether later bishops inherit that authority is a further question.',
            '2 Maccabees 12:38-46': 'Verses 43–46 give the narrator’s judgment on prayer for the dead. Churches disagree on this book’s authority.',
            '2 Maccabees 15:11-16': 'In the vision, the departed pray for the living. Notice who speaks to whom.',
            '2 Thessalonians 2:15': 'Paul tells his readers to hold to both oral and written teaching.',
        }.get(parse_qs(urlsplit(url).query)['search'][0])
    sample_key = parse_qs(urlsplit(url).query)['search'][0] if 'biblegateway' in host else key
    sample = ' data-sample' if sample_key in source_sample else ''
    row = f'''<li{sample} data-kind="{esc(data['kind'])}" data-pages="{' '.join([*data['uses'], *guide_uses])}" data-alias="{esc(aliases + ' ' + host)}">
<span class="tag">{esc(data['kind'])} · {esc(publisher(url))}</span>
<a class="ref" href="{esc(url)}">{esc(label)}</a>{'<p>'+esc(note)+'</p>' if note else ''}
<details><summary>How to use this source</summary><p>{source_roles[data['kind']]}</p>
<div>Used in: {uses}</div></details></li>'''
    records.append((label.casefold(), row))
options = ''.join(f'<option value="{s}">{esc(title)}</option>' for s, title in source_titles.items())
options += '<optgroup label="Church guide">' + ''.join(
    f'<option value="topic-{s}">{esc(subjects[s][0])}</option>' for s in subjects) + '</optgroup>'
shell('sources', 'Source library', 'sources', f'''<section class="source-list">
<a class="crumb" href="studies.html">Library</a><h1>Sources</h1><p id="source-scope"></p>
{search_box('Find a passage, author or document')}
<div class="filter-box">
<select id="page" aria-label="Filter by page"><option value="">All questions</option>{options}</select>
<select id="category" aria-label="Filter by source type"><option value="">All source types</option>
{''.join(f'<option>{esc(k)}</option>' for k in dict.fromkeys(d['kind'] for d in sources.values()))}</select></div>{status}
<button class="trace-link" id="show-sources" hidden></button>
<h2 id="source-sample" hidden>Example: prayer for the dead</h2>
<ul class="sources">{''.join(r for _, r in sorted(records))}</ul>
<p class="scope">Multiple editions may represent one witness. Reading queue entries are leads only. <a href="collections.html">How to use these sources</a>.</p></section>''', 'Find Scripture, primary texts, church statements and scholarship by topic.')

# Check the actual generated site, including cross-page fragment targets.
docs = {f.name: BeautifulSoup(read(f), 'html.parser') for f in out.glob('*.html')}
for name, doc in docs.items():
    ids = [el['id'] for el in doc.select('[id]')]
    assert len(set(ids)) == len(ids) and len(doc.select('h1')) == 1, name
    for el in doc.select('[href],[src]'):
        link = urlsplit(el.get('href') or el['src'])
        if link.scheme:
            assert link.scheme == 'https' and link.netloc, link
            continue
        target = link.path or name
        assert (out / target).is_file(), (name, target)
        if target == 'traditions.html':
            for key, values in parse_qs(link.query).items():
                allowed = {'topic': subjects, 'left': visits.churches, 'right': visits.churches, 'pair': ['1', 'independent']}
                assert values[0] in allowed[key], link
        if target == 'sources.html' and 'page' in parse_qs(link.query):
            scope = parse_qs(link.query)['page'][0]
            assert docs[target].find('option', value=scope), link
        if link.fragment:
            assert docs[target].find(id=link.fragment), (name, target, link.fragment)
assert len(docs['slides.html'].select('article details')) == 8
assert len(docs['sources.html'].select('[data-sample]')) == len(source_sample)
print(f'{len(docs)} pages, {len(debates)} debates, {len(sources)} unique source URLs; all internal links and anchors verified.')
print(f'Church guide: {len(subjects)} teachings x {len(visits.churches)} profiles with church sources.')
