"""Editorial reading order. The answers choose a starting point, never a verdict."""
from html import escape
import visits


def timeline(slug):
    dates = {
        'canon': [('Around 400', 'Augustine includes both books. Jerome distinguishes reading them from using them to settle doctrine.'),
                  ('1545', 'Luther prints both in a separate section of his Bible.'),
                  ('1546', 'The Council of Trent lists both as Scripture.'),
                  ('1818–1828', 'A London edition skips the Apocrypha in its contents. A later American edition lists it. The British Bible Society’s 1826 funding rules did not bind every printer.')],
        'purgatory': [('Early 400s', 'Augustine supports aid for the dead but leaves a purifying fire open to inquiry.'),
                      ('1563', 'Trent reaffirms purgatory and prayers for the departed.')],
        'saints': [('Late 300s', 'Gregory of Nazianzus asks the deceased Basil for help through his prayers.'),
                   ('1530', 'The Augsburg Confession distinguishes remembering saints from calling on them.')],
        'trinity': [('Early Christianity', 'The Didache describes baptism in the name of Father, Son and Holy Spirit.'),
                    ('325', 'Nicaea confesses that the Son shares the Father’s divine nature.'),
                    ('381', 'The creed associated with Constantinople says more about the Holy Spirit.')],
    }
    if slug not in dates:
        return ''
    items = ''.join(f'<li><b>{year}</b>{text}</li>' for year, text in dates[slug])
    books = '''<div class="book-list"><strong>1 &amp; 2 Maccabees</strong>
<div><b>Scripture</b>Catholic and Orthodox</div>
<div><b>Read separately</b>Luther’s Bible and Anglican articles</div>
<div><b>Outside the canon</b>Westminster and 1689 Baptist confessions</div></div>
<a href="traditions.html?topic=canon">Check the six book lists and sources</a>''' if slug == 'canon' else ''
    return f'''<details class="argument"><summary>How did this develop?</summary>
<ol class="timeline">{items}</ol>{books}<a href="sources.html?page={slug}">Read the historical texts</a></details>'''


# Each row of the three-column index holds related questions. Keep the complete
# titles searchable and use the same article links in both reading densities.
question_rows = [
    (('christianity', 'Why Christianity?'), ('jesus', 'Is Jesus God?'), ('resurrection', 'Did Jesus rise?')),
    (('trinity', 'Why the Trinity?'), ('filioque', 'The Spirit’s origin?'), ('exclusivity', 'Only through Jesus?')),
    (('churches', 'Which church?'), ('scripture', 'Bible or tradition?'), ('canon', 'Maccabees in the Bible?')),
    (('papacy', 'Why a pope?'), ('succession', 'Who follows the apostles?'), ('ministry', 'Women as pastors?')),
    (('salvation', 'Faith or works?'), ('election', 'Does God choose us?'), ('perseverance', 'Can faith be lost?')),
    (('baptism', 'Does baptism save?'), ('infants', 'Baptize babies?'), ('communion', 'What is Communion?')),
    (('confession', 'Confess to a priest?'), ('purgatory', 'Is purgatory biblical?'), ('departed', 'Pray for the dead?')),
    (('mary', 'Why honor Mary?'), ('saints', 'Ask saints to pray?'), ('icons', 'Are icons idols?')),
    (('sabbath', 'Saturday or Sunday?'), ('gifts', 'Did gifts cease?'), ('return', 'Christ’s return: what next?')),
]


