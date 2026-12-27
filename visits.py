"""Short practical comparisons based on the six sourced profiles in traditions.md."""
from html import escape
from urllib.parse import quote, quote_plus


# Match only the specific confessions compared in the library. Codes correspond
# to the options in the three prompts below, not to an assessment of truth.
churches = {
    'roman-catholic': dict(
        name='Roman Catholic', visit='a Catholic Mass', search='Roman Catholic parish',
        answers=('pope', 'grace', 'body'),
        reason='You want a visible church that can settle disputes through the pope and bishops.',
        case='Jesus gives Peter the keys in Matthew 16:18–19. If you believe that responsibility continues through the bishops of Rome, Catholicism gives you a concrete answer to who can settle a dispute.',
        test='Peter’s role is clear. Why should every later bishop of Rome inherit authority over every church?',
        ask='Can you show me how the earliest churches understood Peter’s authority?',
        compare='eastern-orthodox', difference='Both celebrate Christ’s real presence. The Orthodox do not give one bishop final authority over all the others.',
        evidence='papacy', passage='Matthew 16:13-20'),
    'eastern-orthodox': dict(
        name='Eastern Orthodox', visit='an Orthodox Divine Liturgy', search='Eastern Orthodox church',
        answers=('council', 'grace', 'body'),
        reason='You trust the shared witness of the ancient churches without giving one bishop the final word.',
        case='In Acts 15 the apostles and elders resolve a dispute together. Orthodoxy offers continuity through bishops, councils and common worship without requiring submission to a pope.',
        test='Apostles were present in Acts 15. How do we recognize which later councils speak for the whole Church?',
        ask='When bishops disagree, how does your parish know which decisions to follow?',
        compare='roman-catholic', difference='Catholicism also values councils but gives the pope authority to settle certain disputes for the whole Church.',
        evidence='succession', passage='Acts 15:1-29'),
    'lutheran': dict(
        name='Lutheran', visit='a Lutheran service', search='Lutheran church',
        answers=('scripture', 'grace', 'body'),
        reason='You want Scripture to judge church teaching and believe Christ gives his body and blood in Communion.',
        case='Paul calls the cup a participation in Christ’s blood in 1 Corinthians 10:16. Lutherans understand this to mean Christ gives his body and blood with the bread and wine.',
        test='Does participation mean receiving Christ’s body and blood with the bread and wine, or sharing in him spiritually by faith?',
        ask='What does Christ give me at Communion that remembering his death alone would not?',
        compare='reformed', difference='Both put Scripture first. Reformed churches emphasize receiving Christ spiritually by faith in Communion.',
        evidence='communion', passage='1 Corinthians 10:14-22'),
    'reformed': dict(
        name='Reformed / Presbyterian', visit='a Presbyterian service', search='Presbyterian church',
        answers=('scripture', 'covenant', 'spiritual'),
        reason='You see baptism as a sign of God’s promise to believers and their children.',
        case='Peter extends the promise to his listeners and their children in Acts 2:39. Presbyterians take this as part of a larger biblical pattern in which children belong to the community of God’s promise.',
        test='The same verse speaks of those God calls. Is the promise enough to establish who should be baptized?',
        ask='Why baptize a believer’s child before the child can express faith?',
        compare='baptist', difference='Both appeal to Scripture. Baptists wait for a personal profession of faith before baptism.',
        evidence='infants', passage='Acts 2:37-42'),
    'anglican': dict(
        name='Anglican', visit='an Anglican service', search='Anglican church',
        answers=('scripture', 'grace', 'spiritual'),
        reason='You value bishops and shared worship, but want Scripture to be able to correct them.',
        case='The Bereans tested preaching against Scripture in Acts 17:11. Historic Anglican teaching pairs that kind of testing with bishops, common prayer and receiving Christ spiritually by faith.',
        test='Anglican parishes vary widely. What happens when bishops and members read the same passage differently?',
        ask='How do the Bible and the historic Articles of Religion shape what this parish teaches?',
        compare='lutheran', difference='Both baptize infants. Lutherans speak specifically of Christ’s body and blood being given in the meal.',
        evidence='scripture', passage='Acts 17:10-12'),
    'baptist': dict(
        name='Baptist', visit='a Baptist service', search='Baptist church',
        answers=('scripture', 'profession', 'memorial'),
        reason='You think baptism should follow a person’s own decision to trust Jesus.',
        case='In Acts 8, Philip explains Jesus before the traveler asks to be baptized. Baptist churches make that order central: hear the gospel, profess faith, then be baptized by immersion.',
        test='An adult convert gives a clear example. Does that example rule out baptizing believers’ children?',
        ask='How do you understand Peter’s words that baptism saves in 1 Peter 3:21?',
        compare='reformed', difference='Presbyterians also test doctrine by Scripture but baptize believers’ children as a sign of God’s promise.',
        evidence='baptism', passage='Acts 8:26-39'),
}

