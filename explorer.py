"""Small interactive views over the same records as the comparison chart."""
from html import escape
import visits


# Explain the point of disagreement before introducing church documents.
story = {
    'trinity': 'Catholic, Orthodox, Lutheran, Reformed, Anglican and Baptist churches all confess Jesus as God the Son. Why do they disagree about baptism, Communion and prayer? Start with how they settle a disagreement.',
    'scripture': 'All six use the Bible. Catholics also look to the pope and bishops to interpret what the apostles handed down. Orthodox Christians look to the Church’s shared tradition and councils. The Protestant churches here say Scripture can correct any council.',
    'papacy': 'Catholics believe Peter’s responsibility to lead the whole Church continues in the bishops of Rome. Orthodox Christians distinguish honor from authority over every church. Protestants here also reject a universal bishop.',
    'salvation': 'Can we earn God’s forgiveness? All six say no. Catholics include inner renewal in being made right with God. Lutherans and other Protestants distinguish God declaring us right through faith from the changed life that follows.',
    'baptism': 'Think of someone who comes to faith and is baptized. Some churches say God gives new life through baptism. Others see a sign of God’s promise or a public response to faith already received.',
    'infants': 'A baby cannot yet profess faith. Churches that baptize infants point to God’s promise to families. Baptists wait until the person can say they believe in Jesus.',
    'communion': 'Christians share bread and a cup to remember Jesus. They disagree about how he is present: do we receive his body and blood, share in him spiritually, or eat symbols that recall his death?',
    'confession': 'All six teach that God forgives sins. They differ on whether a priest must hear certain sins, whether private confession is offered as help, or whether believers go directly to God and those they hurt.',
    'perseverance': 'What if someone who once believed later walks away? Some churches say grace can be lost. Others say God will bring every true believer through to the end. Both must explain the Bible’s promises and its warnings.',
    'canon': 'These two books tell of Jewish faith under persecution. Catholics and Orthodox Christians accept both as Scripture. The Protestant examples here distinguish them from books that can settle doctrine. That matters because one describes prayer for the dead.',
    'departed': 'Catholics and Orthodox Christians pray for people who have died. Some Protestants also allow such prayers. Others pray for the grieving family but not for the person who died.',
    'purgatory': 'Catholics call the final cleansing of people already saved “purgatory.” Orthodox Christians also pray for the dead without accepting the Catholic explanation. Some Protestants believe God completes our holiness at death.',
    'saints': 'Here the direction changes. Instead of praying for someone who died, you ask that person to pray for you. Catholics and Orthodox Christians see this as asking a fellow Christian for help. Many Protestants question whether Scripture invites that request.',
    'mary': 'All six affirm that Jesus was born of the Virgin Mary. Calling her “Mother of God” describes who her son is. Whether Mary was taken bodily into heaven is a separate question.',
}


def local_questions(example):
    questions = {s: entry['ask'] for s, entry in example.items()}
    questions.update(
        infants='Do you baptize babies, or wait until a person can express faith? Why?',
        confession='When someone sins, whom should they tell? Who can assure them of forgiveness?',
        perseverance='If a believer walks away from Christ, can they lose salvation?',
        departed='At a funeral, do you pray for the person who died, for the family, or both?',
        purgatory='When does God finish making a believer holy? Is there a cleansing after death?',
        saints='Do you ask Christians in heaven to pray for you? Why or why not?',
        mary='What do you teach about Mary beyond the birth of Jesus? Which beliefs are required?')
    assert questions.keys() == story.keys()
    return questions


def case_link(slug):
    if slug in ('trinity', 'jesus', 'christianity', 'resurrection'):
        return '<a class="case-link" href="witnesses.html">Trace the reports about Jesus</a>'
    if slug in ('churches', 'scripture', 'papacy', 'succession'):
        return '<a class="case-link" href="authority.html">Test six claims to authority</a>'
    if slug == 'canon':
        return '<a class="case-link" href="exclusion-study.html#what-printers-actually-did">Compare six printed Bibles</a>'
    return ''