# One-line findings for the index. The full lead, qualifications and tests stay in each article.
findings = {
    'christianity': 'The earliest Christians staked their faith on Jesus rising from the dead.',
    'resurrection': 'We favor bodily resurrection. The early proclamation is clearer than every detail.',
    'churches': 'Start with who can settle a dispute about Scripture.',
    'jesus': 'Yes. Thomas addresses Jesus as God in John 20.',
    'trinity': 'The creeds put a biblical pattern into precise words.',
    'salvation': 'Paul rejects earning salvation; James rejects fruitless faith.',
    'scripture': 'The apostles taught orally and in writing. Who can speak for them now is disputed.',
    'papacy': 'Peter receives the keys. Passing his authority on to Rome is a further inference.',
    'succession': 'The New Testament calls for appointed leaders and faithful teaching.',
    'canon': 'Churches disagreed about these books long before the Reformation.',
    'baptism': 'Peter ties baptism to salvation through Christ’s resurrection, not washing alone.',
    'infants': 'Adult converts are clear examples. The household accounts do not name infants.',
    'communion': 'Paul describes both remembrance and participation in Christ.',
    'confession': 'Jesus gives a ministry of forgiveness without specifying a private list of sins.',
    'purgatory': 'The passages about fire and prayer do not clearly establish final cleansing.',
    'departed': '2 Maccabees commends it. Churches disagree about that book’s authority.',
    'saints': 'Prayer in heaven is clearer than an invitation to address departed saints.',
    'mary': 'Luke calls her blessed and the mother of the Lord. Her later life is less clear.',
    'icons': 'Scripture allows some sacred images but forbids worshipping them.',
    'election': 'God takes the initiative. Christians dispute how our response fits.',
    'perseverance': 'John promises protection; Hebrews warns against falling away.',
    'exclusivity': 'Salvation is through Christ. What people must have heard is less clear.',
    'filioque': 'Christians distinguish the Spirit’s eternal origin from being sent by Jesus.',
    'ministry': 'Women minister in Scripture. The scope of pastoral authority is disputed.',
    'gifts': 'Paul regulates gifts without giving an explicit end date.',
    'sabbath': 'Early Christians met on Sunday. Transferring every Sabbath rule is less clear.',
    'return': 'Resurrection and judgment are clearer than the exact order of events.',
}


def journey(titles):
    families = ''.join(f'<option value="{key}">{c["name"]}</option>' for key, c in visits.churches.items())
    readings = ''.join(f'''<li hidden data-reading="{s}"><a href="{s}.html">{escape(t)}</a>
<span></span><button aria-label="Remove {escape(t)}">Remove</button></li>''' for s, t in titles.items())
    options = ''.join(f'<button data-save="{key}">{c["name"]}</button>' for key, c in visits.churches.items())
    plans = ''.join(f'''<section hidden data-plan="{key}"><h3>{c["name"]}</h3>
<p>Ask: “{escape(c["ask"])}”</p><div class="checks">
<a href="traditions.html?left={key}">Review beliefs</a>{visits.maps(key, 'Find nearby')}</div></section>'''
                    for key, c in visits.churches.items())
    return f'''<section id="journey"><h1>My Journey</h1>
<p id="storage-note">Your reading and choices stay in this browser.</p>
<section id="continue"><h2>Your next step</h2><a id="continue-link" href="index.html">Read what churches believe</a></section>
<div class="home-choice"><label for="my-church">My church</label>
<select id="my-church" aria-describedby="church-help">
<option value="">No selection</option>{families}
<option value="independent">Non-denominational</option><option value="unsure">I’m not sure</option></select>
<span id="church-help">Optional. Highlight a tradition as you read. This doesn’t change the conclusions or suggest a visit.</span>
<a id="my-profile" hidden></a></div>
<div class="journey-stats"><a href="#reading-log">Questions <b></b></a><a href="#reading-log">Still unsure <b></b></a><a href="#visits">Saved churches <b></b></a></div>
<h2 id="reading-log">Questions I’ve explored</h2><p id="empty">Open a question to keep it here. Mark it “Still unsure” to revisit it first.</p>
<button id="unsure-only" class="trace-link" hidden aria-pressed="false">Show only “Still unsure”</button>
<ul id="readings">{readings}</ul><a href="topics.html">Browse all questions</a>
<h2 id="visits">Churches I’m considering</h2><p>Select the churches you want to visit.</p>
<div class="switches">{options}</div><a id="compare-saved" hidden>Compare these churches</a>
<div id="match" hidden><h2>My suggested visit</h2><p></p><ul></ul><a href="index.html?start=visit">Change answers</a></div>
<div id="plans">{plans}</div>
<div class="checks"><a href="index.html?start=visit">Match my beliefs</a><a href="index.html?start=evidence">Choose a visit by topic</a>
<a href="explore.html?church=independent#worksheet">Check a local congregation</a></div>
<details class="key"><summary>Clear saved progress</summary><p>This removes your reading, choices and visit suggestions in this browser.</p>
<button class="primary" id="forget">Clear my journey</button></details></section>'''