questions = [
    ('Two churches disagree. Who gets the final say?', 'Authority', {
        'scripture': ('The Bible, even if church leaders disagree', 'Scripture is the final test of church teaching.'),
        'pope': ('The pope and the bishops together', 'The pope and bishops have a binding teaching role.'),
        'council': ('The bishops together, without a pope in charge', 'Bishops discern together within the Church’s tradition.'),
    }),
    ('Should a Christian family baptize their baby?', 'Baptism', {
        'profession': ('Wait until the child can choose to follow Jesus', 'Baptism follows a personal profession of faith.'),
        'grace': ('Yes, because God gives grace in baptism', 'God offers grace in baptism, including to infants.'),
        'covenant': ('Yes, as a sign of God’s promise to the family', 'Baptism marks God’s promise to believers and their children.'),
    }),
    ('What do the bread and cup mean at Communion?', 'Communion', {
        'body': ('Christ gives us his actual body and blood', 'Christ’s body and blood are truly given.'),
        'spiritual': ('We receive Christ spiritually through faith', 'Believers receive Christ spiritually by faith.'),
        'memorial': ('The bread and cup are symbols to remember Jesus by', 'The meal is a symbolic remembrance of Jesus.'),
    }),
]


def maps(key, label='Find nearby on Google Maps'):
    c = churches[key]
    query = quote_plus(c['search'] + ' near me')
    return f'<a class="primary" href="https://www.google.com/maps/search/?api=1&amp;query={query}" aria-label="Find a nearby {c["name"]} church on Google Maps">{label}</a>'


def argument(key):
    c = churches[key]
    ref = c['passage']
    return f'''<p><strong>Why visit?</strong> {escape(c["case"])}</p>
<p><strong>What to test:</strong> {escape(c["test"])}</p>
<p><strong>Ask on Sunday:</strong> “{escape(c["ask"])}”</p>
<div class="checks"><a href="https://www.biblegateway.com/passage/?search={quote(ref)}&amp;version=ESV">{ref}</a>
<a href="{c["evidence"]}.html">Check the argument</a>
<a href="traditions.html?left={key}">Check this church’s teachings</a></div>'''


def read_subjects(body, pages):
    subjects = {}
    for h in body.find_all('h2'):
        if ' | ' not in h.get_text():
            continue
        slug, title = h.get_text().split(' | ')
        assert slug in pages and slug not in subjects, slug
        scripture, history = h.find_next_siblings('p', limit=2)
        positions = {}
        for li in h.find_next_sibling('ul').select('li'):
            key, text = li.decode_contents().split(': ', 1)
            assert li.a and li.a['href'].startswith('https://') and key not in positions, key
            positions[key] = text
        assert positions.keys() == churches.keys(), slug
        subjects[slug] = (title, scripture, history, positions)
    return subjects


