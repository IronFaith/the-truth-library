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
    ('When churches disagree, who has the final say?', 'Authority', {
        'pope': ('The pope together with the bishops', 'The pope and bishops have a binding teaching role.'),
        'council': ('Bishops in council, without a pope over them', 'Bishops discern together within the Church’s tradition.'),
        'scripture': ('Scripture alone is the final test, even of councils', 'Scripture is the final test of church teaching.'),
    }),
    ('Who should be baptized, and why?', 'Baptism', {
        'profession': ('People who can say for themselves that they believe', 'Baptism follows a personal profession of faith.'),
        'grace': ('Even babies, because God gives grace in baptism', 'God offers grace in baptism, including to infants.'),
        'covenant': ('Believers and their children, as a sign of God’s promise', 'Baptism marks God’s promise to believers and their children.'),
    }),
    ('What happens at Communion?', 'Communion', {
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


def quick_list():
    return '''<section class="shortlist"><div class="head"><h2>Already have a church in mind?</h2>
<a href="traditions.html">Compare all six</a></div><div class="church-links">''' + ''.join(
        f'<a href="traditions.html?left={key}">{c["name"]}</a>' for key, c in churches.items()) + '</div></section>'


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


def compare(body, subjects):
    """Use the same comparison and its citations for direct links and recommendations."""
    options = ''.join(f'<option value="{key}">{c["name"]}</option>' for key, c in churches.items())
    profiles = []
    for key, c in churches.items():
        heading = body.find(id=key)
        explanation, challenge = heading.find_next_siblings('p', limit=2)
        profiles.append(f'''<div id="{key}" class="profile">
<strong>{c["name"]}</strong><p>Visit if {escape(c["reason"][0].lower() + c["reason"][1:])}</p>
<details><summary>Reasons, sources and a question to ask</summary>{explanation}{challenge}
<p><strong>Ask:</strong> {escape(c["ask"])}</p>{maps(key, 'Find nearby')}</details></div>''')
    topics, sections = [], []
    for slug, (title, scripture, history, positions) in subjects.items():
        topics.append(f'<option value="{slug}">{escape(title)}</option>')
        rows = ''.join(f'<div data-church="{key}"><strong>{churches[key]["name"]}</strong><div>{text}</div></div>'
                       for key, text in positions.items())
        sections.append(f'''<section class="teaching" id="topic-{slug}">
<h2>{escape(title)}</h2><div class="positions">{rows}</div>
<div class="evidence-note">{scripture}
<details><summary>Where did this teaching come from?</summary>{history}</details>
<a href="{slug}.html">Case and objections</a> · <a href="sources.html?page=topic-{slug}">All sources</a></div>
</section>''')
    return f'''<section id="compare"><h1>Church guide</h1>
<p>Compare church statements, one teaching at a time. Local churches vary.</p>
<div class="picker" hidden>
<label>Church<select id="left"><option value="">All six churches</option>{options}</select></label>
<label>Compare with<select id="right"><option value="">None</option>{options}</select></label>
<label>Teaching<select id="topic">{"".join(topics)}</select></label></div>
<details id="overview" hidden><summary></summary><div></div></details>
<div id="comparison" aria-live="polite">{"".join(sections)}</div>
<div class="turn" hidden><button id="prev">Previous</button><span></span><button id="forward">Next teaching</button></div>
<div id="profiles"><h2>Why visit?</h2>{"".join(profiles)}</div>
<p class="scope">All six affirm Jesus is God. A document’s silence is not rejection.
<a href="sources.html?page=traditions">All guide sources</a></p></section>'''


def finder():
    helps = [
        'All six churches read the Bible. Imagine two teachers read the same verse and disagree. Would you look for a ruling from Rome, agreement across bishops, or a biblical argument that could overturn either?',
        'Think of a newborn in a Christian family. Would you wait until the child chooses faith? Baptize because God gives grace now? Or baptize to mark the child’s place in a family covered by God’s promise?',
        'Communion is the meal Jesus gave his followers. All six remember his death. The question is whether the meal is chiefly a reminder, a way to share in Christ spiritually, or the giving of his body and blood.',
    ]
    steps = []
    for n, (title, _, options) in enumerate(questions):
        buttons = ''.join(f'<button type="button" data-answer="{k}">{escape(label)}</button>'
                          for k, (label, _) in options.items())
        steps.append(f'''<section class="visit-step" hidden>
<div class="tag">Choosing a church · {n+1} of {len(questions)}</div>
<h2 tabindex="-1">{escape(title)}</h2><details class="hint"><summary>What does this mean?</summary><p>{helps[n]}</p></details>
<div class="choices">{buttons}<button type="button" data-answer="skip">I’m not sure</button></div>
<button class="go-back" type="button">Back</button></section>''')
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
<a href="index.html">Start over</a></div></section>'''