# Name, ordered readings, conclusion, optional follow-up.
paths = {
    'from-catholic': ('Testing Catholic claims', ['scripture', 'purgatory', 'saints'],
                      'We find stronger support for departed saints praying than for addressing them. Ask a priest how the practice reaches back to the apostles. Ask a Protestant pastor what would justify forbidding it.', 'authority'),
    'from-protestant': ('Taking Catholic claims seriously', ['papacy', 'canon', 'departed'],
                        'Peter has a special role, and 2 Maccabees commends prayer for the dead. Neither establishes a universal papacy or a final cleansing by itself. Ask your pastor why the early churches that received both books were mistaken.', 'authority'),
    'case': ('The case for Christianity', ['christianity', 'resurrection', 'jesus'],
             'John calls Jesus God. We favor resurrection as the explanation for the reports, but a sincere witness can be mistaken. Compare Paul’s own claim with the accounts of the tomb before deciding.',
             'witnesses'),
    'history': ('The historical evidence', ['resurrection', 'christianity', 'jesus'],
                'Paul reports seeing Jesus and names others. The early proclamation is better documented than the details of each encounter. Try explaining the appearances first without the tomb reports, then with them.',
                'witnesses'),
    'identity': ('Who Jesus is', ['jesus', 'trinity', 'resurrection'],
                 'John calls Jesus God while distinguishing him from the Father. Read Thomas’s confession in John 20 alongside the wounds he is shown. What would it take to trust the report as history?',
                 'christianity'),
    'god': ('Jesus and the Father', ['trinity', 'jesus', 'filioque'],
            'The texts distinguish Father, Son and Spirit while affirming one God. We favor the original creed’s wording about the Spirit. Ask an Eastern and a Western Christian whether being sent by the Son means proceeding eternally from him.',
            'churches'),
    'church': ('Choosing a church', ['churches', 'scripture', 'papacy'],
               'Scripture supports both testing teaching and having leaders who can settle disputes. Peter’s role is clear. A permanent right for Rome to decide for every church needs an additional argument. Compare how each tradition defends its authority.',
               'authority'),
    'grace': ('Grace, faith and baptism', ['salvation', 'baptism', 'infants'],
              'Salvation is a gift, and living faith bears fruit. Baptism is closely tied to faith. Ask a Lutheran and a Baptist how Peter’s promise to children in Acts 2 fits his call to repent.',
              'perseverance'),
    'prayer': ('Mary and the saints', ['mary', 'saints', 'departed'],
               'Scripture calls Mary blessed. We favor praying directly to God. Read 2 Maccabees 12 and 15 side by side: who asks for help, who prays and who receives the request?',
               'prayer-study'),
}