# These are specific statements, not totals for whole traditions. The
# short readings below always link to the longer, sourced entry in teachings.md.
claims = {
    'trinity': ('Jesus is God', set(churches)),
    'scripture': ('Scripture alone is the final test', {'lutheran', 'reformed', 'anglican', 'baptist'}),
    'canon': ('1 & 2 Maccabees are Scripture', {'roman-catholic', 'eastern-orthodox'}),
    'purgatory': ('Affirms Catholic purgatory', {'roman-catholic'}),
    'saints': ('May ask saints in heaven to pray', {'roman-catholic', 'eastern-orthodox'}),
    'papacy': ('Pope has authority over all churches', {'roman-catholic'}),
    'infants': ('Baptizes babies', set(churches) - {'baptist'}),
}

summaries = {
    'departed': ('Prayer for the dead', 'Encouraged', 'Encouraged', 'Not forbidden', 'Rejected', 'Funeral prayers', 'Rejected'),
    'salvation': ('Made right with God', 'Forgiven and renewed', 'Faith working through love', 'By faith alone', 'By faith alone', 'By faith alone', 'Repent and believe'),
    'baptism': ('What baptism does', 'Gives new life', 'Gives new life', 'Offers grace', 'Seals God’s promise', 'Sign of new birth', 'Pictures faith'),
    'communion': ('What is received at Communion?', *['Christ’s body and blood'] * 3, 'Receive Christ spiritually', 'Receive Christ spiritually', 'Symbols of remembrance'),
    'confession': ('Confession to a priest', 'Required for grave sins', 'Expected', 'Private confession kept', 'Confess to God', 'Available', 'No such rite'),
    'mary': ('Mary', 'Mother of God, assumed into heaven', 'Mother of God, glorified', *['Virgin birth affirmed'] * 4),
    'perseverance': ('Falling away', 'Grace can be lost', 'Restoration may be needed', 'Can lose the Spirit', 'True believers endure', 'Can fall and return', 'True believers endure'),
}


labels = dict(zip(churches, ('Catholic', 'Orthodox', 'Lutheran', 'Reformed', 'Anglican', 'Baptist'), strict=True))


def readings():
    for slug, (label, yes) in claims.items():
        yield slug, label, {key: 'Yes' if key in yes else 'No' for key in churches}
    for slug, (label, *values) in summaries.items():
        yield slug, label, dict(zip(churches, values, strict=True))


def overview(subjects):
    assert claims.keys() | summaries.keys() == subjects.keys()
    assert all(yes <= churches.keys() for _, yes in claims.values())
    head, rows = [], []
    for key, label in labels.items():
        head.append(f'<th scope="col" data-col="{key}"><a href="traditions.html?left={key}">{label}</a></th>')
    for slug, label, values in readings():
        cells = []
        for key, answer in values.items():
            kind = answer.lower() if slug in claims else 'phrase'
            cells.append(f'''<td data-col="{key}" data-reading-key="{escape(answer)}" class="{kind}">
<button data-trace="{slug}" data-focus="{key}" aria-label="{labels[key]}: {escape(label)} — {escape(answer)}">
<small>{labels[key]}</small><span>{escape(answer)}</span></button></td>''')
        tally = f'<small>{list(values.values()).count("Yes")} of {len(values)} say yes</small>' if slug in claims else ''
        rows.append(f'''<tr class="{'binary' if slug in claims else 'descriptive'}"><th scope="row"><a data-topic="{slug}" href="traditions.html?topic={slug}">{escape(label)}</a>{tally}</th>
{''.join(cells)}</tr>''')
    return f'''<div id="overview">
<div class="switches" id="show-rows" hidden aria-label="Filter by agreement">
<button data-mode="all" aria-pressed="true">All</button><button data-mode="different">Differences</button>
<button data-mode="same">Agreements</button></div>
<p class="matrix-help">Choose an answer to trace its evidence, or a teaching to see the whole row explained.</p>
<table class="matrix" aria-label="Beliefs in representative church documents">
<thead><tr><th scope="col">Teaching</th>{''.join(head)}</tr></thead>
<tbody>{''.join(rows)}</tbody></table>
<p class="scope">Counts show which short answers match. Churches may share a belief but express it differently. A majority does not settle what Scripture teaches.</p>
<details class="key"><summary>Which churches and documents are represented?</summary>
<p>Roman Catholic, Eastern Orthodox, Lutheran, Reformed (Presbyterian), Anglican and Baptist. We use Luther’s Bible for his treatment of Maccabees, the Church of England for Anglican examples, and the 1689 London confession where the Southern Baptist statement is silent. “No” includes teachings incompatible with the claim. Local practice can differ.</p>
<p>Printing Maccabees is different from accepting it as Scripture. Luther printed both separately; the Anglican articles allow reading them for instruction. <a data-topic="canon" href="traditions.html?topic=canon">Check the book lists</a>.</p></details>
{family_tree()}</div>'''


