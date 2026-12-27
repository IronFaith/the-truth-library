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
import explorer
import guide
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
    'canon-study': ('Research', 'Dated witnesses, manuscripts and tests against Esther, Hebrews and Revelation.'),
    'exclusion-study': ('Research', 'The Reformers’ reasons, a disputed death and evidence from outside the Bible.'),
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
    if any(x in host for x in ('vatican', 'hanover.edu', 'churchofengland', 'oca.org', 'opc.org',
                               'crivoice', 'bookofconcord', 'crcna', 'sbc.net', 'ewtn', 'founders.org')):
        return 'Church teaching'
    if any(x in url for x in ('/fathers/', 'lexundria', 'earlychristian', 'stilkunst', 'ccel.org',
                              'augustinus', 'livius', 'sefaria', 'classics.mit', 'papalencyclicals')):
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
        if 'biblegateway' in url:
            label = ref['search'][0] + ' · ' + ref['version'][0]
        elif 'usccb.org/bible/2maccabees/' in url:
            label = '2 Maccabees ' + url.split('/')[-1] + ' · NABRE with notes'
        source = sources.setdefault(url, dict(labels=[], uses=[], kind=source_type(url)))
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

nav = {'topics': 'All questions', 'traditions': 'Compare churches',
       'studies': 'In-depth studies', 'sources': 'Find sources'}
glass = '<svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="10" cy="10" r="7"/><path d="m15 15 6 6"/></svg>'
brand = '<a class="brand" href="index.html"><img src="book.svg" width="40" height="40" alt="">The Truth</a>'


def shell(slug, title, active, content, desc):
    interactive = 'data-trace=' in content or 'id="sample"' in content
    scripts = '<script defer src="explorer.js"></script>' if interactive else ''
    links = ''.join(f'<a href="{s}.html" ' + ('aria-current="page"' if active == s else '') +
                    f'>{label}</a>' for s, label in nav.items())
    write(slug + '.html', f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} · The Truth</title><meta name="description" content="{esc(desc)}">
<link rel="icon" href="book.svg"><link rel="stylesheet" href="style.css">
<script defer src="journey.js"></script><script defer src="library.js"></script>{scripts}</head>
<body id="top" data-page="{slug}"><a class="skip" href="#main">Skip to content</a>
<header><div class="wrap">{brand}<nav aria-label="Main">
<a id="back" hidden href="index.html">Back</a>
<a id="home" class="main-link" href="index.html">Home</a>
<a class="main-link" href="explore.html">Churches</a>
<a class="main-link" href="traditions.html">Compare</a>
<a class="main-link" href="topics.html">Questions</a>
<a class="main-link" href="history.html">Bible &amp; history</a>
<a class="main-link" href="conclusions.html">Conclusions</a>
<a id="my-journey" href="journey.html">My Journey</a>
<a href="topics.html#q" aria-label="Search">{glass}</a>
<details id="menu"><summary>Menu</summary><div>
<a class="mobile-link" href="index.html">Home</a>
<a href="explore.html">Find my church</a>
<a href="history.html">Bible &amp; history</a>
<a href="conclusions.html">Our conclusions</a>
<a href="index.html?start=guide">Guide me through it</a>
<a href="index.html?start=catholic">Catholic vs. Protestant</a>
{links}<a href="index.html?start=church">Look up a church</a>
<a href="index.html?start=faith">Who is Jesus?</a>
<a href="index.html?start=find">Plan a church visit</a>
<a href="method.html">How we weigh the evidence</a></div></details>
</nav></div></header>
<main class="wrap" id="main">{content}</main>{explorer.trace_dialog() if interactive else ''}
<footer><div class="wrap"><a href="topics.html">All questions</a><a href="method.html">Research method</a>
<a href="https://github.com/IronFaith/the-truth-library">GitHub</a></div></footer></body></html>''')


def search_box(placeholder):
    return f'''<form class="search" role="search">{glass}<input id="q" name="q" type="search"
 placeholder="{placeholder}" aria-label="{placeholder}" autocomplete="off"><kbd>/</kbd></form>'''


def filters(labels):
    return '<div class="filters" aria-label="Filter by category">' + ''.join(
        f'<button type="button" aria-pressed="{str(i == 0).lower()}">{esc(name)}</button>'
        for i, name in enumerate(['All', *labels])) + '</div>'


def card(slug):
    p = pages[slug]
    return f'''<a class="entry" data-id="{slug}" data-kind="{esc(p['category'])}" href="{slug}.html">
