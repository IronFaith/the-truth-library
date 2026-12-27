"""Small interactive views over the same records as the comparison chart."""
from html import escape
import visits


# Reading order, not a visitor's answers. Each question leads into the next.
story = {
    'trinity': 'Is Jesus God?',
    'scripture': 'Is Scripture alone the final test?',
    'papacy': 'Does the pope lead every church?',
    'canon': 'Are 1 and 2 Maccabees Scripture?',
    'departed': 'Can we pray for the dead?',
    'purgatory': 'Does this church teach Catholic purgatory?',
    'saints': 'Can we ask saints to pray?',
    'mary': 'Why does Mary matter?',
    'salvation': 'How does God make us right?',
    'baptism': 'What does baptism do?',
    'infants': 'Does this church baptize babies?',
    'communion': 'What happens at Communion?',
    'confession': 'Who hears confession?',
    'perseverance': 'Can faith be lost?',
}


def case_link(slug):
    if slug in ('trinity', 'jesus', 'christianity', 'resurrection'):
        return '<a class="case-link" href="witnesses.html">Trace the reports about Jesus</a>'
    if slug in ('churches', 'scripture', 'papacy', 'succession'):
        return '<a class="case-link" href="authority.html">Test six claims to authority</a>'
    if slug == 'canon':
        return '<a class="case-link" href="exclusion-study.html#what-printers-actually-did">Compare six printed Bibles</a>'
    return ''


def preview(subjects):
    assert story.keys() == subjects.keys()
    options = ''.join(f'<option value="{s}">{escape(name)}</option>' for s, name in story.items())
    return f'''<section class="sampler" aria-label="Guided church comparison">
<div class="story-tools">
<div role="group" aria-label="Who to compare">
<button aria-pressed="true">Six traditions</button>
<button aria-pressed="false">Catholic vs. non-denominational</button></div>
<label class="jump">Jump to a question<select id="sample" aria-label="Jump to a question">{options}</select></label></div>
<div class="story-progress" aria-hidden="true"></div>
<div class="story-content" aria-live="polite" aria-atomic="true">
<div class="story-title"><span class="tag"></span><h2 tabindex="-1"></h2><output for="sample"></output></div>
<div class="sample-answers"></div>
<div data-perspective hidden></div>
<div class="story-evidence"></div></div>
<div class="map-links"><a class="open-map">Map this teaching</a>
<span class="related-case"></span>
<a href="journey.html#my-church">Set my church</a></div>
<div class="story-footer"><div class="story-controls"><button class="previous">Previous</button>
<button class="primary onward"></button></div>
<details class="story-check"><summary>What’s the strongest objection?</summary><div></div></details></div>
<noscript><a href="traditions.html">Read the six-church comparison</a></noscript></section>'''


def trace_dialog():
    return '''<dialog id="trace" aria-labelledby="trace-title">
<div class="trace-heading"><div><div class="tag">Follow the evidence</div><h2 id="trace-title"></h2></div>
<button class="dismiss" aria-label="Close evidence">Close</button></div>
<div class="trail" role="group" aria-label="Evidence steps">
<button>Churches</button><button>Scripture</button><button>History</button><button>Verdict</button></div>
<div id="trace-view" tabindex="-1" aria-live="polite"></div>
<div class="trace-end"><a>Full question</a><button class="primary"></button></div></dialog>'''


