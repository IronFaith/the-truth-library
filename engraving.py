"""Draw a small original landscape in the manner of a hatched book illustration."""
from math import sin, cos, pi, exp, sqrt
from random import Random


def landscape():
    rng = Random(538)
    jitter = rng.uniform
    svg = ['''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 416" fill="none"
stroke="#30302e" stroke-linecap="round" stroke-linejoin="round">
<defs><clipPath id="oval"><ellipse cx="302" cy="213" rx="293" ry="191"/></clipPath></defs>
<g clip-path="url(#oval)">''']
    paper = '#faf9f5'

    def line(d, width=1, fill='none', color='#30302e'):
        svg.append(f'<path d="{d}" stroke-width="{width}" fill="{fill}" stroke="{color}"/>')

    def curve(points):
        return 'M' + ' '.join(f'{x:.1f},{y:.1f}' for x, y in points)

    for i in range(157):
        a = i * pi / 143 - .14
        r, end = jitter(53, 70), jitter(120, 330)
        line(curve((280 + cos(a)*t, 190 - sin(a)*t) for t in (r, end)), .5 if i % 5 else 1)
    svg.append('<circle cx="280" cy="190" r="51" fill="#e8e6dc" stroke-width=".8"/>')
    for x, y, length in [(69, 126, 143), (357, 111, 90), (21, 153, 143), (440, 138, 169)]:
        for i in range(7):
            left = x + jitter(-10, 31) + i*2
            line(f'M{left:.0f} {y+i*3}h{length-i*6:.0f}', 2.9, color=paper)
            line(f'M{left:.0f} {y+i*3}h{length-i*6:.0f}', .65)

    def ridge(fn, rough, depth, spacing, lean):
        heights = [fn(x) + rough*(sin(x/3)*.38 + sin(x/7)*.53 + jitter(-.7, .7))
                   for x in range(0, 606, 3)]
        line(curve((i*3, h) for i, h in enumerate(heights)) + 'V420H0Z', 1.2, paper)
        for x in range(0, 600, spacing):
            h = heights[x//3]
            n = (depth * (.68 + .29*sin(x/25) + .13*sin(x/8)) + jitter(0, 8))
            dx = n*(lean + .15*cos(x/13))
            line(curve([(x, h+1), (x+dx*.6+1, h+n*.43), (x+dx, h+n)]), .8)

    ridge(lambda x: 185 + sin(x/27)*19 + cos(x/46)*7 + 10*sin(x/14), 3.8, 42, 4, -.8)
    ridge(lambda x: 217 + cos(x/43)*16 + sin(x/20)*6, 3, 56, 3, .79)
    ridge(lambda x: 257 + 25*sin((x-50)/70) + 4*cos(x/18), 2.4, 53, 3, -.42)
    for i in range(24):
        x = jitter(144, 366)
        y = jitter(273, 327)
        line(f'M{x:.0f} {y:.0f}h{jitter(9,63):.0f}', .8)

    def cypress(x, y, h):
        line(f'M{x} {y}v-{h*.84:.1f}', 2)
        def width(t):
            return h*(.024+.056*sin(t*pi)**.6)*jitter(.65, 1.1)*sqrt(t)
        a = [(x+width(t/30), y-h+t*h/36) for t in range(31)]
        b = [(x-width(t/30), y-h+t*h/36) for t in reversed(range(31))]
        line(curve(a+b)+'Z', 1, '#30302e')
        for xx, yy in a[7::2]:
            line(curve([(xx-.7, yy), (xx-h*.038, yy+3)]), .7, color=paper)

    for tree in [(53,264,60), (78,278,112), (94,269,71), (120,271,126),
                 (138,281,80), (184,311,53), (196,315,67), (210,318,36)]:
        cypress(*tree)
    ridge(lambda x: 259 + .32*x + 6*sin(x/28), 3, 79, 2, -.84)
    for i in range(10):
        x = 141+i*6
        line(curve((t, 277+i*8+(t-x)*.3+sin(t/30)*7) for t in range(0, x, 6)), 1)

    def hill(x):
        return 391 - 198*exp(-((x-455)/156)**2) + 6*sin(x/28) + 3*sin(x/13)

    for x, h, tilt in [(389, 76, -4), (448, 112, 0), (510, 75, 5)]:
        y = hill(x)+4
        svg.append(f'<g transform="translate({x} {y:.1f}) rotate({tilt}) scale({h/100:.2f})">')
        line('M-4 0V-69H-28V-77H-4V-100H4V-77H28V-69H4V0Z', 1, '#141413')
        line('M-2 -96V-76M-2 -65V-8M-25 -75H-7M6 -75H26', .85, color=paper)
        svg.append('</g>')
    ridge(hill, 2.4, 145, 2, .55)
    for z in range(0, 176, 5):
        x = rng.randrange(36, 362)
        line(curve((t, hill(t)+z+9+3*sin(t/12+z*.04)) for t in range(x, 610, 5)), 1.1)
    for _ in range(130):
        x = rng.randrange(192, 588)
        y = hill(x)
        line(curve([(x, y+3), (x+jitter(-4, 3), y-jitter(2, 10))]), 1.1)
    svg.append('</g>')
    for x, y, s in [(130, 87, 1), (152, 61, .8), (177, 81, .58), (373, 55, .6)]:
        svg.append(f'<path transform="translate({x} {y}) scale({s})" stroke-width="2" d="M-13 -5q9 0 13 6q4 -9 12 -10"/>')
    return ''.join(svg) + '</svg>'