def buildings():
    drawings = [
        'M6 60V28L15 9 24 28V60M6 28H24M12 38v-5m6 5v-5M24 59V32l16-12 16 12v27M32 59V45q8-16 16 0v14M15 9V1m-4 4h8M36 32h8',
        'M7 60V35h50v25M4 35l12-8h32l12 8M20 27C12 14 30 15 32 5 34 15 52 14 44 27ZM32 8V0m-4 3h8M26 59V45q6-12 12 0v14M14 42v9m36-9v9',
        'M7 60V39l16-9V17L32 4l9 13v13l16 9v21M23 30h18M23 17h18M29 21v5m6-5v5M26 60V46q6-12 12 0v14M15 42v9m34-9v9',
    ]
    return [f'<svg aria-hidden="true" viewBox="0 0 64 64"><path d="{d}M2 60h60M8 63h48"/></svg>' for d in drawings]


def family_tree():
    def branch(key, label):
        return f'<a href="traditions.html?left={key}">{label}</a>'
    art = buildings()
    return f'''<details class="key families"><summary>How are these churches related?</summary>
<p>All six trace their faith to Jesus and the apostles. These are three broad families, not a complete history of every split.</p>
<div class="tree"><b>Christianity</b><div>{art[0]}{branch("roman-catholic","Roman Catholic")}</div>
<div>{art[1]}{branch("eastern-orthodox","Eastern Orthodox")}</div>
<div>{art[2]}<b>Protestant</b>{branch("lutheran","Lutheran")}{branch("reformed","Reformed")}{branch("anglican","Anglican")}{branch("baptist","Baptist")}</div></div>
<a href="explore.html">Explore the families and non-denominational churches</a></details>'''


def compare(body, subjects):
    """Use the same comparison and its citations for direct links and recommendations."""
    options = ''.join(f'<a data-key="{key}" href="traditions.html?left={key}&amp;pair=1">{c["name"]}</a>'
                      for key, c in churches.items())
    profiles = []
    for key, c in churches.items():
        heading = body.find(id=key)
        explanation, challenge = heading.find_next_siblings('p', limit=2)
        profiles.append(f'''<div id="{key}" class="profile"><strong>{c['name']}</strong>
<button class="save-church" data-save="{key}" aria-label="Save {c['name']} for a visit">Save for a visit</button>
<details><summary>Why visit {escape(c["visit"])}?</summary><p>{escape(c["reason"])}</p>{explanation}{challenge}
<p><strong>Ask:</strong> {escape(c["ask"])}</p><div class="checks">
<a href="authority.html#{key}">Who can correct this church?</a>{maps(key, 'Find nearby')}</div></details></div>''')
    sections = []
    for slug, (title, scripture, history, positions) in subjects.items():
        rows = ''
        for key, text in positions.items():
            claim, citations = text.split('<a ', 1)
            rows += f'''<div data-church="{key}"><strong>{churches[key]["name"]}</strong>
<div>{claim.strip()}</div><div class="source-links"><a {citations}</div></div>'''
        sections.append(f'''<section class="teaching" id="topic-{slug}">
<h2>{escape(title)}</h2><div class="positions">{rows}</div>
<div class="evidence-note">
<details><summary>Where did this teaching come from?</summary>{history}</details>
<details><summary>Our interpretation of the passages</summary>{scripture}</details>
<button class="trace-link" data-trace="{slug}">Trace the evidence</button>
<a href="timeline.html#map-{slug}">Teaching map</a> · <a href="{slug}.html">Full answer and objections</a> · <a href="sources.html?page=topic-{slug}">All sources</a></div>
</section>''')
    return f'''<section id="compare"><h1>Compare churches</h1>
<div class="checks" id="change" hidden><a id="other-church" href="traditions.html?pair=1">Compare two churches</a>
<a id="guided-pair" href="index.html?lesson=trinity">Go one question at a time</a>
<a id="church-map" href="explore.html">Find my church</a>
<a id="other-topic" href="traditions.html">All teachings</a>
<a id="all-churches" href="traditions.html">All six churches</a></div>
<div id="pair-picker" hidden><div class="choices" id="choose-church">{options}
<a id="choose-example" href="traditions.html?pair=independent"><span>Non-denominational<small>Use your congregation’s own teaching</small></span></a></div>
<div class="checks"><a href="explore.html?church=independent#worksheet">Check my own congregation</a>
<a href="traditions.html">See all six traditions together</a></div></div>
{overview(subjects)}
<div id="comparison">{"".join(sections)}</div>
<div id="profiles">{"".join(profiles)}</div>
<p class="scope">These are examples from church documents. Local churches vary.
<a href="sources.html?page=traditions">All guide sources</a></p></section>'''