def local_example():
    """One congregation's published teaching, never a seventh denominational vote."""
    statement = 'https://www.gracechurch.org/about/doctrinal-statement/'
    examples = [
        ('trinity', 'Yes', 'god', 'God the Son', 'Jesus is eternal God, equal with the Father.',
         'What do you mean when you call Jesus the Son of God?'),
        ('scripture', 'Yes', 'holyscriptures', 'The Holy Scriptures', 'The Bible is the only rule of faith and practice that cannot err.',
         'When Christians interpret a verse differently, who can settle the question?'),
        ('papacy', 'No', 'church', 'The Church', 'Local elders lead under Christ. No outside hierarchy governs the congregation.',
         'To whom are your leaders accountable?'),
        ('baptism', 'Public testimony of faith', 'church', 'The Church', 'A believer is immersed to testify to faith in Jesus and union with him.',
         'Does baptism give new life or testify to faith already received? Would you baptize a baby?'),
        ('communion', 'Symbols and real fellowship', 'church', 'The Church', 'Bread and cup represent Christ’s body and blood. Grace also affirms real fellowship with the risen Christ in this meal.',
         'Do you believe the bread and wine change? How is Christ present?'),
        ('canon', 'Likely no · 66 books', 'holyscriptures', 'The Holy Scriptures', 'Grace gives the count, not a book list. The usual 66-book Protestant Bible excludes both. Ask the church to confirm its list.',
         'Which books do you accept as Scripture, and why?'),
        ('salvation', 'Declared right by faith alone', 'salvation', 'Justification and Sanctification', 'God declares believers righteous through faith alone. Growth in holiness follows. Neither side says people earn God’s initial gift.',
         'Is inner renewal part of being made right with God, or does it follow?'),
    ]
    return {slug: dict(answer=answer, position=f'{note} <a href="{statement}#{anchor}">Grace: {section}</a>', ask=ask)
            for slug, answer, anchor, section, note, ask in examples}


def independent(subjects, example, observations):
    answers = {slug: (label, values) for slug, label, values in visits.readings()}
    rows = []
    for slug, entry in example.items():
        label, values = answers[slug]
        rows.append(f'''<details data-example="{slug}">
<summary class="line"><span>{escape(label)}</span><b>{escape(values['roman-catholic'])}</b><b>{entry['answer']}</b></summary>
<div class="sources-pair"><p>{subjects[slug][3]['roman-catholic']}</p>
<p>{entry['position']}</p></div>
{observations[slug]}
<p><strong>Ask locally:</strong> {entry['ask']}</p>
<button class="trace-link" data-trace="{slug}" data-focus="roman-catholic" data-stage="1">Test against Scripture</button>
<a href="{slug}.html">Read the full question</a></details>''')
    options = ''.join(f'<option value="{k}">{v}</option>' for k, v in visits.labels.items())
    return f'''<h2 tabindex="-1">Catholic vs. non-denominational</h2>
<p><span id="catholic-note"><strong>Catholics</strong> look to Scripture and apostolic Tradition, interpreted by the Church’s teaching office. </span><strong>Non-denominational</strong> describes affiliation. Each congregation can have its own statement of faith.</p>
<p class="fine">Here’s one real example: <a href="https://www.gracechurch.org/about">Grace Community Church in California</a>, founded as a non-denominational church. Both sides below affirm that Jesus is God.</p>
<div class="pair-tools"><label>Compare <select id="against">{options}</select> with Grace</label>
<button data-mine="independent">Set as my church</button>
<a href="#worksheet">Check my own church</a></div>
<div class="local-pair"><div class="line column-names"><span>Select a teaching</span><strong>Catholic</strong><strong>Grace Community</strong></div>
{''.join(rows)}</div>
<a class="case-link" id="local-verdict" href="conclusions.html#local-choice">Which would we investigate first, and why?</a>'''