def evidence():
    # Put an argument and its strongest test together, with both visits in reach.
    pairs = [
        ('Baptism and Communion', 'lutheran', 'baptist', 'baptism',
         'Visit a Lutheran service first.',
         'Lutherans teach that Christ gives grace in baptism and his body and blood at Communion. That fits Peter’s words about baptism saving through Christ’s resurrection in {1 Peter 3:18-22} and Paul’s description of sharing in Christ’s blood in {1 Corinthians 10:14-22} better than symbols alone.',
         'Baptists point to a convert hearing the gospel before baptism in {Acts 8:26-39} and Jesus’ command to remember him in {1 Corinthians 11:23-32}. Peter doesn’t say to baptize infants.',
         'How does baptism relate to faith, especially for a baby?'),
        ('Who leads the Church?', 'eastern-orthodox', 'roman-catholic', 'papacy',
         'Visit an Orthodox Divine Liturgy first.',
         'If you want to follow the pattern of the earliest councils, start here. In {Acts 15:1-29}, Peter speaks, James gives his judgment and the leaders send a joint decision. That pattern is clearer than a permanent right for Rome to rule every church.',
         'Catholics point to Jesus giving Peter the keys in {Matthew 16:13-20}. A shared decision does not rule out one leader with a special responsibility.',
         'How do we know who inherits the apostles’ authority when bishops disagree?'),
        ('Can a believer fall away?', 'reformed', 'anglican', 'perseverance',
         'Visit a Presbyterian service first.',
         'If you’re asking whether Christ will keep his people, start with his promise in {John 10:27-30}. Presbyterians take “never perish” to mean that God will keep every true believer to the end.',
         'The historic Anglican articles allow for leaving grace and returning. {Hebrews 6:4-12} warns people who have shared in the Holy Spirit. Does that describe a final loss or a warning that helps prevent it?',
         'How do you preach both the promise and the warning without weakening either?'),
    ]
    options, cases = ['<option value="">Choose a question</option>'], []
    for label, first, second, topic, title, reason, test, ask in pairs:
        options.append(f'<option>{label}</option>')
        other = visits.churches[second]
        pair = f'traditions.html?left={first}&amp;right={second}&amp;topic='
        links = (f'<a href="{pair}baptism">Baptism</a><a href="{pair}communion">Communion</a>'
                 if topic == 'baptism' else f'<a href="{pair}{topic}">Compare the teachings</a>')
        cases.append(f'''<div class="visit-case" hidden>
<h2>{title}</h2><p>{reason}</p>
<div class="checks">{visits.maps(first, 'Find nearby')}
{links}</div>
<p><strong>Test this at {other["visit"]}.</strong> {test}</p>
<p><strong>Ask both:</strong> “{ask}”</p>
<details><summary>What should I listen for?</summary>
<p>Ask each pastor to read the passages in context. Can they explain the other church’s best argument and show where their own conclusion goes beyond the words of the text?</p>
<p>This is a starting point for one question. Before joining, check the church’s other teachings and ask what members must affirm.</p>
<div class="checks">{visits.maps(second, 'Find the second church')}<a href="{topic}.html">Read the full argument</a></div></details></div>''')
    return f'''<section id="biblical-start" hidden>
<label for="priority" class="tag" tabindex="-1">Which question matters most?</label>
<select id="priority">{''.join(options)}</select>
<p id="first-visit">Choose a question to see two visits and the biblical reasons for each. <a href="conclusions.html">Read our overall assessment</a>.</p>
<div aria-live="polite">{''.join(cases)}</div>
<div class="guide-links"><button type="button" data-begin>Match my beliefs instead</button></div></section>'''


def identify():
    clues = [
        ('The priest mentions the pope by name at Mass', 'Check whether the parish belongs to a Roman Catholic diocese.', 'roman-catholic'),
        ('“Divine Liturgy,” icons and a screen in front of the altar', 'Look up the bishop. Eastern Orthodox and Eastern Catholic churches can look very similar. Ask whether the parish is in communion with Rome.', 'eastern-orthodox'),
        ('Only people who profess faith are baptized, by immersion', 'Baptists do this, as do many independent churches. Ask whether the church belongs to a Baptist association.', 'baptist'),
        ('Babies are baptized and the service follows a printed order', 'Listen for “Book of Common Prayer” (Anglican) or “Augsburg Confession” (Lutheran). Other churches also baptize babies.', 'anglican&right=lutheran'),
        ('Elders govern and the church mentions a presbytery', 'Ask whether it uses the Westminster Confession. That is a strong clue for the Presbyterian tradition.', 'reformed'),
    ]
    items = ''.join(f'''<section><h3>{title}</h3><p>{hint}
<a href="traditions.html?left={escape(keys)}">See the beliefs</a></p></section>''' for title, hint, keys in clues)
    return f'''<section id="identify" hidden><h2 tabindex="-1">What do you remember from a service?</h2>
<p>These are clues. Confirm the name on the church’s “About” or “Beliefs” page.</p>{items}
<section><h3>None of these, or it says “non-denominational”</h3>
<p>Ask, “Who can be baptized, and what do the bread and cup mean here?” Compare the answers even if the church has no formal affiliation.</p>
<div class="checks"><a href="explore.html?church=independent#worksheet">Check my congregation</a>
<a href="traditions.html?topic=infants">Who gets baptized?</a>
<a href="traditions.html?topic=communion">What does Communion mean?</a></div></section></section>'''


