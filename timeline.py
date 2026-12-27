"""Build the chronological and topic views from the same witnesses and readings."""
from html import escape
import re

import explorer
import visits


# Ask the reader to test the inference rather than leading with it as a fact.
questions = {
    'trinity': 'Does Thomas explain how the Father and Son share one divine nature?',
    'scripture': 'Does this guarantee that a later council will recognize every apostolic teaching?',
    'papacy': 'Does Jesus say each bishop of Rome will inherit Peter’s authority?',
    'canon': 'Would an echo of {2 Maccabees 7} make both books Scripture?',
    'departed': 'Do we know that Onesiphorus had died? How does this compare with {2 Maccabees 12:38-46}?',
    'purgatory': 'Does the fire also cleanse the person after death?',
    'saints': 'Does Jeremiah’s prayer show that we may ask him to pray?',
    'mary': 'Does Elizabeth say Mary was free of original sin from conception?',
    'salvation': 'Is God changing us part of what it means for him to declare us righteous?',
    'baptism': 'Does Peter say exactly when a person receives new life?',
    'infants': 'Does the promise tell parents to baptize their babies?',
    'communion': 'Does Paul say the substance of the bread changes?',
    'confession': 'Must someone name every grave sin privately to a priest?',
    'perseverance': 'Does this mean someone who abandons faith never truly believed?',
}


def illustration(era):
    """Decorative chapter plates, not reconstructions of particular places."""
    west, east, chapel = visits.buildings()
    def building(svg, x, y, size):
        return svg.replace('<svg ', f'<svg x="{x}" y="{y}" width="{size}" height="{size}" ')

    plates = [
        # Open letter and quill.
        '''<path d="M56 67Q96 52 140 73Q184 52 224 67V158Q178 145 140 166Q102 146 56 158Z
        M63 60Q104 51 140 70Q176 51 217 60V151Q177 143 140 162Q103 143 63 151ZM140 70V162"/>
        <path fill="none" d="M50 74V164Q103 153 140 171Q177 153 230 164V74"/>''' +
        ''.join(f'<path fill="none" d="M73 {y}q28 -4 54 7M153 {y+7}q27 -11 54 -7"/>' for y in range(77,144,8)) +
        '''<path d="M175 125Q183 68 207 54L205 65L215 49Q230 37 251 31Q244 59 226 71L215 73L223 76Q206 102 175 125Z"/>
        <path fill="none" d="M164 144Q199 80 241 41M199 81l3-14M189 99l16-10M221 60l10-4"/>''',
        # Colonnaded meeting hall.
        '''<path d="M46 156V74H234V156ZM37 73L140 19L243 73ZM58 68L140 26L222 68Z
        M41 156H239V162H41ZM35 162H245V168H35Z"/>
        <path d="M117 156V115A23 23 0 0 1 163 115V156ZM140 92V156M140 37V60M130 45H150"/>''' +
        ''.join(f'<path d="M{x} 84h10v66h-10zM{x-3} 78h16v6h-16zM{x-3} 150h16v6h-16zM{x+4} 84v66"/>' for x in (52,78,102,168,192,218)),
        building(west, 11, 45, 120) + building(east, 145, 45, 120),
        # Wooden screw press.
        '''<path d="M60 155H220V165H60ZM71 48H85V155H71ZM195 48H209V155H195Z
        M131 22H149V100H131ZM58 39H222V56H58ZM97 99H183V109H97ZM64 132H216V145H64Z
        M95 132L104 115H176L185 132ZM122 22V14H158V22ZM140 73L234 61L236 68L140 80Z"/>
        <path fill="none" d="M78 63V146M202 62V130M66 47H202M85 140H187M107 121H169M104 126H174"/>''' +
        ''.join(f'<path d="M131 {y}l18 -6"/>' for y in range(63,98,8)),
        building(west, 7, 76, 90) + building(east, 83, 48, 120) + building(chapel, 185, 76, 90),
    ]
    rays = ''.join(f'M{i} 16L{140+(i-140)*.25} 111' for i in range(20,261,6))
    return f'''<svg viewBox="0 0 280 184" aria-hidden="true" stroke="currentColor" stroke-width="1.7"
stroke-linecap="round" stroke-linejoin="round" fill="var(--paper)">
<path d="{rays}" stroke-width=".6" opacity=".45"/><circle cx="140" cy="102" r="57" fill="var(--sand)" stroke="none"/>
<path d="M8 166H272M38 172H242M97 178H183"/>{plates[era]}</svg>'''


