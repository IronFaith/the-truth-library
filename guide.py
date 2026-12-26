"""Editorial reading order. The answers choose a starting point, never a verdict."""
from html import escape
import visits


# Each choice sends the reader straight to the first short answer.
questions = {
    'Yes': ('What would you like to work through?', [
        ('Which church should I visit?', 'visit'),
        ('How am I saved?', 'grace'),
        ('What about Mary and the saints?', 'prayer'),
        ('I’d like to check the foundations', 'case'),
    ]),
    'I’m not sure': ('What would help you decide?', [
        ('Read what the Bible says about Jesus', 'identity'),
        ('Examine the historical evidence', 'history'),
        ('Understand how Jesus and the Father can be one', 'god'),
        ('I’m not sure where to begin', 'case'),
    ]),
    'No': ('Which question would you like to test?', [
        ('Why do Christians call Jesus God?', 'identity'),
        ('What happened after Jesus died?', 'history'),
        ('Why take Christianity seriously at all?', 'case'),
    ]),
}

# Name, ordered readings, conclusion, optional follow-up.
paths = {
    'case': ('The case for Christianity', ['christianity', 'resurrection', 'jesus'],
             'The earliest Christians proclaimed a risen Jesus, and John calls him God. The central question is whether God raising Jesus best explains the testimony.',
             'trinity'),
    'history': ('The historical evidence', ['resurrection', 'christianity', 'jesus'],
                'Paul reports an appearance and names others. John records a confession of Jesus as God. These texts show what was proclaimed; deciding what happened requires weighing the explanations.',
                'method'),
    'identity': ('Who Jesus is', ['jesus', 'trinity', 'resurrection'],
                 'John calls Jesus God while distinguishing him from the Father. That explains why Christians confess his divinity. Whether the resurrection happened is a separate historical question.',
                 'christianity'),
    'god': ('Jesus and the Father', ['trinity', 'jesus', 'filioque'],
            'The biblical texts distinguish Father, Son and Spirit while affirming one God. Later creeds explain that pattern. Even churches that share it disagree about the Spirit’s eternal origin.',
            'churches'),
    'church': ('Choosing a church', ['churches', 'scripture', 'papacy'],
               'Scripture supports both testing teaching and having leaders who can settle disputes. Peter’s role is clear. A permanent right for Rome to decide for every church needs an additional argument. Compare how each tradition defends its authority.',
               'traditions'),
    'grace': ('Grace, faith and baptism', ['salvation', 'baptism', 'infants'],
              'Salvation is a gift, and living faith bears fruit. The apostles closely connect baptism with faith. The dispute over infants turns on whether the promise extends to a child before a personal profession.',
              'perseverance'),
    'prayer': ('Mary and the saints', ['mary', 'saints', 'departed'],
               'Honoring Mary, asking saints to pray and praying for the dead are three different acts. Scripture directly calls Mary blessed. The case for the other two depends on further interpretation and, for some arguments, the canon.',
               'canon'),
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
    options, cases = [], []
    for i, (label, first, second, topic, title, reason, test, ask) in enumerate(pairs):
        options.append(f'<option>{label}</option>')
        other = visits.churches[second]
        pair = f'traditions.html?left={first}&amp;right={second}&amp;topic='
        links = (f'<a href="{pair}baptism">Baptism</a><a href="{pair}communion">Communion</a>'
                 if topic == 'baptism' else f'<a href="{pair}{topic}">Compare the teachings</a>')
        cases.append(f'''<div class="visit-case" {'' if not i else 'hidden'}>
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
<div aria-live="polite">{''.join(cases)}</div>
<div class="guide-links"><button type="button" class="go-back">Back</button><button type="button" data-begin>Match my beliefs instead</button></div></section>'''


def home(pages):
    buttons, branches = [], []
    for n, (answer, (question, choices)) in enumerate(questions.items()):
        buttons.append(f'<button type="button" data-step="{n}">{escape(answer)}</button>')
        links = []
        for label, path in choices:
            if path == 'visit':
                links.append(f'<button type="button" data-begin>{label}</button>')
                continue
            first = paths[path][1][0]
            links.append(f'<a href="{first}.html#read-{path}">{escape(label)}</a>')
        branches.append(f'<div data-question="{n}" hidden><h2 tabindex="-1">{escape(question)}</h2>'
                        f'<div class="choices">{"".join(links)}</div></div>')
    return f'''<section class="hero" id="guide"><div>
<div id="welcome"><div class="tag">A guide to six Christian traditions</div>
<h1 tabindex="-1">Which church<br><em>should I visit?</em></h1>
<p>See which teachings have the clearest biblical support, where churches disagree and what to ask before you join.</p>
<div class="start-actions" hidden><button type="button" class="primary" id="biblical">Start with the evidence</button>
<button type="button" data-begin>Match my beliefs in 3 questions</button></div>
<a class="current" href="traditions.html">Check what my church teaches</a></div>
{evidence()}
{visits.finder()}
<div id="opening" hidden><div class="tag">Exploring Christianity · 1 of 2</div>
<h2 tabindex="-1">Do you believe Jesus is God?</h2>
<p>Choose a starting point for three short readings. You can check each conclusion against the evidence.</p>
<div class="answers">{''.join(buttons)}</div>
<button class="go-back" type="button">Back</button></div>
<div id="followup" hidden><div class="tag">Question 2 of 2</div>{''.join(branches)}
<button class="go-back" type="button">Back</button></div>
</div><img src="hill.svg" alt=""></section>
{visits.quick_list()}
<section class="finding"><h2>Still exploring Jesus?</h2>
<p><button type="button" id="explore" hidden>Guide me through the evidence</button>
<a href="topics.html">All {len(pages)} questions</a></p></section>'''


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
            end = f'<div class="tag">What we found</div><p>{escape(takeaway)}</p>{link(further)}'
        else:
            end = f'<div class="tag">Read next</div>{link(target, "#read-" + key)}'
        prev = link(order[n-1], '#read-' + key) if n else ''
        alternatives.append(f'''<template id="read-{key}">
<div class="crumb">{escape(name)} · Reading {n+1} of {len(order)}</div>
<div class="next">{end}</div>
<div class="guide-links">{'<span>Previous: ' + prev + '</span>' if prev else ''}
<a href="index.html">Start over</a></div></template>''')
    follow = follow or {
        'succession': 'papacy', 'canon': 'canon-study', 'communion': 'confession',
        'confession': 'salvation', 'purgatory': 'departed', 'icons': 'saints',
        'election': 'perseverance', 'perseverance': 'salvation', 'exclusivity': 'christianity',
        'ministry': 'succession', 'gifts': 'scripture', 'sabbath': 'scripture', 'return': 'resurrection',
    }.get(slug, 'traditions')
    return f'''<div id="next"><div class="next"><div class="tag">Read next</div>{link(follow)}</div></div>
{''.join(alternatives)}'''