<span class="tag">{esc(p['category'])}</span><h3>{esc(p['title'])}</h3><p>{esc(p['summary'])}</p>
</a>'''


def route(slug, label):
    return f'<a href="{slug}.html">{esc(label)}</a>'


def publisher(url):
    host = urlsplit(url).netloc.removeprefix('www.')
    return {
        'vatican.va': 'Vatican', 'history.hanover.edu': 'Hanover College · Council of Trent',
        'opc.org': 'Orthodox Presbyterian Church', 'bookofconcord.org': 'Book of Concord',
        'churchofengland.org': 'Church of England', 'oca.org': 'Orthodox Church in America',
        'bfm.sbc.net': 'Southern Baptist Convention', 'founders.org': 'Founders Ministries · 1689 confession',
        'crivoice.org': 'CRI/Voice · Jerusalem, 1672', 'newadvent.org': 'New Advent · historical text',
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
    index_sources('index', verdict)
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
<button aria-expanded="false" aria-controls="check-{slug}">Evidence</button></div>
<div>{esc(left)}</div><div>{esc(right)}</div></div>
<div class="row-case" id="check-{slug}" hidden>{assessment}{documents}
<a href="{slug}.html?from=catholic">Read the answer and objections</a></div>'''
        pages[slug]['title'] = question
    order = ('scripture', 'canon', 'purgatory', 'departed', 'saints', 'salvation')
    assert rows.keys() == set(order)
    return answers, f'''<div class="verdict">{lead}
<details><summary>Why Protestant over Catholic?</summary>{verdict}
<a href="sources.html?page=index">Sources for this judgment</a></details></div>
<div class="contrast-table"><div class="line column-names"><span>Question</span><strong>Catholic</strong><strong>Protestant views</strong></div>
{''.join(rows[k] for k in order)}</div>
<p class="scope">Choose a question for the passages and church documents. Protestant summaries reflect the examples here, not every congregation.</p>'''


answers, quick = short_answers()
profiles = BeautifulSoup(pages['traditions']['body'], 'html.parser')
subjects = visits.read_subjects(profiles, pages)
sections = {
    'explore': ('Find my church', 'Explore non-denominational Christianity and six traditions. Compare local church beliefs.',
                 explorer.explorer(lambda text: md.render(text + '\n\n' + refs))),
    'history': ('Bible & history', 'Explore Greek manuscripts, the canon and the books of Maccabees.', explorer.history()),
    'conclusions': ('Our conclusions', 'Where does the evidence lead? Test the reasons to visit each church.',
                    explorer.conclusions(str(BeautifulSoup(quick, 'html.parser').select_one('.verdict')))),
}
for slug, (title, desc, content) in sections.items():
    assert slug not in pages, slug
    document = BeautifulSoup(content, 'html.parser')
    for link in document.select('a[href*="google.com/maps/"]'):
        link.decompose()
    index_sources(slug, document)
    shell(slug, title, slug, content, desc)
status = '<p id="status" role="status"></p><button hidden id="reset">Show all</button>'
home = re.sub(r'\{([^{}]+)\}', lambda m: f'<a href="{esc(passage_url(m[1]))}">{esc(m[1])}</a>', guide.home(quick, explorer.preview()))
shell('index', 'What does your church believe?', 'index', home,
      'Compare six churches, read the Bible passages and check the original church documents.')
group_labels = {'Foundations': 'Jesus and Christianity', 'Authority': 'Churches and the Bible',
                'Salvation': 'Faith and salvation', 'Sacraments': 'Baptism, Communion and confession',
                'Prayer & worship': 'Prayer, saints and life after death'}
categories = ''.join(f'<a href="topics.html?category={quote(k)}">{v}</a>' for k, v in group_labels.items())
shell('topics', 'All questions', 'topics', f'''
<section id="browse"><h1>What’s your question?</h1>
{search_box('Search for a word or Bible verse')}
<div class="choices" id="groups" hidden><a href="explore.html">Find my church</a><a href="index.html?start=catholic">Catholics and other Christians</a>
{categories}<a href="topics.html?category=All">Show all questions</a></div>
<div hidden>{filters(groups)}</div>
{status}<a id="lookup" hidden href="sources.html">Search the source library</a>
<div class="grid" id="debates">{''.join(map(card, debates))}</div>
<section hidden id="more"><h2>Elsewhere in the library</h2>
<div class="grid"><a class="entry" data-id="compare-faith" data-kind="Authority" href="index.html?start=catholic">
<span class="tag">Side by side</span><h3>Why Protestant over Catholic?</h3>
<p>Catholic vs. Protestant beliefs, our judgment and the strongest Catholic reply.</p></a>
{''.join(f'<a class="entry" data-id="{s}" href="{s}.html"><h3>{t}</h3><p>{d}</p></a>' for s, (t,d,_) in sections.items())}
{''.join(card(s) for s in pages if s not in debates)}</div></section>
</section>''',
      'Read short answers, compare Christian traditions and follow the biblical and historical evidence.')