def explorer(render, subjects, example, observations):
    # Dated documents illustrate each family. They are not dates of origin.
    roots = {
        'roman-catholic': ('Western Christianity', 'Rome and the bishops', 'The early church at Rome carried special weight in [Irenaeus III.3.2][irenaeus]. [Vatican I, chapters 3–4][vatican1] defined universal papal jurisdiction in 1870. Whether the first implies the second is disputed.'),
        'eastern-orthodox': ('Eastern Christianity', 'Councils and tradition', 'Ancient Eastern churches received the faith through worship and [councils][councils]. The [Synod of Jerusalem in 1672][jerusalem] gives a later Orthodox response to Reformed claims.'),
        'lutheran': ('Reformation in Germany', 'The Augsburg Confession', 'In 1530 the reformers presented the Augsburg Confession. Compare [article IV on faith][ac4] and [article X on Communion][ac10]. Their reform retained a strong view of Christ’s presence.'),
        'reformed': ('Reformed Protestantism', 'Presbyterian churches', 'The Reformed movement took several forms. The seventeenth-century [Westminster Confession, I and XXVIII][wcf] connects biblical authority and covenant baptism in the Presbyterian example here.'),
        'anglican': ('English Reformation', 'The Church of England', 'The [Articles of Religion, VI and XX][anglican] place limits on church authority while retaining a role for the Church in disputes. Anglican practice today is diverse.'),
        'baptist': ('English-speaking Protestantism', 'Believers’ churches', 'Compare the [1689 London confession, chapter 1][baptist-books] with a modern American example, the [Baptist Faith and Message, VI–VII][baptist]. The modern statement links local membership and baptism after belief.'),
    }
    assert roots.keys() == visits.churches.keys()
    art = visits.buildings()
    def branch(key):
        name = visits.labels[key]
        return f'<a href="explore.html?church={key}">{name}</a>'

    protestant = ''.join(branch(key) for key in list(roots)[2:])
    cards = []
    for key, (origin, milestone, note) in roots.items():
        c = visits.churches[key]
        path = f'Christianity / {"Protestant / " if key not in ("roman-catholic", "eastern-orthodox") else ""}{origin}'
        answers = ''.join(f'''<button data-trace="{s}" data-focus="{key}"><span>{escape(label)}</span>
<b>{escape(values[key])}</b></button>''' for s, label, values in visits.readings())
        cards.append(f'''<section data-profile="{key}" hidden>
<div class="tag">{path}</div><h2 tabindex="-1">{c["name"]}</h2>
<button data-mine="{key}">Set as my church</button>
<details class="roots"><summary>{milestone} · Explore the history</summary>{render(note)}</details>
<a class="case-link" href="authority.html#{key}">Who can correct this church?</a>
<a class="compare-local" href="explore.html?church=independent&amp;with={key}">Compare with a non-denominational church</a>
<p>Select a teaching to follow the evidence. These answers represent the documents cited.</p>
<div class="beliefs">{answers}</div><div class="checks">
<button class="save-church" data-save="{key}">Save for a visit</button>
<a href="traditions.html?left={key}&amp;pair=1">Compare with another church</a>
<a href="traditions.html#{key}">Why visit?</a></div></section>''')
    return f'''<section class="atlas" id="atlas"><h1>Find my church</h1>
<div id="branches"><div class="section-links"><a href="index.html?start=identify">Identify by service</a>
<a href="timeline.html">Explore church history</a>
<a href="index.html?start=find">Plan a visit</a></div>
<p>Pick a family to explore its beliefs. The branches show broad groupings, not a complete history of church splits.</p>
<div class="tree branch-map"><b>Christianity</b>
<div>{art[0]}{branch('roman-catholic')}</div><div>{art[1]}{branch('eastern-orthodox')}</div>
<div>{art[2]}<b>Protestant</b></div></div>
<div class="twigs">{protestant}<a href="explore.html?church=independent">Non-denominational</a></div>
<div class="checks"><a href="traditions.html">Compare all six traditions</a></div>
<p class="fine">Reformed here means Presbyterian. Some Anglicans also identify as Catholic. Independent congregations vary.</p></div>
<div id="profiles-map" hidden><a href="explore.html">All families</a>
<select aria-label="Change church">{''.join(f'<option value="{k}">{c["name"]}</option>' for k, c in visits.churches.items())}
<option value="independent">Non-denominational</option></select></div>
{''.join(cards)}
<section data-profile="independent" hidden>{independent(subjects, example, observations)}
<details class="roots"><summary>Where does my church fit?</summary>
<p><a href="https://www.pewresearch.org/religion/2025/02/26/religious-landscape-study-religious-identity/#a-detailed-look-at-the-size-of-protestant-denominations">Pew’s US survey, “Largest Protestant denominational families”</a> groups many independent Christians with Protestants. That describes a family, not your congregation’s history. Check its founding story and current statement of faith.</p></details>
<h3 id="worksheet" tabindex="-1">What does your church teach?</h3>
<p>Use its “What we believe” page. Leave anything you can’t verify blank.</p>
<a id="see-overlap" hidden href="#overlap"></a>
<div id="local-check"></div><div id="overlap" tabindex="-1" role="status"></div>
<button id="clear-check" class="trace-link">Start over</button>
<a href="#profiles-map">Back to the comparison</a></section></section>'''