def finder():
    helps = [
        'All six churches read the Bible. The difference is who can give a binding answer when people disagree about a passage.',
        'Think of a newborn in a Christian family. Would you wait until the child chooses faith? Baptize because God gives grace now? Or baptize to mark the child’s place in a family covered by God’s promise?',
        'Communion is the meal Jesus gave his followers. All six remember his death. The question is whether the meal is chiefly a reminder, a way to share in Christ spiritually, or the giving of his body and blood.',
    ]
    steps = []
    for n, (title, _, options) in enumerate(questions):
        buttons = ''.join(f'<button type="button" data-answer="{k}">{escape(label)}</button>'
                          for k, (label, _) in options.items())
        steps.append(f'''<section class="visit-step" hidden>
<div class="tag">Find a church · {n+1} of {len(questions)}</div>
<h2 tabindex="-1">{escape(title)}</h2>
<div class="choices">{buttons}</div>
<details class="hint"><summary>I’m not sure. Explain the choices.</summary><p>{helps[n]}</p>
<button type="button" data-answer="skip">Skip this question</button></details>
</section>''')
    cards = []
    for key, c in churches.items():
        points = ''.join(f'<li data-position="{v}"><a href="traditions.html?left={key}&amp;topic={slug}">{topic}</a>: {options[v][1]}</li>'
                         for v, (_, topic, options), slug in zip(c['answers'], questions, ('scripture','infants','communion')))
        cards.append(f'''<template id="visit-{key}" data-name="{c["name"]}" data-compare="{c["compare"]}">
<h2>Visit {escape(c["visit"])}</h2>
<ul class="reasons">{points}</ul>
{maps(key)}{argument(key)}
<p class="contrast">{escape(c["difference"])}</p></template>''')
    return ''.join(steps) + ''.join(cards) + '''
<section id="result" hidden><div class="tag" id="verdict" tabindex="-1"></div>
<div id="alternatives"></div><div id="pick" aria-live="polite"></div>
<details class="how"><summary>How was this chosen?</summary>
<p>Each answer counts once. Some churches share more than one of these beliefs. We match the emphasis of six specific church statements and flag differences. Skips don’t count. A match helps choose a visit; it cannot tell you which claims are true.</p>
<p>All six confess Jesus as God. Individual congregations vary. Check the local church’s beliefs and service time before you go. Ask about Communion before participating.</p></details>
<div class="guide-links"><button class="go-back" type="button">Change answers</button>
<a href="journey.html">My Journey</a>
<button type="button" data-begin>Start over</button></div></section>'''