def render(text, markdown, subjects, exercises):
    eras, scenes = [], []
    links = {s: [] for s in explorer.story}
    for group in re.split(r'^# ', text, flags=re.M)[1:]:
        label, content = group.strip().split('\n', 1)
        eras.append(label)
        for block in content.split('\n\n'):
            meta, account, question = block.splitlines()
            key, date, topic, title = meta.split(' | ')
            assert re.fullmatch('[a-z-]+', key) and topic in links
            body = markdown(account)
            assert '<a href="https://' in body and '][' not in body
            links[topic].append(f'<a href="#{key}">{escape(date)}</a>')
            scenes.append((key, len(eras)-1, date, topic, title, body, markdown(question)))
    assert all(links.values()) and questions.keys() == links.keys()
    plates = ''.join(f'<div hidden>{illustration(i)}</div>' for i in range(len(eras)))
    rail = ''.join(f'<a href="#{next(s[0] for s in scenes if s[1] == i)}">{escape(label)}</a>'
                   for i, label in enumerate(eras))
    chapters, options = [], []
    for i, (key, era, date, topic, title, body, question) in enumerate(scenes):
        options.append(f'<option value="{key}">{escape(date)} · {escape(title)}</option>')
        previous = f'<a href="#{scenes[i-1][0]}">Previous</a>' if i else ''
        next_link = (f'<a class="primary" href="#{scenes[i+1][0]}">Next: {escape(scenes[i+1][2])}</a>'
                     if i+1 < len(scenes) else '<a class="primary" href="explore.html">Explore the church families</a>')
        item = exercises[topic]
        further = explorer.case_link(topic) if key in ('corinth', 'teachers', 'trent') else ''
        chapters.append(f'''<section id="{key}" data-era="{era}" data-subject="{topic}">
<div class="tag">{escape(date)} · {i+1} of {len(scenes)}</div>
<h2 tabindex="-1">{escape(title)}</h2>{body}
<div class="turn"><b class="weight text">In the text</b>
<a href="{escape(item['url'])}">{escape(item['ref'])} · {item['version']}</a>
<p>{escape(item['direct'])}</p>{question}</div>
<div data-perspective="{topic}" hidden></div>
<div class="chapter-nav">{previous}<a href="#map-{topic}">Map this teaching</a>{further}{next_link}</div></section>''')

    maps, topics = [], []
    statements = {s: (claim, values) for s, claim, values in visits.readings()}
    for topic, short in explorer.story.items():
        title, _, witness, _ = subjects[topic]
        testimony = witness.decode_contents().split('</strong>', 1)[1].strip()
        item = exercises[topic]
        claim, values = statements[topic]
        topics.append(f'<option value="map-{topic}">{escape(short)}</option>')
        branches = {}
        for key, value in values.items():
            branches.setdefault(value, []).append(
                f'<button data-trace="{topic}" data-focus="{key}">{visits.labels[key]}</button>')
        groups = ''.join(f'<div><b>{escape(value)}</b><div>{"".join(buttons)}</div></div>'
                         for value, buttons in branches.items())
        caveat = ' Churches differ on whether this book is Scripture.' if item['version'] == 'NABRE' else ''
        maps.append(f'''<section id="map-{topic}" data-subject="{topic}">
<h2 tabindex="-1">{escape(title)}</h2>
<div class="chain">
<div><b class="weight text">Direct observation</b><p>{escape(item['direct'])}{caveat}</p>
<a href="{escape(item['url'])}">{escape(item['ref'])} · {item['version']}</a></div>
<div><b class="weight inference">Inference to test</b>
{markdown(questions[topic])}<p>{escape(item['note'])}</p></div>
<div><b class="weight history">Historical testimony</b><p>{testimony}</p>
<div class="dates">Timeline: {' · '.join(links[topic])}</div></div></div>
<div class="church-fork"><b class="weight">Church teaching</b> {escape(claim)}
<div class="fork" style="--count:{len(branches)}">{groups}</div></div>
<div data-perspective="{topic}" hidden></div>
<div class="chapter-nav"><a href="traditions.html?topic={topic}">All six sources</a>
<a href="{topic}.html#evidence">Weigh the objections</a>{explorer.case_link(topic)}
<button class="primary" data-trace="{topic}" data-stage="3">Our reading</button></div></section>''')
    return f'''<section class="atlas" id="chronicle">
<div class="chapter-bar"><h1>Church history</h1>
<div class="switches" hidden><a href="#{scenes[0][0]}">Timeline</a><a href="#map-{scenes[0][3]}">Teaching maps</a></div></div>
<div id="epochs">{rail}</div>
<div class="chapter-picker" hidden>
<label class="jump">Jump to a date<select aria-label="Jump to a historical event">{''.join(options)}</select></label>
<label class="jump">Change teaching<select aria-label="Choose a teaching map">{''.join(topics)}</select></label></div>
<div class="folio"><div class="plates" hidden>{plates}<small>Selected moments. A date marks a witness or decision, not necessarily the start of a belief.</small></div>
<div id="scenes">{''.join(chapters)}</div></div>
<div id="maps">{''.join(maps)}</div>
<p class="date-note fine">Dates mark recorded examples, not necessarily when a belief began.</p>
<div class="checks"><a href="sources.html?page=timeline">Timeline and map sources</a>
<a href="history.html">Compare ancient Bibles</a></div></section>'''
