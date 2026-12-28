"""Shared visual vocabulary and claim-specific editorial judgments."""
from html import escape


# Single-stroke drawings, sized for the small reference index as well as the masthead.
drawings = {
    'book': 'M16 8Q11 4 2 6v20q9-2 14 2 5-4 14-2V6q-9-2-14 2v20M6 11l6 1m-6 4 6 1m14-6-6 1m6 4-6 1',
    'cross': 'M16 2v17M9 8h14M4 17l7 4 5-6 5 6 7-4-3 11H7zM7 25h18',
    'water': 'M16 2C13 8 6 14 6 20a10 10 0 0 0 20 0C26 14 19 8 16 2ZM10 20q0 4 5 6',
    'cup': 'M3 4h15v5a7.5 8 0 0 1-15 0ZM4 9h13m-7 8v6q0 4-5 5h10q-5-1-5-5M16 23q3-9 10-6 5 2 3 10H18m4-10 2 4m-6-2 1 3',
    'scroll': 'M8 5h17q5 0 5 7h-6M4 20V10q0-5 4-5m16 5v13q0 5-5 5H7q-5 0-5-6h13q0 6 5 6M24 10q0-4 2-5M9 11h10M9 16h8',
    'hands': 'M3 24l6-8 4-12q3-3 3 1v14l-5 8m18-3-6-8-4-12q-3-3-3 1M16 19l5 8M10 20l3-6m9 6-3-6M2 24l9 4-1 2M30 24l-9 4 1 2',
    'church': 'M2 29h28M5 29V17L16 8l11 9v12M16 8V2m-3 3h6M12 29v-7a4 4 0 0 1 8 0v7M8 20v4m16-4v4',
    'flame': 'M12 2q11 5 9 15 4-2 4-6c9 12-1 19-9 19C5 30 1 21 8 13q0 5 3 6 5-8 1-17ZM13 29q-3-4 4-10 5 7 1 10',
    'scales': 'M16 3v25M9 28h14M4 9l12-3 12 3M7 9 2 21h10L7 9m18 0-5 12h10L25 9M2 21q5 7 10 0m8 0q5 7 10 0',
    'compass': 'M16 3a13 13 0 1 1 0 26 13 13 0 1 1 0-26ZM16 3v3m0 20v3M3 16h3m20 0h3M22 9l-4 9-9 5 5-9zM14 14l4 4',
    'quill': 'M4 29 24 8M9 24Q8 9 28 3q-1 9-6 12l-5 1 3 1q-3 5-11 7Zm5 4h14',
}

symbols = {slug: symbol for symbol, topics in {
    'book': 'scripture sabbath',
    'cross': 'christianity jesus resurrection trinity filioque exclusivity salvation election perseverance return',
    'water': 'infants baptism', 'cup': 'communion', 'scroll': 'canon',
    'hands': 'saints mary icons departed gifts confession',
    'church': 'churches papacy succession ministry', 'flame': 'purgatory',
}.items() for slug in topics.split()}


def icon(slug):
    name = symbols.get(slug, slug)
    return (f'<svg class="symbol" data-symbol="{name}" aria-hidden="true" viewBox="0 0 32 32" '
            f'fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" '
            f'stroke-linecap="round"><path d="{drawings[name]}"/></svg>')


def directory():
    destinations = (
        ('church', 'explore.html', 'Church families', 'Follow the branches'),
        ('scales', 'traditions.html', 'Compare beliefs', 'See what changes'),
        ('book', 'topics.html', 'Biblical questions', 'Read the passages'),
        ('scroll', 'timeline.html', 'Church history', 'Trace a teaching'),
        ('compass', 'index.html?start=visit', 'Which church fits me?', 'Match my answers'),
        ('quill', 'conclusions.html', 'Our conclusions', 'Test our reasoning'),
    )
    return '<nav class="directory" aria-label="Explore the library">' + ''.join(
        f'<a href="{url}">{icon(symbol)}<span>{title}<small>{hint}</small></span></a>'
        for symbol, url, title, hint in destinations) + '</nav>'


colors = {'Explicit': 'text', 'Strong inference': 'inference', 'Disputed': 'disputed',
          'Historical': 'history', 'Unestablished': 'uncertain'}


def badge(kind):
    return f'<b class="weight {colors[kind]}">{kind}</b>'