def evidence_guides():
    result = {}
    colors = {'Explicit': 'text', 'Strong inference': 'inference', 'Disputed': 'disputed',
              'Counterpoint': 'counter', 'Historical': 'history', 'Uncertain': 'uncertain'}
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
            url = passage_url(ref)
            version = parse_qs(urlsplit(url).query)['version'][0]
            passages.append(f'''<details class="passage"><summary><span>
<b class="weight {colors[kind]}">{kind}</b> {esc(ref)}</span>{esc(takeaway)}</summary>
<p>{esc(context)}</p><a href="{esc(url)}">Read {esc(ref)} · {version} on Bible Gateway</a></details>''')
        panel = f'''{comparison}<section class="weigh"><h2>What does the evidence show?</h2>
{''.join(passages)}
<details><summary>Strongest objection</summary><p>{esc(objection.split(' | ')[1])}</p></details>
<details><summary>What would change this reading?</summary><p>{esc(test.split(' | ')[1])}</p></details></section>'''
        parsed = BeautifulSoup(panel, 'html.parser')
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
search['compare-faith'] = 'Catholics and Christians differences comparison ' + BeautifulSoup(quick, 'html.parser').get_text(' ', strip=True)
write('search.json', json.dumps(search, ensure_ascii=False))

# Only trusted, build-time markup goes into the evidence viewer. Extract the same
# passages, qualifications and citations shown in the full static articles.
trails = {}
exercises = {}
for row in read('exercises.md').splitlines():
    if not row or row.startswith('#'):
        continue
    slug, ref, direct, inference, note = row.split(' | ')
    assert slug in subjects and slug not in exercises and passage_url(ref) in sources
    exercises[slug] = dict(ref=ref, url=passage_url(ref), direct=direct, inference=inference, note=note)
for slug, label, readings in visits.readings():
    title, scripture, history, positions = subjects[slug]
    panel = BeautifulSoup(evidence_panels[slug], 'html.parser')
    views = BeautifulSoup(answers[slug][0], 'html.parser') if slug in answers else panel
    sides = views.select_one('.sides')
    assert sides and len(sides.select('p')) == 2
    for link in sides.select('a'):
        link.decompose()
    trails[slug] = dict(title=title, label=label, readings=readings, binary=slug in visits.claims,
                        positions=positions, sides=str(sides), scripture=str(scripture), history=str(history),
                        timeline=guide.timeline(slug), exercise=exercises[slug],
                        passages=''.join(map(str, panel.select('.passage'))),
                        challenges=''.join(map(str, panel.select('.weigh details:not(.passage)'))))
trail_data = json.dumps(dict(churches=visits.labels, topics=trails), ensure_ascii=False)
write('explorer.js', 'const trailData = ' + trail_data + ';\n' + read('explorer.js'))


def brief(slug, page):
    # Only the short answer is required reading.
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
        sections.append(f'<details><summary>{esc(label)}</summary>{p}</details>')
    topic = {'jesus': 'trinity', 'succession': 'scripture'}.get(slug, slug)
    church_link = f'<a href="traditions.html?topic={topic}">Compare all six churches</a>' if topic in subjects else ''
    trace = f'<button class="trace-link" data-trace="{slug}">Trace this teaching</button>' if slug in subjects else ''
    intro = f'<p class="conclusion"><strong>Our reading</strong> {lead.decode_contents()}</p>'
    evidence = str(reason)
    application = ''
    if slug in answers:
        answer, documents, visit = answers[slug]
        intro = f'<div class="short-answer">{answer}</div>'
        evidence = f'{lead}{reason}<p><strong>Compare the church statements</strong></p>{documents}'
        application = f'<details class="argument"><summary>What does this mean for my church choice?</summary>{visit}<a href="index.html?start=find">Help me choose a church</a></details>'
    return f'''<article class="brief"><div id="position"></div><h1>{esc(page["title"])}</h1>{trace}
{intro}{evidence_panels[slug]}{guide.timeline(slug)}
<details class="argument" id="argument"><summary>Read the full argument</summary>
{evidence}<div class="evidence">{"".join(sections)}</div></details>
{application}
<div class="checks">{church_link}<a class="citations" href="sources.html?page={slug}">Sources for this answer</a></div>
<fieldset class="reflection"><legend>Where do you stand on our reading?</legend>
<div class="switches"><button data-response="agree">I agree</button><button data-response="disagree">I disagree</button>
<button data-response="unsure">Still unsure</button></div>
<small role="status"></small></fieldset>
{guide.reading(slug, pages)}</article>'''