def history():
    witnesses = [
        ('Vaticanus', '4th century', (), '04086a'),
        ('Sinaiticus', '4th century', (1, 4), '04085a'),
        ('Alexandrinus', '5th century', (1, 2, 3, 4), '04080c'),
    ]
    buttons, panels = [], []
    for name, date, books, ref in witnesses:
        buttons.append(f'<button>{name}<small>{date}</small></button>')
        volumes = ''.join(f'''<div class="volume {"present" if i in books else ""}">
<b>{i}</b>Maccabees<small>{"Present" if i in books else "Absent"}</small></div>''' for i in range(1, 5))
        panels.append(f'''<section hidden><div class="shelf">{volumes}</div>
<p>Codex {name} · <a href="https://www.newadvent.org/cathen/{ref}.htm">Check the published description</a></p></section>''')
    return f'''<section class="atlas" id="history-lab"><div class="tag">Bible &amp; history · Maccabees</div>
<h1>What’s inside an ancient Bible?</h1>
<p>Switch between three surviving Greek manuscripts. Watch which books of Maccabees appear.</p>
<div class="witnesses">{''.join(buttons)}</div><div class="witness-view" aria-live="polite">{''.join(panels)}</div>
<div class="challenge"><h2>Does a book’s presence prove it was considered Scripture?</h2>
<div class="switches"><button>Yes</button><button>Not by itself</button><button>I’m unsure</button></div>
<p hidden role="status"></p></div>
<div class="checks"><button class="primary" data-trace="canon">Which churches accept both?</button>
<a href="exclusion-study.html#what-printers-actually-did">What happened when Bibles went into print?</a>
<a href="canon-study.html#dated-witnesses-what-each-can-establish">Investigate the witnesses</a></div>
<details class="roots"><summary>Manuscript, canon or translation?</summary>
<p>A manuscript is a handwritten copy. A canon is the list a community recognizes as Scripture. A translation renders a text in another language. Modern editors can consult many copies, so a church’s translation does not identify a single ancient manuscript.</p>
<p>The diagrams show reported surviving contents, not photographs or a reconstruction of missing pages. The linked descriptions are secondary sources.</p></details></section>'''


def conclusions(judgment):
    rows = ''.join(f'''<details class="roots"><summary>{c["name"]}</summary>
{visits.argument(key)}<a href="authority.html#{key}">Check its claim to authority</a></details>''' for key, c in visits.churches.items())
    return f'''<section class="atlas"><div class="tag">Our conclusions · Scripture as the final test</div>
<h1>Where does the evidence lead?</h1>{judgment}
<p>That recommendation weighs the disputed Catholic and Protestant claims below. It’s a first visit, not a verdict on every congregation.</p>
<div class="checks"><button class="trace-link" data-trace="purgatory">Purgatory</button>
<button class="trace-link" data-trace="saints">Saints</button><button class="trace-link" data-trace="communion">Communion</button>
<a href="index.html?start=catholic">Compare the arguments</a></div>
<details id="local-choice" class="roots"><summary>What if my choice is Catholic or non-denominational?</summary>
<p>We would investigate the independent congregation first if it teaches the gospel of grace, welcomes correction from Scripture and has accountable leaders. The label alone tells us none of that. Ask who can challenge the pastor and whether members must accept any teaching the church cannot defend from Scripture.</p>
<p>In <a href="https://www.biblegateway.com/passage/?search=Acts%2017%3A10-12&amp;version=ESV">Acts 17:10–12</a> the Bereans check preaching against Scripture. But <a href="https://www.biblegateway.com/passage/?search=2%20Thessalonians%202%3A15&amp;version=ESV">2 Thessalonians 2:15</a> also requires keeping oral apostolic teaching. An independent church must explain how it recognizes that teaching. A pastor accountable to nobody is a reason to reconsider that congregation.</p>
<div class="checks"><a href="explore.html?church=independent">Compare a documented example</a>
<a href="authority.html#roman-catholic">Test the Catholic case</a>
<a href="timeline.html#map-communion">Weigh Communion</a></div></details>
<h2>Test a church’s strongest case</h2>{rows}
<div class="checks"><a href="index.html?start=evidence">Choose a visit by topic</a><a href="index.html?start=visit">Match my own beliefs</a></div></section>'''