# Grade the stated claim, never a church, a passage as a whole or the reader.
# Definition, positions in scope, type of support, assessment.
summaries = {
    'christianity': ('Christianity rests on Jesus as the risen Lord.', 'All six affirm this. A skeptic can accept the early reports while questioning their cause.',
                     'Historical', 'Paul reports meeting Peter and James. That puts him close to the first witnesses without proving their explanation.'),
    'resurrection': ('Resurrection means Jesus returned to bodily life.', 'All six affirm it. Some critics explain the appearances as visions.',
                     'Strong inference', 'Bodily resurrection best explains the appearances and the reported empty tomb together. The early preaching is better attested than every encounter detail.'),
    'churches': ('Church authority concerns who can settle a dispute about faith.', 'Catholics look to the pope and bishops, Orthodox Christians to the Church in council, and the four Protestant examples to Scripture as the final test.',
                 'Disputed', 'Acts shows leaders deciding together while apostles were present. We would test later decisions against their teaching.'),
    'jesus': ('Christ’s divinity means he is truly God, distinct from the Father.', 'All six confess this. A rival reading treats Jesus only as God’s messenger.',
              'Explicit', 'Thomas addresses Jesus as God. Calling him only a messenger fails to explain that confession.'),
    'trinity': ('The Trinity means one God in three distinct persons: Father, Son and Holy Spirit.', 'All six affirm it. A shared mission alone would be a weaker claim.',
                'Strong inference', 'The divine titles, personal distinctions and common baptismal name fit one divine nature better than shared work alone.'),
    'scripture': ('The final standard is what can correct every other teacher.', 'Catholics and Orthodox place Scripture within apostolic Tradition. The four Protestant examples make Scripture the final test.',
                  'Disputed', 'We use Scripture as the final test. Paul also binds his readers to spoken teaching. Later claims to preserve it need evidence.'),
    'papacy': ('Universal jurisdiction means the pope can govern every local church.', 'Catholics affirm it. Orthodox Christians distinguish honor from jurisdiction. All four Protestant examples reject universal papal rule.',
               'Unestablished', 'Peter receives the keys. The passages do not show that every bishop of Rome inherits universal authority.'),
    'succession': ('Apostolic succession links later leaders to the apostles through appointments.', 'Catholic, Orthodox and Anglican bishops claim historical continuity. Other Protestants often emphasize continuity of teaching.',
                   'Strong inference', 'The apostles expect faithful teachers to appoint successors. A chain of appointments alone cannot guarantee faithfulness.'),
    'canon': ('The canon is the list of books a church receives as Scripture.', 'Catholic and Orthodox churches receive both Maccabees books. The four Protestant examples do not use them to settle doctrine.',
              'Historical', 'Jerome and Augustine differed centuries before the Reformation. A biblical echo alone cannot settle the status of both books.'),
    'salvation': ('Justification is how sinners are made right with God.', 'All six reject earning grace. Catholic teaching includes renewal; Orthodox teaching stresses faith working through love. The Protestant examples distinguish acquittal from its fruit.',
                  'Explicit', 'Salvation is God’s gift. Good works are its purpose, not its price. That leaves room to debate how renewal relates to justification.'),
    'baptism': ('Baptism is the washing with water that marks entry into Christian life.', 'Catholic, Orthodox and Lutheran sources connect baptism to receiving grace. Reformed and Anglican sources stress God’s promise or new birth. Baptists stress testimony.',
                'Strong inference', 'Peter’s words favor God giving something through baptism over testimony alone. He rules out mere outward washing.'),
    'infants': ('Infant baptism takes place before a child can personally profess faith.', 'Five traditions baptize infants. Baptists wait for a profession of faith.',
                'Disputed', 'Baptism after belief is directly illustrated for converts. Neither a command to baptize babies nor a ban on doing so is explicit here.'),
    'communion': ('Communion is the meal of bread and cup Jesus gave his disciples.', 'Catholics, Orthodox and Lutherans teach reception of Christ’s body and blood. Reformed and Anglican sources stress spiritual reception by faith. The Baptist statement stresses symbols.',
                  'Strong inference', 'Paul’s language of participation points beyond remembering alone. It does not specify a change in the substance of the bread.'),
    'confession': ('Sacramental confession involves admitting sins to a minister and hearing forgiveness pronounced.', 'Catholic and Orthodox churches expect it for grave sins. Lutherans and Anglicans offer private confession. The other two examples do not require it.',
                   'Unestablished', 'Jesus gives a ministry of forgiveness. A duty to list every grave sin privately to a priest needs further evidence.'),
    'purgatory': ('Purgatory is a final cleansing after death for people already saved.', 'Catholic teaching affirms it. The other five do not affirm this definition. Orthodox Christians still pray for the dead.',
                  'Unestablished', 'Paul’s fire tests work. Even if 2 Maccabees is Scripture, its support for prayer for the dead is clearer than its support for purgatory.'),
    'departed': ('Prayer for the dead asks God to help someone who has died.', 'Catholics and Orthodox encourage it. Lutheran and Anglican sources allow some forms. Westminster and the 1689 Baptist confession reject it.',
                 'Explicit', '2 Maccabees commends this prayer. Its authority is disputed, and Paul does not say that Onesiphorus had died.'),
    'saints': ('Invocation means asking a departed Christian to pray for you.', 'Catholic and Orthodox churches practice it. The four Protestant documents compared here reject it or direct prayer to God alone.',
               'Unestablished', 'Prayer in heaven does not itself authorize addressing the departed. Prayer to God has clearer support.'),
    'mary': ('The Assumption is the belief that Mary was taken into heavenly glory bodily.', 'Catholics define it as dogma. Orthodox Christians celebrate her glorification. All six confess the virgin birth.',
             'Unestablished', 'Luke calls Mary blessed and the mother of the Lord. Neither passage describes her bodily assumption.'),
    'icons': ('Icons are sacred images used in worship settings.', 'Orthodox and Catholic Christians distinguish honor from worship. Many Protestants object to devotional gestures toward images.',
              'Disputed', 'God commands some sacred images and forbids idolatry. Permission to make an image does not settle how to honor it.'),
    'election': ('Election is God’s choice of people for salvation.', 'Reformed teaching puts God’s choice before our faith. Some Christians understand the choice in light of foreseen faith.',
                 'Disputed', 'God takes the initiative. The relationship between his choice and the human response is harder to establish.'),
    'perseverance': ('Perseverance means continuing in faith to the end.', 'Reformed and Southern Baptist statements affirm final endurance. Catholic, Lutheran and Anglican sources warn of losing grace. Orthodox sources stress restoration.',
                     'Disputed', 'Jesus promises protection and Hebrews warns of falling away. The warnings may themselves help keep believers faithful.'),
    'exclusivity': ('Christ’s unique role in salvation is distinct from how much a person must know about him.', 'All six look to Christ for salvation. Christians differ over those who never heard his name.',
                    'Explicit', 'Jesus identifies himself as the only way to the Father. These texts do not settle the fate of every person who never heard the gospel.'),
    'filioque': ('“And the Son” is a Western addition to the creed about the Spirit’s eternal origin.', 'Catholic teaching says from Father and Son as one source. Eastern Orthodox teaching names the Father as the source.',
                 'Disputed', 'Jesus sends the Spirit in history. That action alone does not explain the Spirit’s eternal origin.'),
    'ministry': ('The question concerns authority to teach and lead a congregation.', 'Some churches reserve the pastoral office for men. Others ordain women, reading Paul’s restriction as local.',
                 'Disputed', 'Women clearly minister. Paul’s appeal to creation gives weight to a wider restriction, but its precise scope needs argument.'),
    'gifts': ('Cessation means certain gifts, such as prophecy, ended with the apostolic age.', 'Some Christians see these gifts as temporary signs. Others expect them today and test each claim.',
              'Unestablished', 'The passages give signs a purpose but no explicit apostolic cutoff. That does not authenticate any modern claim.'),
    'sabbath': ('The Sabbath is a weekly day of rest. Must Sunday carry its rules?', 'Some Christians transfer the obligation to Sunday. Others keep Saturday or distinguish Sunday worship from Sabbath law.',
                'Unestablished', 'A first-day gathering does not transfer every Sabbath rule to Sunday.'),
    'return': ('The millennium is the thousand-year reign described in Revelation.', 'Some Christians place it after Christ returns. Others see a picture of his present reign.',
               'Disputed', 'The promise of Christ’s return is clearer than the order of events implied by the visions.'),
}


def assessment(slug):
    _, _, kind, claim = summaries[slug]
    return f'<div class="assessment"><strong>Our assessment</strong> {badge(kind)} {escape(claim)}</div>'