def preview(subjects, observations):
    assert story.keys() == subjects.keys()
    options = ''.join(f'<option value="{s}">{escape(subjects[s][0])}</option>' for s in story)
    return f'''<section class="sampler" aria-label="Guided church comparison">
<div class="story-tools"><span class="tag">Church beliefs · 1 of {len(story)}</span>
<label class="jump">Jump to<select id="sample" aria-label="Jump to a question">{options}</select></label></div>
<div class="story-progress" aria-hidden="true"></div>
<div class="mast"><div><h1 tabindex="-1">What do Christians agree on?</h1>
<p class="story-intro">{escape(story['trinity'])}</p>
<div class="story-verse">{observations['trinity']}</div></div><img src="hill.svg" alt=""></div>
<div class="story-content">
<div class="sample-answers"></div>
<p class="ask-both" hidden></p>
<div data-perspective hidden></div>
</div>
<div class="story-controls"><button class="previous" hidden>Previous</button>
<button class="primary onward" hidden></button></div>
<details class="story-sources"><summary>Church sources and history</summary>
<div class="story-evidence"></div>
<div class="map-links"><a class="open-map">Map this teaching</a>
<span class="related-case"></span>
<a href="journey.html#my-church">Set my church</a></div></details>
<details class="story-check"><summary>Our reading and the strongest objection</summary><div></div></details>
<div class="entry-links"><a class="choose-pair" href="traditions.html?pair=1">Choose two churches</a>
<a id="resume" href="journey.html" hidden>Continue my journey</a></div>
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
         'Who can correct your leaders? What authority, if any, does the pope have here?'),
        ('baptism', 'Public testimony of faith', 'church', 'The Church', 'A believer is immersed to testify to faith in Jesus and union with him.',
         'Does baptism give new life or testify to faith already received? Would you baptize a baby?'),
        ('communion', 'Symbols and real fellowship', 'church', 'The Church', 'Bread and cup represent Christ’s body and blood. Grace also affirms real fellowship with the risen Christ in this meal.',
         'Do you believe the bread and wine change? How is Christ present?'),
        ('canon', 'Likely no · 66 books', 'holyscriptures', 'The Holy Scriptures', 'Grace gives the count, not a book list. The usual 66-book Protestant Bible excludes both. Ask the church to confirm its list.',
         'Which books do you accept as Scripture, and why?'),
        ('salvation', 'Declared right by faith alone', 'salvation', 'Justification and Sanctification', 'God declares believers righteous through faith alone. Growth in holiness follows.',
         'Is a changed life part of being made right with God, or does it follow?'),
    ]
    return {slug: dict(answer=answer, position=f'{note} <a href="{statement}#{anchor}">Grace: {section}</a>', ask=ask)
            for slug, answer, anchor, section, note, ask in examples}


def independent(example, observations):
    labels = {slug: label for slug, label, _ in visits.readings()}
    rows = []
    for slug in story:
        if slug not in example:
            continue
        entry = example[slug]
        rows.append(f'''<details data-example="{slug}">
<summary class="line"><span>{escape(labels[slug])}</span><b></b><b>{entry['answer']}</b></summary>
<div class="sources-pair"><p></p>
<p>{entry['position']}</p></div>
{observations[slug]}
<p><strong>Ask locally:</strong> {entry['ask']}</p>
<button class="trace-link" data-trace="{slug}" data-stage="1">Test against Scripture</button>
<a href="{slug}.html">Read the full question</a></details>''')
    options = ''.join(f'<option value="{k}">{v}</option>' for k, v in visits.labels.items())
    return f'''<h2 tabindex="-1">Non-denominational churches</h2>
<p>“Non-denominational” means a church doesn’t belong to a denomination. Two churches with that label can teach different things. Start with your congregation’s own statement of faith.</p>
<div class="pair-tools"><a href="#worksheet">Check my own church</a><button data-mine="independent">Set as my church</button></div>
<details id="example"><summary>Compare a real example</summary>
<p class="fine"><a href="https://www.gracechurch.org/about">Grace Community Church in California</a> is one non-denominational congregation. Its answers apply to Grace alone.</p>
<div class="pair-tools"><label>Compare Grace with <select id="against"><option value="">Choose a church</option>{options}</select></label>
<a id="local-guide" hidden>Go one question at a time</a></div>
<div class="local-pair" hidden><div class="line column-names"><span>Select a teaching</span><strong></strong><strong>Grace Community</strong></div>
{''.join(rows)}</div>
<a class="case-link" id="local-verdict" hidden href="conclusions.html#local-choice">Our assessment of Catholic and independent churches</a></details>'''


def explorer(render, example, observations):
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
<section data-profile="independent" hidden>{independent(example, observations)}
<details id="affiliation" class="roots"><summary>Where does my church fit?</summary>
<p><a href="https://www.pewresearch.org/religion/2025/02/26/religious-landscape-study-religious-identity/#a-detailed-look-at-the-size-of-protestant-denominations">Pew’s US survey, “Largest Protestant denominational families”</a> groups many independent Christians with Protestants. That describes a family, not your congregation’s history. Check its founding story and current statement of faith.</p></details>
<h3 id="worksheet" tabindex="-1">What does your church teach?</h3>
<p>Use its “What we believe” page. Leave anything you can’t verify blank.</p>
<a id="see-overlap" hidden href="#overlap"></a>
<div id="local-check"></div><div id="overlap" tabindex="-1" role="status"></div>
<button id="clear-check" class="trace-link">Start over</button>
<a href="#profiles-map">Back to the top</a></section></section>'''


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
<p><strong>The Catholic case:</strong> A parish can appeal beyond its own pastor to a public body of teaching and to bishops who claim continuity with the apostles. If that authority can settle disputed teachings for the whole Church, we would give the parish priority. Ask how the Church distinguishes apostolic teaching from later custom.</p>
<div class="checks"><a href="index.html?lesson=trinity&amp;view=local">Compare a documented example</a>
<a href="authority.html#roman-catholic">Test the Catholic case</a>
<a href="timeline.html#map-communion">Weigh Communion</a></div></details>
<h2>Test a church’s strongest case</h2>{rows}
<div class="checks"><a href="index.html?start=evidence">Choose a visit by topic</a><a href="index.html?start=visit">Match my own beliefs</a></div></section>'''
