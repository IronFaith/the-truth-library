"""Small interactive views over the same records as the comparison chart."""
from html import escape
import visits


def preview():
    options = ''.join(f'<option value="{s}" {"selected" if s == "canon" else ""}>{escape(label)}</option>'
                      for s, (label, _) in visits.claims.items())
    return f'''<section class="sampler" aria-label="Quick comparison">
<div class="sample-question"><label class="tag" for="sample">Choose a claim · Tap an answer</label>
<div class="sample-picker"><span aria-hidden="true"></span><select id="sample">{options}</select></div>
<output for="sample" aria-live="polite"></output></div>
<div class="sample-answers"></div></section>'''


def trace_dialog():
    return '''<dialog id="trace" aria-labelledby="trace-title">
<div class="trace-heading"><div><div class="tag">Follow the evidence</div><h2 id="trace-title"></h2></div>
<button class="dismiss" aria-label="Close evidence">Close</button></div>
<div class="trail" role="group" aria-label="Evidence steps">
<button>Churches</button><button>Scripture</button><button>History</button><button>Verdict</button></div>
<div id="trace-view" tabindex="-1" aria-live="polite"></div>
<div class="trace-end"><a>Full question</a><button class="primary"></button></div></dialog>'''


def explorer(render):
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
<details class="roots"><summary>{milestone} · Explore the history</summary>{render(note)}</details>
<p>Select a teaching to follow the evidence. These answers represent the documents cited.</p>
<div class="beliefs">{answers}</div><div class="checks">
<button class="save-church" data-save="{key}">Save for a visit</button>
<a href="traditions.html?left={key}&amp;pair=1">Compare with another church</a>
<a href="traditions.html#{key}">Why visit?</a></div></section>''')
    return f'''<section class="atlas" id="atlas"><h1>Find my church</h1>
<div id="branches"><p>Pick a family to explore its beliefs. The branches show broad groupings, not a complete history of church splits.</p>
<div class="tree branch-map"><b>Christianity</b>
<div>{art[0]}{branch('roman-catholic')}</div><div>{art[1]}{branch('eastern-orthodox')}</div>
<div>{art[2]}<b>Protestant</b></div></div>
<div class="twigs">{protestant}<a href="explore.html?church=independent">Non-denominational</a></div>
<div class="checks"><a href="index.html?start=identify">Unsure? Identify a church by its service</a>
<a href="traditions.html">Compare all six traditions</a></div>
<p class="fine">Reformed here means Presbyterian. Some Anglicans also identify as Catholic. Independent congregations vary.</p></div>
<div id="profiles-map" hidden><a href="explore.html">All families</a>
<select aria-label="Change church">{''.join(f'<option value="{k}">{c["name"]}</option>' for k, c in visits.churches.items())}
<option value="independent">Non-denominational</option></select></div>
{''.join(cards)}
<section data-profile="independent" hidden><div class="tag">Christianity / Often Protestant in the US</div>
<h2 tabindex="-1">Non-denominational</h2>
<p>That name tells you about affiliation. It doesn’t tell you what happens at baptism or Communion.</p>
<details class="roots"><summary>Where does my church fit?</summary>
<p><a href="https://www.pewresearch.org/religion/2025/02/26/religious-landscape-study-religious-identity/#a-detailed-look-at-the-size-of-protestant-denominations">Pew’s US survey, “Largest Protestant denominational families”</a> groups many independent Christians with Protestants. That describes a family, not your congregation’s history. Check its founding story and current statement of faith.</p></details>
<h3>What does your church teach?</h3>
<p>Use its “What we believe” page. Leave anything you can’t verify blank.</p>
<a id="see-overlap" hidden href="#overlap"></a>
<div id="local-check"></div><div id="overlap" tabindex="-1" role="status"></div>
<button id="clear-check" class="trace-link">Start over</button>
<a href="index.html?start=identify">I only remember the service</a></section></section>'''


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
<a href="canon-study.html#dated-witnesses-what-each-can-establish">Investigate the witnesses</a></div>
<details class="roots"><summary>Manuscript, canon or translation?</summary>
<p>A manuscript is a handwritten copy. A canon is the list a community recognizes as Scripture. A translation renders a text in another language. Modern editors can consult many copies, so a church’s translation does not identify a single ancient manuscript.</p>
<p>The diagrams show reported surviving contents, not photographs or a reconstruction of missing pages. The linked descriptions are secondary sources.</p></details></section>'''


def conclusions(judgment):
    rows = ''.join(f'''<details class="roots"><summary>{c["name"]}</summary>
{visits.argument(key)}</details>''' for key, c in visits.churches.items())
    return f'''<section class="atlas"><div class="tag">Our conclusions · Scripture as the final test</div>
<h1>Where does the evidence lead?</h1>{judgment}
<p>That recommendation weighs the disputed Catholic and Protestant claims below. It’s a first visit, not a verdict on every congregation.</p>
<div class="checks"><button class="trace-link" data-trace="purgatory">Purgatory</button>
<button class="trace-link" data-trace="saints">Saints</button><button class="trace-link" data-trace="communion">Communion</button>
<a href="index.html?start=catholic">Compare the arguments</a></div>
<h2>Test a church’s strongest case</h2>{rows}
<div class="checks"><a href="index.html?start=evidence">Choose a visit by topic</a><a href="index.html?start=visit">Match my own beliefs</a></div></section>'''