def chapters(body):
    """Let readers choose a section after the answer instead of scrolling long tables."""
    for h in body.select('h2'):
        if h['id'] == 'short-answer':
            continue
        section = body.new_tag('details', id=h['id'], attrs={'class': 'chapter'})
        label = body.new_tag('summary')
        label.string = h.get_text()
        section.append(label)
        while h.next_sibling and h.next_sibling.name != 'h2':
            section.append(h.next_sibling.extract())
        h.replace_with(section)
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
    if slug in studies and slug not in ('handout', 'slides'):
        p['body'] = chapters(content)
    toc = content.select('h2')
    aside = ''
    if len(toc) > 1:
        aside = '<p class="tag">On this page</p>' + ''.join(
            f'<a href="#{h["id"]}">{esc(h.get_text())}</a>' for h in toc)
    aside += f'<p class="tag">Further reading</p>{route("sources", "Sources on this page").replace("sources.html", "sources.html?page="+slug)}'
    aside += route('traditions', 'Compare churches')
    crumb = 'studies' if slug in studies else 'topics'
    body = f'''<div class="reading"><article>
<div class="crumb"><a href="{crumb}.html">{nav[crumb]}</a> / {esc(p['category'])}</div>
<h1>{esc(p['title'])}</h1>{p['body']}</article><aside>{aside}</aside></div>'''
    shell(slug, p['title'], active, body, p['summary'])

shell('studies', 'Studies and discussion guides', 'studies', '''<section class="intro"><p class="tag">Further reading</p>
<h1>Studies & discussion guides</h1><p>Follow an argument in depth or use a shorter guide to lead a group.</p></section>
<div class="grid">''' + ''.join(map(card, studies)) + '</div>', 'Long-form evidence and printable group discussions.')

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
source_titles = {'index': 'Why Protestant rather than Catholic?', **{s: p['title'] for s, p in pages.items()}}
source_titles.update({s: item[0] for s, item in sections.items()})
source_roles = {
    'Scripture': 'Read the surrounding verses to check the interpretation.',
    'Church teaching': 'This documents what a church teaches, not whether that teaching is biblical.',
    'Historical texts': 'This witnesses to a belief or event in its own setting, not necessarily its origin.',
    'Research & editions': 'Check the edition, author and underlying evidence before drawing a conclusion.',
    'Reading queue': 'A lead for further study. Its argument has not been verified here.',
}
for url, data in sources.items():
    host = urlsplit(url).netloc.removeprefix('www.')
    key = urlsplit(url).path.rstrip('/').split('/')[-1]
    label = names.get(key, max(data['labels'], key=len))
    guide_uses = guide_sources.get(url, {})
    links = [f'<a href="index.html?start=catholic">Why Protestant rather than Catholic?</a>' if s == 'index'
             else f'<a href="{s}.html">{esc(source_titles[s])}</a>' for s in data['uses'] if s != 'traditions']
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
    row = f'''<li data-kind="{esc(data['kind'])}" data-pages="{' '.join([*data['uses'], *guide_uses])}" data-alias="{esc(aliases + ' ' + host)}">
<span class="tag">{esc(data['kind'])} · {esc(publisher(url))}</span>
<a class="ref" href="{esc(url)}">{esc(label)}</a>{'<p>'+esc(note)+'</p>' if note else ''}
<details><summary>How to use this source</summary><p>{source_roles[data['kind']]}</p>
<div>Used in: {uses}</div></details></li>'''
    records.append((label.casefold(), row))
options = ''.join(f'<option value="{s}">{esc(title)}</option>' for s, title in source_titles.items())
options += '<optgroup label="Church guide">' + ''.join(
    f'<option value="topic-{s}">{esc(subjects[s][0])}</option>' for s in subjects) + '</optgroup>'
shell('sources', 'Source library', 'sources', f'''<section class="source-list">
<h1>Sources</h1><p id="source-scope"></p>
<p class="scope">A church statement tells you what that church teaches. Scripture and historical texts let you test its claim. <a href="method.html#grade-the-inference">How to weigh the evidence</a></p>
{search_box('Find a passage, author or document')}
<details class="filter-box"><summary>Filter by question or source type</summary>
<select id="page" aria-label="Filter by page"><option value="">All questions</option>{options}</select>
{filters(dict.fromkeys(d['kind'] for d in sources.values()))}</details>{status}
<ul class="sources">{''.join(r for _, r in sorted(records))}</ul>
<button type="button" class="primary" id="load" hidden>Show more sources</button>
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
                allowed = {'topic': subjects, 'left': visits.churches, 'right': visits.churches, 'pair': ['1']}
                assert values[0] in allowed[key], link
        if target == 'sources.html' and 'page' in parse_qs(link.query):
            scope = parse_qs(link.query)['page'][0]
            assert docs[target].find('option', value=scope), link
        if link.fragment:
            assert docs[target].find(id=link.fragment), (name, target, link.fragment)
assert len(docs['slides.html'].select('article details')) == 8
print(f'{len(docs)} pages, {len(debates)} debates, {len(sources)} unique source URLs; all internal links and anchors verified.')
print(f'Church guide: {len(subjects)} teachings x {len(visits.churches)} profiles with church sources.')
