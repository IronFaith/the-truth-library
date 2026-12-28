"""Small interactive views over the same records as the comparison chart."""
from html import escape
import visits
from reference import icon, directory, badge


# Explain the point of disagreement before introducing church documents.
story = {
    'trinity': 'Catholic, Orthodox, Lutheran, Reformed, Anglican and Baptist churches all confess Jesus as God the Son. Their differences begin with how they decide what Christians must believe.',
    'scripture': 'All six use the Bible. Catholics also look to the pope and bishops to interpret what the apostles handed down. Orthodox Christians look to the Church’s shared tradition and councils. The Protestant churches here say Scripture can correct any council.',
    'papacy': 'Catholics believe Peter’s responsibility to lead the whole Church continues in the bishops of Rome. Orthodox Christians distinguish honor from authority over every church. Protestants here also reject a universal bishop.',
    'salvation': 'All six say we cannot earn forgiveness. Catholics include inner renewal in being made right with God. Orthodox Christians stress faith working through love. Lutherans distinguish God declaring us right through faith from the changed life that follows.',
    'baptism': 'Catholics and Orthodox Christians teach that God gives new life in baptism. Lutherans say God offers grace. Reformed churches see a sign and seal of God’s promise, Anglicans a sign of new birth, and Baptists a public act of faith.',
    'infants': 'Five of these traditions baptize babies, pointing to God’s gift or his promise to families. Baptists wait until a person can profess faith in Jesus.',
    'communion': 'Catholics, Orthodox Christians and Lutherans say we receive Christ’s body and blood, though they explain it differently. Reformed and Anglican teaching stresses receiving Christ spiritually by faith. Baptists describe a symbolic meal remembering his death.',
    'confession': 'Catholics must confess mortal sins to a priest. Orthodox churches also expect confession. Lutheran and Anglican churches offer private confession. Reformed churches stress confessing to God and making peace with those harmed. Baptists have no such sacrament.',
    'perseverance': 'Catholic, Lutheran and Anglican teaching allows for losing grace. The Reformed and Southern Baptist statements say true believers will endure. Orthodox teaching addresses restoration after grave sin.',
    'canon': 'Catholics and Orthodox Christians accept both books as Scripture. The Protestant examples here do not use them to settle doctrine. Around AD 400, Augustine included both while Jerome distinguished reading them from accepting their authority.',
    'departed': 'Catholics and Orthodox Christians pray for the dead. Lutheran teaching allows it, and Anglican funeral prayers commend the deceased to God. The Reformed and Baptist confessions here reject it.',
    'purgatory': 'Catholics call the final cleansing of people already saved “purgatory.” Orthodox Christians also pray for the dead without accepting the Catholic explanation. Some Protestants believe God completes our holiness at death.',
    'saints': 'Asking a saint in heaven to pray for you differs from praying for someone who died. Catholics and Orthodox Christians see it as asking a fellow Christian for help. Many Protestants question whether Scripture invites that request.',
    'mary': 'All six affirm that Jesus was born of the Virgin Mary. Calling her “Mother of God” describes who her son is. Catholics and Orthodox Christians also celebrate her bodily glorification. The Protestant statements here do not require that belief.',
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
    labels = dict(trinity='Jesus', scripture='Authority', papacy='The pope', salvation='Salvation',
                  baptism='Baptism', infants='Infant baptism', communion='Communion', confession='Confession',
                  perseverance='Losing faith', canon='Maccabees', departed='Prayer for the dead',
                  purgatory='Purgatory', saints='Saints', mary='Mary')
    links, lessons = [], []
    for slug, text in story.items():
        links.append(f'<a href="#belief-{slug}" aria-controls="belief-{slug}">{labels[slug]}</a>')
        title = 'What do Christians agree on?' if slug == 'trinity' else subjects[slug][0]
        lessons.append(f'''<section id="belief-{slug}" data-lesson="{slug}">
<h2>{icon(slug)}<span>{escape(title)}</span></h2><div class="lesson-answer"><p>{escape(text)}</p></div>
{observations[slug]}<div class="witness-note">{subjects[slug][2]}</div><div data-perspective="{slug}" hidden></div>
<div class="lesson-links"><button data-trace="{slug}">Church sources</button>
<a href="explore.html?topic={slug}">Family tree</a><a href="timeline.html#map-{slug}">Timeline</a><a href="{slug}.html">Full answer</a></div></section>''')
    return f'''<section class="sampler">
<div class="mast"><div><h1 tabindex="-1">Why do churches disagree?</h1>
<p>Understand what your church believes, where those beliefs came from, and whether Scripture supports them.</p></div><img src="hill.svg" alt=""></div>
{directory()}
<a id="resume" href="journey.html" hidden>Continue my journey</a>
<div class="reference-layout"><aside class="reference-index" id="sample" aria-label="Beliefs">
<strong class="tag">Beliefs</strong><div class="subject-links">{''.join(links)}
<a href="#all-beliefs" id="all-beliefs">Read all</a></div></aside>
<div class="lesson-list">{''.join(lessons)}
<div class="section-links"><a class="choose-pair" href="traditions.html?pair=1">Compare two churches</a>
<a class="finish" href="index.html?start=find">Plan a visit</a></div></div></div></section>'''


def trace_dialog():
    return '''<dialog id="trace" aria-labelledby="trace-title">
<div class="trace-heading"><div><div class="tag">Follow the evidence</div><h2 id="trace-title"></h2></div>
<button class="dismiss" aria-label="Close evidence">Close</button></div>
<div id="trace-view" tabindex="-1"></div></dialog>'''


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
<a id="local-guide" hidden>Read as a guide</a></div>
<div class="local-pair" hidden><div class="line column-names"><span>Teaching</span><strong></strong><strong>Grace Community</strong></div>
{''.join(rows)}</div>
<a class="case-link" id="local-verdict" hidden href="conclusions.html#local-choice">Our assessment of Catholic and independent churches</a></details>'''


def turning_points(render):
    events = [
        ('early', 'Early church', 'First centuries', 'What did the first churches share?',
         'Paul passed on a message about Jesus’ death, burial, resurrection and appearances in {1 Corinthians 15:1-22}. The churches also faced disputes. In {Acts 15:1-29}, apostles and elders met over whether Gentile converts had to keep the law of Moses.',
         'All six families claim continuity with these communities. Which teachings can we trace back to them?', 'corinth', 'trinity'),
        ('east-west', 'East and West', '1054', 'Why did East and West separate?',
         'Rome and Constantinople disagreed over authority and grew apart over centuries. In 1054 the censures targeted individuals, not two entire churches. See the [joint declaration §§2–4][declaration]. The Western addition to the creed about the [Holy Spirit](filioque.html) was another dispute.',
         'Does Peter’s role in {Matthew 16:13-20} imply authority for all bishops of Rome? Compare the shared decision in {Acts 15:1-29}.', 'east-west', 'papacy'),
        ('reformation', 'Reformation', '1500s', 'Why did Western Christians divide?',
         'Reformers challenged how the Western Church taught forgiveness and who could settle doctrine. [Augsburg IV][ac4] teaches justification through faith for Christ’s sake. [Trent VI, chapters 7–8][trent6] rejects earning initial grace but includes inner renewal in justification.',
         'In {Ephesians 2:1-10}, are good works the basis or the result of salvation? How does {James 2:14-26} challenge a faith without works?', 'augsburg', 'salvation'),
        ('branches', 'Protestant branches', '1500s–1600s', 'Why several Protestant families?',
         'These movements overlapped. Lutherans retained [infant baptism][ac9]. The Reformed [Westminster XXVIII][wcf] treated baptism as a covenant sign. The English [Articles XXVII and XXXVII][anglican] retained infant baptism while rejecting Roman jurisdiction. The [1689 Baptist confession, XXIX.2][baptist-water] required a profession of faith first.',
         'How does the convert in {Acts 8:26-39} compare with the promise to children in {Acts 2:37-42}? See the [Baptist statement, VII][baptist] for a modern example.', 'london', 'infants'),
    ]
    links, panels = {}, []
    for key, name, date, title, account, prompt, scene, topic in events:
        links[key] = f'<a data-era-link="{key}" href="explore.html?era={key}" aria-controls="era-{key}">{name} <small>{date}</small></a>'
        panels.append(f'''<section id="era-{key}" data-moment="{key}" hidden>
{badge('Historical')} <small>{date}</small><h2>{icon(topic)}{title}</h2>{render(account)}{render(prompt)}
<div class="lesson-links"><a href="timeline.html#{scene}">Dated evidence</a>
<a href="timeline.html#map-{topic}">Teaching map</a><a href="explore.html?topic={topic}">Compare on tree</a></div></section>''')
    return links, ''.join(panels)


def explorer(render, example, observations, subjects):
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
    # Memory cues, not exclusive beliefs. Each connects to the profile's opening example.
    cues = {'roman-catholic': 'Peter’s keys', 'eastern-orthodox': 'Councils', 'lutheran': 'Real presence',
            'reformed': 'Covenant', 'anglican': 'Common prayer', 'baptist': 'Believer’s baptism'}
    art = visits.buildings()
    eras, moments = turning_points(render)
    def branch(key, picture=''):
        name = visits.labels.get(key, 'Non-denominational')
        cue = f'<small>{cues[key]}</small>' if key in cues else ''
        return f'''<a data-branch="{key}" aria-controls="profile-{key}" href="explore.html?church={key}">
{picture}<span>{name}</span>{cue}<small class="branch-answer" hidden></small></a>'''

    protestant = ''.join(branch(key) for key in list(roots)[2:])
    cards = []
    readings = {s: (label, values) for s, label, values in visits.readings()}
    first = ('scripture', 'infants', 'baptism', 'communion', 'salvation', 'papacy')
    order = [*first, *(s for s in story if s not in first)]
    labels = {s: label for s, (label, _) in readings.items()}
    labels.update(scripture='Scripture alone is final', papacy='Pope over all churches', communion='Communion',
                  saints='May ask saints to pray', purgatory='Catholic purgatory', mary='Mary taken up bodily?')
    options = ''.join(f'<option value="{s}">{escape(labels[s])}</option>' for s in order)
    examples = dict(infants='Baptize babies?', scripture='Bible alone?', communion='Communion?')
    links = ''.join(f'<a href="explore.html?topic={s}">{icon(s)}{label}</a>' for s, label in examples.items())
    lenses = ''.join(f'''<section data-lens="{s}" hidden><h3>{icon(s)}{escape(subjects[s][0])}</h3>
<p class="overall">{escape(story[s])}</p><p class="specific" hidden></p>{observations[s]}
<div class="lesson-links"><button data-trace="{s}">Church sources</button>
<a href="{s}.html">Full answer</a><a href="explore.html" class="clear-topic">Clear topic</a></div></section>''' for s in order)
    for key, (origin, milestone, note) in roots.items():
        c = visits.churches[key]
        answers = ''.join(f'''<button data-tree-topic="{s}" aria-controls="tree-reading"><span>{icon(s)}{escape(labels[s])}</span>
<b>{escape(readings[s][1][key])}</b></button>''' for s in order)
        cards.append(f'''<section id="profile-{key}" data-profile="{key}" hidden>
<div class="tag">{origin}</div><div class="profile-title"><h2 tabindex="-1">{c["name"]}</h2>
<a href="traditions.html?left={key}&amp;pair=1">Compare</a></div>
<div class="profile-detail">
<p>{escape(c['case'])} <a href="{c['evidence']}.html">Test this reading</a></p>
<p class="fine">Select a teaching to compare it on the tree.</p><div class="beliefs">{answers}</div>
<div class="witness-note">{render(f'**{milestone}.** {note}')}</div>
</div><div class="checks">
<button data-mine="{key}">Set as my church</button>
<button class="save-church" data-save="{key}">Save for a visit</button>
<a href="authority.html#{key}">Who can correct this church?</a>
<a href="traditions.html#{key}">Why visit?</a></div></section>''')
    return f'''<section class="atlas" id="atlas"><h1>Church families</h1>
<div class="reference-layout"><div id="branches" role="navigation" aria-label="Church family tree">
<label class="tree-picker">Show on tree<select id="tree-topic"><option value="">Key differences</option>{options}</select></label>
<div class="origins"><a id="profiles-map" href="explore.html">Christianity</a>{eras['early']}</div>
<div class="branch-map">{eras['east-west']}
{branch('eastern-orthodox', art[1])}{eras['reformation']}{branch('roman-catholic', art[0])}
{eras['branches']}</div>
<div class="twigs">{protestant}</div>
{branch('independent')}</div>
<div class="profiles">{moments}
<section id="common"><div class="profile-detail"><h2 tabindex="-1">What they share</h2>
{render('All six traditions confess Jesus as God the Son. In {John 20:19-31}, Thomas addresses Jesus as his Lord and God.')}
<h3>Where do they differ?</h3><div class="tree-examples">{links}</div>
<p class="fine">Choose a date to explore a division. This is a simplified history of six families. Labels highlight shared or distinctive emphases. Reformed here means Presbyterian. Some Anglicans also identify as Catholic.</p></div></section>
<div id="tree-reading" hidden>{lenses}
<p class="fine">Matching colors group similar answers. Choose a church to read its source.</p></div>
{''.join(cards)}
<section data-profile="independent" id="profile-independent" hidden>{independent(example, observations)}
<details id="affiliation" class="roots"><summary>Where does my church fit?</summary>
<p><a href="https://www.pewresearch.org/religion/2025/02/26/religious-landscape-study-religious-identity/#a-detailed-look-at-the-size-of-protestant-denominations">Pew’s US survey, “Largest Protestant denominational families”</a> groups many independent Christians with Protestants. That describes a family, not your congregation’s history. Check its founding story and current statement of faith.</p></details>
<h3 id="worksheet" tabindex="-1">What does your church teach?</h3>
<p>Use its “What we believe” page. Leave anything you can’t verify blank. Select an answer again to clear it.</p>
<a id="see-overlap" hidden href="#overlap"></a>
<div id="local-check"></div><div id="overlap" tabindex="-1" role="status"></div>
<button id="clear-check" class="trace-link">Start over</button>
<a href="#profiles-map">Back to the tree</a></section>
<div class="section-links"><a href="index.html?start=identify">Not sure which church is yours?</a>
<a href="timeline.html">Church history</a><a href="index.html?start=find">Plan a visit</a></div>
</div></div></section>'''


def history():
    witnesses = [
        ('Vaticanus', '4th century', (), '04086a'),
        ('Sinaiticus', '4th century', (1, 4), '04085a'),
        ('Alexandrinus', '5th century', (1, 2, 3, 4), '04080c'),
    ]
    panels = []
    for name, date, books, ref in witnesses:
        volumes = ''.join(f'<td>{"Yes" if i in books else "No"}</td>' for i in range(1, 5))
        panels.append(f'''<tr><th scope="row"><a href="https://www.newadvent.org/cathen/{ref}.htm">{name}</a>
<small>{date}</small></th>{volumes}</tr>''')
    return f'''<section class="atlas" id="history-lab"><div class="tag">Bible &amp; history · Maccabees</div>
<h1>What’s inside an ancient Bible?</h1>
<p>Of these three surviving Greek manuscripts, only Alexandrinus contains both 1 and 2 Maccabees.</p>
<table class="witnesses"><caption>Which books of Maccabees appear?</caption>
<thead><tr><th scope="col">Manuscript</th>{''.join(f'<th scope="col">{i}</th>' for i in range(1, 5))}</tr></thead>
<tbody>{''.join(panels)}</tbody></table>
<div class="challenge"><h2>Does a book’s presence prove it was considered Scripture?</h2>
<p>No. Alexandrinus also contains writings attributed to Clement. Binding texts together doesn’t give them equal authority. Compare explicit lists and how churches used each book.</p></div>
<p>Catholic and Eastern Orthodox churches accept both 1 and 2 Maccabees as Scripture. The four Protestant traditions here do not.</p>
<div class="checks"><a href="traditions.html?topic=canon">Check the six church documents</a>
<a href="exclusion-study.html#what-printers-actually-did">What happened when Bibles went into print?</a>
<a href="canon-study.html#dated-witnesses-what-each-can-establish">Investigate the witnesses</a></div>
<h2>Manuscript, canon or translation?</h2>
<p>A manuscript is a handwritten copy. A canon is the list a community recognizes as Scripture. A translation renders a text in another language. Modern editors can consult many copies, so a church’s translation does not identify a single ancient manuscript.</p>
<p>The table shows reported surviving contents. The linked descriptions are secondary sources.</p></section>'''


def conclusions(judgment):
    rows = ''.join(f'''<details class="roots"><summary>{c["name"]}</summary>
{visits.argument(key)}<a href="authority.html#{key}">Check its claim to authority</a></details>''' for key, c in visits.churches.items())
    return f'''<section class="atlas study"><div class="tag">Our conclusions · Scripture as the final test</div>
<h1>Where does the evidence lead?</h1><div class="reader">
<section><h2 id="first-visit">Which church would we visit first?</h2>{judgment}
<p>This is a suggested first visit. Test the teaching of the congregation itself.</p>
<div class="checks"><button class="trace-link" data-trace="purgatory">Purgatory</button>
<button class="trace-link" data-trace="saints">Saints</button><button class="trace-link" data-trace="communion">Communion</button>
<a href="index.html?start=catholic">Compare the arguments</a></div></section>
<section><h2 id="local-choice">Catholic or non-denominational?</h2>
<p>We would investigate the independent congregation first if it teaches the gospel of grace, welcomes correction from Scripture and has accountable leaders. The label alone tells us none of that. Ask who can challenge the pastor and whether members must accept any teaching the church cannot defend from Scripture.</p>
<p>In <a href="https://www.biblegateway.com/passage/?search=Acts%2017%3A10-12&amp;version=ESV">Acts 17:10–12</a> the Bereans check preaching against Scripture. But <a href="https://www.biblegateway.com/passage/?search=2%20Thessalonians%202%3A15&amp;version=ESV">2 Thessalonians 2:15</a> also requires keeping oral apostolic teaching. An independent church must explain how it recognizes that teaching. A pastor accountable to nobody is a reason to reconsider that congregation.</p>
<p><strong>The Catholic case:</strong> A parish can appeal beyond its own pastor to a public body of teaching and to bishops who claim continuity with the apostles. If that authority can settle disputed teachings for the whole Church, we would give the parish priority. Ask how the Church distinguishes apostolic teaching from later custom.</p>
<div class="checks"><a href="index.html?lesson=trinity&amp;view=local">Compare a documented example</a>
<a href="authority.html#roman-catholic">Test the Catholic case</a>
<a href="timeline.html#map-communion">Weigh Communion</a></div></section>
<section><h2 id="strongest-case">Test a church’s strongest case</h2>{rows}</section></div>
<div class="section-links"><a href="index.html?start=evidence">Choose a visit by topic</a><a href="index.html?start=visit">Match my own beliefs</a></div></section>'''