def home(quick, preview):
    links = ''.join(f'<a href="{paths[key][1][0]}.html#read-{key}">{escape(paths[key][0])}</a>'
                    for key in ('case', 'identity', 'history', 'god', 'grace', 'prayer'))
    hints = ['Mass, diocese', 'Divine Liturgy', 'Augsburg Confession', 'Westminster Confession',
             'Episcopal, Book of Common Prayer', 'Believers’ baptism by immersion']
    churches = ''.join(f'<a href="traditions.html?left={key}"><span>{c["name"]}<small>{hint}</small></span></a>'
                       for (key, c), hint in zip(visits.churches.items(), hints))
    return f'''<section class="hero" id="guide"><div>
<div id="welcome">{preview}</div>
<section id="start" hidden><h2 tabindex="-1">Where are you starting?</h2>
<p>Your choice changes the reading order. Everyone sees the same evidence.</p>
<div class="choices">
<a href="index.html?start=faith">I’m exploring Christianity</a>
<a href="index.html?start=find">I’m Christian and looking for a church</a>
<a href="scripture.html#read-from-catholic">I’m Catholic and questioning some teachings</a>
<a href="papacy.html#read-from-protestant">I’m Protestant and curious about Catholicism</a>
<a href="topics.html">I have a specific question</a></div>
<a href="jesus.html#read-identity">Not sure? Start with what Jesus’ followers said about him.</a></section>
<section id="find" hidden><h2 tabindex="-1">How would you like to choose a first visit?</h2>
<div class="choices">
<a href="index.html?start=visit">Match my beliefs in three questions</a>
<a href="index.html?start=evidence">See a suggested visit and the biblical reasons</a>
<a href="traditions.html">Compare churches</a>
</div></section>
<section id="catholic" hidden>
<h2 tabindex="-1">Catholic vs. Protestant</h2>
<p>Both confess Jesus as God and believe he rose from the dead. Start with who decides what Christians must believe. That affects how each side answers the other questions.</p>
{quick}
<div class="checks"><a href="traditions.html?left=roman-catholic&amp;pair=1">Choose a specific church to compare</a>
<a href="conclusions.html">Read our assessment</a></div></section>
<section id="church" hidden>
<h2 tabindex="-1">Look up a church’s beliefs</h2>
<a href="explore.html">Explore the church family tree</a>
<p>Choose the name closest to yours to see its teaching on fourteen questions.</p>
<div class="choices"><a href="explore.html?church=independent">Non-denominational Christian</a><a href="index.html?start=identify">I’m not sure. Help me identify it.</a>{churches}</div></section>
{identify()}
{evidence()}
{visits.finder()}
<div id="opening" hidden><h2 tabindex="-1">Exploring Christianity</h2>
<p>Christians believe Jesus is God and rose from the dead. Start with the case for Christianity or go straight to a question.</p>
<div class="choices">{links}</div>
<a class="case-link" href="witnesses.html">Start with the historical reports about Jesus</a>
</div>
</div><img src="hill.svg" alt=""></section>'''


def reading(slug, pages):
    """Return matching progress and next steps; a plain URL gets one relevant follow-up."""
    def link(target, fragment=''):
        return f'<a href="{target}.html{fragment}">{escape(pages[target]["title"])}</a>'

    alternatives = []
    follow = None
    for key, (name, order, takeaway, further) in paths.items():
        if slug not in order:
            continue
        n = order.index(slug)
        last = n == len(order) - 1
        target = further if last else order[n+1]
        follow = follow or target
        if last:
            end = f'<div class="tag">What we found</div><p>{escape(takeaway)}</p>{link(further)}<a href="journey.html">Review my journey</a>'
        else:
            end = f'<div class="tag">Read next</div>{link(target, "#read-" + key)}'
        prev = link(order[n-1], '#read-' + key) if n else ''
        alternatives.append(f'''<template id="read-{key}">
<div class="crumb">{escape(name)} · Reading {n+1} of {len(order)}</div>
<div class="next">{end}</div>
<div class="guide-links">{'<span>Previous: ' + prev + '</span>' if prev else ''}
<a href="index.html">Start over</a></div></template>''')
    follow = {
        'purgatory': 'canon', 'canon': 'departed', 'departed': 'saints',
        'saints': 'scripture', 'scripture': 'salvation', 'salvation': 'churches',
        'succession': 'papacy', 'communion': 'confession',
        'confession': 'salvation', 'icons': 'saints',
        'election': 'perseverance', 'perseverance': 'salvation', 'exclusivity': 'christianity',
        'ministry': 'succession', 'gifts': 'scripture', 'sabbath': 'scripture', 'return': 'resurrection',
    }.get(slug, follow or 'churches')
    next_link = '<a href="index.html?start=find">Which church should I visit?</a>' if slug == 'churches' else link(follow)
    return f'''<div id="next"><div class="next"><div class="tag">Next question</div>{next_link}</div></div>
{''.join(alternatives)}'''
