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

out = Path('_site')
if out.exists():
    shutil.rmtree(out)
out.mkdir()
for asset in ('style.css', 'library.js', 'book.svg'):
    shutil.copy(asset, out)


def write(name, text):
    (out / name).write_text(text, encoding='utf-8')


def read(name):
    return Path(name).read_text(encoding='utf-8')


write('hill.svg', landscape())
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


def verse(m):
    ref = m[1]
    version = 'NABRE' if 'Maccabees' in ref else 'ESV'
    return f'[{ref}](https://www.biblegateway.com/passage/?search={quote(ref)}&version={version})'


def source_type(url):
    host = urlsplit(url).netloc
    if 'biblegateway' in host or re.search(r'usccb.org/bible/[^/]+/[1-9]', url):
        return 'Scripture'
    if 'doi.org' in host:
        return 'Reading queue'
    if any(x in host for x in ('vatican', 'hanover.edu', 'churchofengland', 'oca.org', 'opc.org',
                               'crivoice', 'bookofconcord', 'crcna', 'sbc.net', 'ewtn')):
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
    pages[slug] = dict(title=title, category=category, summary=summary, body=str(body),
                       text=' '.join(body.stripped_strings))


for block in re.split(r'^# ', read('debates.md'), flags=re.M)[1:]:
    header, text = block.split('\n', 1)
    slug, category, title = header.split(' | ')
    assert slug not in pages and re.fullmatch('[a-z-]+', slug)
    groups.setdefault(category, []).append(slug)
    article(slug, category, title, text)

debates = list(pages)
article('traditions', 'Compare churches', '', read('traditions.md'))
article('method', 'Method', '', read('method.md'))
for slug, (kind, summary) in studies.items():
    article(slug, kind, '', read('studies/' + slug + '.md'), summary)

nav = {'index': 'Debates', 'traditions': 'Compare churches', 'studies': 'Studies',
       'sources': 'Sources', 'method': 'Method'}
glass = '<svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="10" cy="10" r="7"/><path d="m15 15 6 6"/></svg>'
brand = '<a class="brand" href="index.html"><img src="book.svg" width="40" height="40" alt="">The Truth</a>'


def shell(slug, title, active, content, desc):
    links = ''.join(f'<a href="{s}.html" ' + ('aria-current="page"' if active == s else '') +
                    f'>{label}</a>' for s, label in nav.items())
    search = '' if slug in ('index', 'sources') else f'<a href="index.html#q" aria-label="Search library">{glass}</a>'
    write(slug + '.html', f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} · The Truth</title><meta name="description" content="{esc(desc)}">
<link rel="icon" href="book.svg"><link rel="stylesheet" href="style.css">
<script defer src="library.js"></script></head>
<body id="top"><a class="skip" href="#main">Skip to content</a>
<header><div class="wrap">{brand}<nav aria-label="Library">{links}</nav>{search}</div></header>
<main class="wrap" id="main">{content}</main>
<footer><div class="wrap"><a href="#top">Back to top ↑</a><a href="method.html">Research method</a>
<a href="https://github.com/IronFaith/the-truth-library">GitHub ↗</a></div></footer></body></html>''')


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
<span class="arrow" aria-hidden="true">↗</span></a>'''


def route(slug, label):
    return f'<a href="{slug}.html">{esc(label)} <span aria-hidden="true">→</span></a>'


status = '<p id="status" role="status"></p><button hidden id="reset">Show all</button>'
hero = '''<section class="hero"><div><p class="tag">A Scripture-first library</p>
<h1>What do Christians<br>believe, <em>and why?</em></h1>
<p>Explore the case for Christianity and the questions that divide churches. Compare biblical passages, historical sources and the strongest objections.</p>'''
hero += search_box('Search topics, verses or sources') + '</div><img src="hill.svg" alt=""></section>'
shell('index', 'Christian belief and disputed doctrine', 'index', hero + f'''
<section id="browse"><div class="head"><h2>Explore the debates</h2>{route("traditions","Compare churches")}</div>
{filters(groups)}{status}<a id="lookup" hidden href="sources.html">Search the source library →</a>
<div class="grid" id="debates">{''.join(map(card, debates))}</div>
<section hidden id="more"><h2>Elsewhere in the library</h2>
<div class="grid">{''.join(card(s) for s in pages if s not in debates)}</div></section>
</section>''',
      'Read short answers, compare Christian traditions and follow the biblical and historical evidence.')
write('search.json', json.dumps({s: p['text'] for s, p in pages.items()}, ensure_ascii=False))

for slug, p in pages.items():
    debate = slug in debates
    active = 'index' if debate else 'studies' if slug in studies else slug
    toc = BeautifulSoup(p['body'], 'html.parser').select('h2')
    aside = ''
    if toc:
        aside = '<p class="tag">On this page</p>' + ''.join(
            f'<a href="#{h["id"]}">{esc(h.get_text())}</a>' for h in toc)
    if debate:
        same = groups[p['category']]
        start = same.index(slug) + 1
        related = (same[start:] + same[:start-1])[:3]
        aside = '<p class="tag">Related questions</p>' + ''.join(route(s, pages[s]['title']) for s in related)
    aside += f'<p class="tag">Further reading</p>{route("sources", "Sources on this page").replace("sources.html", "sources.html?page="+slug)}'
    aside += route('traditions' if slug != 'traditions' else 'studies',
                   'Compare churches' if slug != 'traditions' else 'All studies')
    crumb = 'studies' if slug in studies else 'index'
    body = f'''<div class="reading"><article class="{"brief" if debate else ""}">
<div class="crumb"><a href="{crumb}.html">← {nav[crumb]}</a> / {esc(p['category'])}</div>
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
for url, data in sources.items():
    host = urlsplit(url).netloc.removeprefix('www.')
    key = urlsplit(url).path.rstrip('/').split('/')[-1]
    label = names.get(key, max(data['labels'], key=len))
    uses = ' · '.join(f'<a href="{s}.html">{esc(pages[s]["title"])}</a>' for s in data['uses'])
    aliases = ' '.join(data['labels'])
    row = f'''<li data-kind="{esc(data['kind'])}" data-pages="{' '.join(data['uses'])}" data-alias="{esc(aliases)}">
<span class="tag">{esc(data['kind'])} · {esc(host)}</span>
<a class="ref" href="{esc(url)}">{esc(label)} ↗</a><div>Used in: {uses}</div></li>'''
    records.append((label.casefold(), row))
options = ''.join(f'<option value="{s}">{esc(p["title"])}</option>' for s, p in pages.items())
shell('sources', 'Source library', 'sources', f'''<section class="intro"><p class="tag">Evidence index</p>
<h1>Source library</h1><p>{len(sources)} linked resources. Multiple editions may represent one witness.
Reading queue entries are leads only. <a href="collections.html">Read the collection guide</a>.</p></section>
<div class="tools">{search_box('Find a passage, author or document')}<select id="page" aria-label="Filter by page">
<option value="">All pages</option>{options}</select></div>
{filters(dict.fromkeys(d['kind'] for d in sources.values()))}{status}
<ul class="sources">{''.join(r for _, r in sorted(records))}</ul>''', 'Find Scripture, primary texts, church statements and scholarship by topic.')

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
        if link.fragment:
            assert docs[target].find(id=link.fragment), (name, target, link.fragment)
assert len(docs['slides.html'].select('details')) == 8
print(f'{len(docs)} pages, {len(debates)} debates, {len(sources)} unique source URLs; all internal links and anchors verified.')
