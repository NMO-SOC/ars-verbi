"""The Stories in Pictures: renders the twelve Shirley Jackson story pages for the study site.

Data lives in storypics/*.json (scenes, picture layout, quotations, characters, diagrams). build.py calls build() and
inserts the pages into Part 3 after the Story Study Guides. The picture drawing code is plain SVG generation with no dependencies.
Quotations were checked word-for-word against the collection; that check needs the book's text, which is not kept in this repository.
"""
import html, math
E = html.escape

PEOPLE = ['#8c7a6b', '#6f8a99', '#a07f7f', '#7d8f6b', '#b0976b', '#7a7aa0']

INK = '#3d3629'

ACCENT = '#d0644a'

def person(x, y, c=None, s=1.0, label=None, slip=False, dashed=False, **_):
    c = c or PEOPLE[0]
    st = ' fill="none" stroke="#777" stroke-width="1" stroke-dasharray="3 2"' if dashed else ' fill="%s"' % c
    g = '<g transform="translate(%s %s) scale(%s)"><circle cx="0" cy="-25" r="5.5"%s/><rect x="-6" y="-19" width="12" height="19" rx="4"%s/>' % (x, y, s, st, st)
    if slip:
        g += '<rect x="4" y="-15" width="8" height="6" fill="#fff" stroke="#777" stroke-width=".6"/>'
    g += '</g>'
    if label:
        g += '<text x="%s" y="%s" font-size="7.5" text-anchor="middle" fill="%s">%s</text>' % (x, y + 10 + 2 * s, INK, E(label))
    return g

def crowd(x, y, n, cols=5, gap=14, scale=0.8, c=None, **_):
    out = ''
    for i in range(n):
        row = i // cols
        out += person(x + (i % cols) * gap + (gap / 2 if row % 2 else 0), y + row * gap * 0.95, c or PEOPLE[i % len(PEOPLE)], scale)
    return out

def building(x, w, h, label='', **_):
    return ('<rect x="%s" y="%s" width="%s" height="%s" fill="#cdbb9c" stroke="#9a8a6c"/><rect x="%s" y="%s" width="%s" height="6" fill="#a8977a"/>'
            '<text x="%s" y="%s" font-size="8" text-anchor="middle" fill="%s">%s</text>') % (x, 96 - h, w, h, x, 96 - h, w, x + w / 2, 96 - h / 2 + 3, INK, E(label))

def stones(x, y, n, **_):
    out = ''
    for i in range(n):
        out += '<ellipse cx="%s" cy="%s" rx="5" ry="3.5" fill="#8d8d90" stroke="#6a6a6e" stroke-width=".6"/>' % (x + (i * 7 % 5) * 6 + (i // 5) * 3, y - (i // 5) * 4)
    return out

def boxstool(x, y, **_):
    return ('<path d="M%s %s l-10 22 M%s %s l10 22 M%s %s v22" stroke="#6b4a2a" stroke-width="2.4" fill="none"/>'
            '<ellipse cx="%s" cy="%s" rx="17" ry="3.5" fill="#8a6a3a"/>'
            '<rect x="%s" y="%s" width="28" height="20" fill="#1d1d1f" stroke="#444"/><path d="M%s %s l4 6 l-3 6" stroke="#8a6a3a" stroke-width="1.2" fill="none"/>') % (
        x - 9, y, x + 9, y, x, y, x, y, x - 14, y - 20, x + 11, y - 18)

def bigbox(x, y, **_):
    return ('<rect x="%s" y="%s" width="70" height="56" fill="#1d1d1f" stroke="#444" stroke-width="1.5"/>'
            '<polygon points="%s,%s %s,%s %s,%s %s,%s" fill="#a8845a"/><rect x="%s" y="%s" width="16" height="10" fill="#34312d"/>'
            '<text x="%s" y="%s" font-size="7.5" text-anchor="middle" fill="%s">splintered, faded, stained</text>') % (
        x - 35, y - 56, x + 35, y - 40, x + 27, y - 30, x + 35, y - 20, x + 31, y, x - 28, y - 24, x, y + 14, INK)

def chips(x, y, n, **_):
    return ''.join('<rect x="%s" y="%s" width="9" height="5" fill="#a67c4e" transform="rotate(%s %s %s)"/>' % (x + (i * 9) % 40, y - (i * 5) % 14, (i * 37) % 60 - 30, x, y) for i in range(n))

def slips(x, y, marks, big=False, labels=None, xs=None, **_):
    w, h, gap = (26, 36, 36) if big else (13, 18, 19)
    out = ''
    for i, m in enumerate(marks):
        sx = xs[i] if xs else x + i * gap
        out += '<rect x="%s" y="%s" width="%s" height="%s" fill="#fff" stroke="#888"/>' % (sx, y, w, h)
        if m:
            out += '<circle cx="%s" cy="%s" r="%s" fill="#111"/><circle cx="%s" cy="%s" r="%s" fill="none" stroke="%s" stroke-width="1.5"/>' % (sx + w / 2, y + h / 2, 5 if big else 3, sx + w / 2, y + h / 2, 14 if big else 9, ACCENT)
        if labels:
            out += '<text x="%s" y="%s" font-size="7.5" text-anchor="middle" fill="%s">%s</text>' % (sx + w / 2, y - 5, INK, E(labels[i]))
    return out

def slipbig(x, y, spot=False, **_):
    return slips(x - 13, y - 18, [1 if spot else 0], big=True)

def scatter(x, y, n, **_):
    return ''.join('<rect x="%s" y="%s" width="9" height="6" fill="#fff" stroke="#999" stroke-width=".6" transform="rotate(%s %s %s)"/>' % (x - i * 9, y + (i * 11) % 38, (i * 47) % 90 - 40, x - i * 9, y + (i * 11) % 38) for i in range(n))

def lst(x, y, **_):
    return '<rect x="%s" y="%s" width="30" height="40" fill="#fff" stroke="#888"/>' % (x, y) + ''.join('<path d="M%s %s h20" stroke="#aaa"/>' % (x + 5, y + 8 + i * 7) for i in range(5))

def motion(x, y, **_):
    return ''.join('<path d="M%s %s h-14" stroke="#aaa" stroke-width="1.3"/>' % (x, y + i * 7) for i in range(3))

def arrow(x, y, **_):
    return '<path d="M%s %s v-14 m-4 5 l4 -5 l4 5" stroke="%s" stroke-width="1.3" fill="none"/>' % (x - 10, y, INK)

def sun(x, y, **_):
    return '<circle cx="%s" cy="%s" r="20" fill="#f7d44a" opacity=".35"/><circle cx="%s" cy="%s" r="12" fill="#f4c92a"/>' % (x, y, x, y)

def flowers(n, **_):
    cols = ['#e68aa6', '#f4d44a', '#fff']
    return ''.join('<circle cx="%s" cy="%s" r="2" fill="%s"/>' % ((i * 53) % 310 + 5, 140 - (i * 17) % 14, cols[i % 3]) for i in range(n))

def text(x, y, s, anchor='start', **_):
    return '<text x="%s" y="%s" font-size="8" text-anchor="%s" fill="%s">%s</text>' % (x, y, anchor, INK, E(s))

def ring(x, y, n, r, **_):
    pts = sorted(((x + r * math.cos(2 * math.pi * i / n), y + r * 0.42 * math.sin(2 * math.pi * i / n)) for i in range(n)), key=lambda p: p[1])
    return ''.join(person(px, py, '#6f6f78', 0.75) for px, py in pts[: n // 2]) + person(x, y + 4, ACCENT, 0.95) + ''.join(person(px, py, '#6f6f78', 0.75) for px, py in pts[n // 2:])

def door(x, y, w=22, h=40, c='#7a5230', **_):
    return '<rect x="%s" y="%s" width="%s" height="%s" fill="%s" stroke="#4a3220"/><circle cx="%s" cy="%s" r="1.6" fill="#e8c46a"/>' % (x, y - h, w, h, c, x + w - 5, y - h / 2)

def window(x, y, w=26, h=22, **_):
    return '<rect x="%s" y="%s" width="%s" height="%s" fill="#cfe3f0" stroke="#7a6a52" stroke-width="1.5"/><path d="M%s %s v%s M%s %s h%s" stroke="#7a6a52"/>' % (x, y, w, h, x + w / 2, y, h, x, y + h / 2, w)

def table(x, y, w=60, **_):
    return '<rect x="%s" y="%s" width="%s" height="5" fill="#8a6a3a"/><path d="M%s %s v18 M%s %s v18" stroke="#6b4a2a" stroke-width="3"/>' % (x, y, w, x + 5, y + 5, x + w - 5, y + 5)

def chair(x, y, **_):
    return '<path d="M%s %s v-16 M%s %s h12 M%s %s v12 M%s %s v12" stroke="#6b4a2a" stroke-width="2.4" fill="none"/>' % (x, y, x, y, x + 12, y, x, y)

def bus(x, y, w=150, c='#7c8a96', **_):
    out = '<rect x="%s" y="%s" width="%s" height="34" rx="6" fill="%s" stroke="#444"/>' % (x, y - 44, w, c)
    for i in range(int((w - 20) // 24)):
        out += '<rect x="%s" y="%s" width="16" height="12" fill="#dfe8ee" stroke="#555"/>' % (x + 10 + i * 24, y - 38)
    return out + '<circle cx="%s" cy="%s" r="6" fill="#222"/><circle cx="%s" cy="%s" r="6" fill="#222"/>' % (x + 24, y - 8, x + w - 24, y - 8)

def dog(x, y, s=1.0, **_):
    return ('<g transform="translate(%s %s) scale(%s)"><ellipse cx="0" cy="-10" rx="13" ry="7" fill="#9a8466"/><circle cx="14" cy="-16" r="6" fill="#9a8466"/>'
            '<path d="M-10 -4 v8 M-3 -4 v8 M5 -4 v8 M11 -4 v8" stroke="#9a8466" stroke-width="3"/><path d="M-13 -12 q-8 -6 -6 -12" stroke="#9a8466" stroke-width="3" fill="none"/></g>') % (x, y, s)

def tree(x, y, s=1.0, **_):
    return '<g transform="translate(%s %s) scale(%s)"><rect x="-3" y="-22" width="6" height="22" fill="#6b4a2a"/><circle cx="0" cy="-34" r="16" fill="#6f9a5c"/><circle cx="-9" cy="-26" r="10" fill="#7fae6a"/></g>' % (x, y, s)

def fence(x, y, n=8, **_):
    return ''.join('<rect x="%s" y="%s" width="4" height="16" fill="#e8e2d0" stroke="#aaa" stroke-width=".5"/>' % (x + i * 9, y - 16) for i in range(n)) + '<rect x="%s" y="%s" width="%s" height="3" fill="#e8e2d0" stroke="#aaa" stroke-width=".5"/>' % (x - 2, y - 10, n * 9 + 2)

def pie(x, y, **_):
    return '<ellipse cx="%s" cy="%s" rx="11" ry="4" fill="#c0392b" stroke="#7a2418"/><ellipse cx="%s" cy="%s" rx="11" ry="3" fill="#d8b070" stroke="#a07a3a" opacity=".0"/>' % (x, y, x, y)

def tooth(x, y, s=1.0, **_):
    return '<g transform="translate(%s %s) scale(%s)"><path d="M-10 -12 q0 -10 10 -8 q10 -2 10 8 q0 10 -3 22 q-3 4 -5 -6 q-2 -6 -4 0 q-2 10 -5 6 q-3 -12 -3 -22z" fill="#fffdf4" stroke="#8a8a8a"/></g>' % (x, y, s)

def pearls(x, y, n=6, **_):
    return ''.join('<circle cx="%s" cy="%s" r="3" fill="#f4efe4" stroke="#aaa" stroke-width=".6"/>' % (x + i * 7, y + (i % 2) * 2) for i in range(n))

def bed(x, y, **_):
    return '<rect x="%s" y="%s" width="64" height="14" fill="#c9c2b6" stroke="#777"/><rect x="%s" y="%s" width="14" height="22" fill="#8a6a3a"/><rect x="%s" y="%s" width="18" height="8" fill="#fff" stroke="#999"/>' % (x, y - 14, x - 2, y - 24, x + 4, y - 22)

def cloud(x, y, **_):
    return '<ellipse cx="%s" cy="%s" rx="22" ry="9" fill="#fff" opacity=".8"/><ellipse cx="%s" cy="%s" rx="14" ry="8" fill="#fff" opacity=".8"/>' % (x, y, x + 14, y - 5)

def flowerbed(x, y, n=8, **_):
    cols = ['#e68aa6', '#f4a63a', '#d94f5c', '#f4d44a']
    return '<rect x="%s" y="%s" width="%s" height="6" fill="#7a5a3a"/>' % (x - 4, y, n * 11 + 6) + ''.join('<path d="M%s %s v-9" stroke="#4f7a3a" stroke-width="1.6"/><circle cx="%s" cy="%s" r="3.4" fill="%s"/>' % (x + i * 11, y, x + i * 11, y - 11, cols[i % 4]) for i in range(n))

def speech(x, y, s, w=70, **_):
    return ('<rect x="%s" y="%s" width="%s" height="16" rx="6" fill="#fff" stroke="#888"/><path d="M%s %s l4 7 l4 -7z" fill="#fff" stroke="#888"/>'
            '<text x="%s" y="%s" font-size="7.5" text-anchor="middle" fill="%s">%s</text>') % (x - w / 2, y - 16, w, x - 4, y, x, y - 5, INK, E(s))

def note(x, y, s='', w=34, h=26, **_):
    return '<rect x="%s" y="%s" width="%s" height="%s" fill="#fffef6" stroke="#999"/><path d="M%s %s h%s M%s %s h%s" stroke="#ccc"/><text x="%s" y="%s" font-size="6.5" text-anchor="middle" fill="%s">%s</text>' % (x, y, w, h, x + 4, y + 8, w - 8, x + 4, y + 13, w - 14, x + w / 2, y + h + 8, INK, E(s))

def cottage(x, w=70, h=44, label='', **_):
    return ('<rect x="%s" y="%s" width="%s" height="%s" fill="#e0d2b4" stroke="#8a7a5c"/><polygon points="%s,%s %s,%s %s,%s" fill="#a85a3c"/><rect x="%s" y="%s" width="12" height="20" fill="#7a5230"/>'
            '<text x="%s" y="%s" font-size="7.5" text-anchor="middle" fill="%s">%s</text>') % (x, 96 - h, w, h, x - 5, 96 - h, x + w / 2, 96 - h - 20, x + w + 5, 96 - h, x + w / 2 - 6, 76, x + w / 2, 94 + 10, INK, E(label))

def clock(x, y, **_):
    return '<circle cx="%s" cy="%s" r="9" fill="#fff" stroke="%s"/><path d="M%s %s v-6 M%s %s l4 3" stroke="%s"/>' % (x, y, INK, x, y, x, y, INK)

def rect(x, y, w, h, c='#ccc', **_):
    return '<rect x="%s" y="%s" width="%s" height="%s" fill="%s"/>' % (x, y, w, h, c)

def rat(x, y, s=1.0, **_):
    return '<g transform="translate(%s %s) scale(%s)"><ellipse cx="0" cy="-5" rx="9" ry="5" fill="#5e5852"/><circle cx="9" cy="-6" r="4" fill="#5e5852"/><circle cx="12" cy="-7" r=".9" fill="#ffd0d0"/><path d="M-9 -5 q-10 0 -14 8" stroke="#5e5852" stroke-width="1.5" fill="none"/></g>' % (x, y, s)

def cup(x, y, **_):
    return '<rect x="%s" y="%s" width="7" height="6" fill="#fff" stroke="#888"/><path d="M%s %s q3 0 0 4" stroke="#888" fill="none"/>' % (x, y - 6, x + 7, y - 5)

ITEM = {'rat': rat, 'cup': cup, 'door': door, 'window': window, 'table': table, 'chair': chair, 'bus': bus, 'dog': dog, 'tree': tree, 'fence': fence, 'pie': pie, 'tooth': tooth, 'pearls': pearls,
        'bed': bed, 'cloud': cloud, 'flowerbed': flowerbed, 'speech': speech, 'note': note, 'cottage': cottage, 'clock': clock, 'rect': rect,
        'person': person, 'crowd': crowd, 'building': building, 'stones': stones, 'boxstool': boxstool, 'bigbox': bigbox, 'chips': chips, 'slips': slips,
        'slipbig': slipbig, 'scatter': scatter, 'list': lst, 'motion': motion, 'arrow': arrow, 'sun': sun, 'flowers': flowers, 'text': text, 'ring': ring}

def scene_svg(sc):
    a = sc['art']
    hz = a.get('horizon', 96)
    body = '<rect width="320" height="150" fill="%s"/><rect y="%d" width="320" height="%d" fill="%s"/>' % (a['sky'], hz, 150 - hz, a['ground'])
    for it in a['items']:
        body += ITEM[it['t']](**{k: v for k, v in it.items() if k != 't'})
    return ('<svg viewBox="0 0 320 150" role="img" aria-label="%s"><title>%s</title>%s</svg>' % (E('Scene %d: %s' % (sc['id'], sc['title'])), E(sc['title']), body))

def mood_svg(story):
    arc = story.get('arc', {}); lowl = arc.get('low', 'calm'); highl = arc.get('high', 'violence'); axis = arc.get('axis', 'time passes: about 10 a.m. to before noon')
    sc = story['scenes']; n = len(sc); W, H = 940, 190
    xs = [50 + i * (W - 100) / (n - 1) for i in range(n)]
    ys = [H - 25 - s['mood'] * 14.5 for s in sc]
    stops = ''.join('<stop offset="%d%%" stop-color="%s"/>' % (100 * i / (n - 1), s['art']['sky']) for i, s in enumerate(sc))
    out = '<svg viewBox="0 0 %d %d" role="img" aria-label="How the mood changes across the story"><defs><linearGradient id="g">%s</linearGradient></defs>' % (W, H, stops)
    out += '<rect width="%d" height="%d" fill="url(#g)"/>' % (W, H)
    out += '<path d="M%s" fill="none" stroke="%s" stroke-width="2.5"/>' % (' L'.join('%.1f %.1f' % p for p in zip(xs, ys)), INK)
    for i, (x, y) in enumerate(zip(xs, ys)):
        out += '<circle cx="%.1f" cy="%.1f" r="9" fill="#fff" stroke="%s"/><text x="%.1f" y="%.1f" font-size="10" text-anchor="middle" fill="%s">%d</text>' % (x, y, INK, x, y + 3.5, INK, sc[i]['id'])
    out += '<text x="8" y="%d" font-size="10" fill="%s">%s</text><text x="8" y="20" font-size="10" fill="%s">%s</text>' % (H - 8, INK, E(lowl), INK, E(highl))
    if axis:
        out += '<text x="%d" y="%d" font-size="10" text-anchor="end" fill="%s">%s</text>' % (W - 8, H - 8, INK, E(axis))
    return out + '</svg>'

def square_svg(state):
    def lab(x, y, t, anchor='start', size=7.5):
        return '<text x="%s" y="%s" font-size="%s" text-anchor="%s" fill="%s">%s</text>' % (x, y, size, anchor, INK, E(t))
    shell = '<rect width="320" height="210" fill="#e4dcc2"/>'
    shell += '<rect x="8" y="30" width="62" height="150" fill="#cdbb9c" stroke="#9a8a6c"/><text transform="translate(44 105) rotate(-90)" font-size="9" text-anchor="middle" fill="%s">POST OFFICE</text>' % INK
    shell += '<rect x="250" y="30" width="62" height="150" fill="#cdbb9c" stroke="#9a8a6c"/><text transform="translate(285 105) rotate(-90)" font-size="9" text-anchor="middle" fill="%s">BANK</text>' % INK
    shell += '<rect x="78" y="30" width="164" height="150" fill="#cfc6b0" stroke="#a89f8a"/>' + lab(160, 20, 'THE SQUARE: between the post office and the bank', 'middle', 8)
    shell += '<ellipse cx="160" cy="116" rx="14" ry="3.5" fill="#8a6a3a"/><rect x="149" y="98" width="22" height="16" fill="#1d1d1f"/>' + lab(160, 148, 'stool and black box', 'middle')
    shell += '<g transform="translate(92 168)">%s</g>' % stones(0, 0, 12) + lab(122, 174, 'stone pile, in one corner')
    morning = ('<circle cx="160" cy="108" r="30" fill="none" stroke="#9a8a6c" stroke-dasharray="3 3"/>' + lab(160, 160, '(a gap is left around it)', 'middle') + lab(200, 38, 'men') + crowd(200, 66, 6, 3, 14, 0.7, '#6f8a99') + lab(200, 104, 'women') + crowd(200, 132, 6, 3, 14, 0.7, '#b09ab0')
               + lab(84, 128, 'boys guard the stones') + crowd(100, 156, 3, 3, 12, 0.55, '#7d8f6b'))
    end = ring(207, 112, 16, 28) + lab(207, 70, 'a ring closes around Tessie', 'middle')
    def grp(inner, i):
        return '<g id="map%d"%s>%s</g>' % (i, '' if i == 0 else ' style="display:none"', inner)
    return ('<svg viewBox="0 0 320 210" role="img" aria-label="Plan of the village square between the post office and the bank, with the box on its stool in the middle and the stone pile in a corner">%s%s%s</svg>'
            % (shell, morning if state == 0 else end, ''))

def web_svg(w):
    nodes = {n['id']: n for n in w['nodes']}
    out = '<svg viewBox="0 0 640 %d" role="img" aria-label="%s">' % (w.get('height', 300), E(w['title']))
    for e in w['edges']:
        a, b = nodes[e['a']], nodes[e['b']]
        out += '<path d="M%s %s L%s %s" stroke="#8a8068" stroke-width="1.6" fill="none"/>' % (a['x'], a['y'], b['x'], b['y'])
        out += '<text x="%s" y="%s" font-size="9" text-anchor="middle" fill="%s" stroke="#fbf8ef" stroke-width="3" paint-order="stroke">%s</text>' % ((a['x'] + b['x']) / 2, (a['y'] + b['y']) / 2 - 3, INK, E(e['label']))
    for n in w['nodes']:
        wd = max(80, len(n['label']) * 6.4 + 16)
        out += '<rect x="%s" y="%s" width="%s" height="26" rx="13" fill="%s" stroke="%s"/><text x="%s" y="%s" font-size="10.5" text-anchor="middle" fill="%s">%s</text>' % (n['x'] - wd / 2, n['y'] - 13, wd, n.get('c', '#fff'), INK, n['x'], n['y'] + 4, INK, E(n['label']))
    return out + '</svg>'


# ===================== site integration (hand-written) =====================
# Wraps the pictures above in the study site's own page structure and look (see style.css, "The Stories in Pictures").
import colorsys, re, os, json
SITE_ACCENT = '#7a1f2b'
INK = '#4a453d'
ACCENT = SITE_ACCENT          # used for the black spot, rings and highlights in the pictures
_KEEP = {SITE_ACCENT, '#ffffff'}

def _muted(m):
    hx = m.group(0).lower()
    if hx in _KEEP:
        return hx
    r, g, b = (int(hx[i:i + 2], 16) / 255 for i in (1, 3, 5))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    r, g, b = colorsys.hls_to_rgb(h, l, min(s, 0.34))
    return '#%02x%02x%02x' % (round(r * 255), round(g * 255), round(b * 255))

def soften(svg):
    """Pull every colour toward the site's quiet palette (cream, stone, burgundy, gold) so the pictures sit comfortably on the page."""
    return re.sub(r'#[0-9a-fA-F]{6}', _muted, svg)

ORDER = ['the-daemon-lover', 'like-mother-used-to-make', 'the-villager', 'the-witch', 'the-renegade', 'charles',
         'after-you-my-dear-alphonse', 'flower-garden', 'elizabeth', 'the-tooth', 'of-course', 'the-lottery']
BLURB = {
 'the-daemon-lover': 'A woman waits for the man she is to marry, then searches the city for him.',
 'like-mother-used-to-make': 'A man who loves his neat apartment loses it to a loud neighbour over a cherry pie.',
 'the-villager': 'A stenographer in Greenwich Village borrows someone else’s artistic life for a few minutes.',
 'the-witch': 'A small boy on a train meets a friendly stranger with a terrible story.',
 'the-renegade': 'A newcomer to a small town learns what her neighbours would do about her dog.',
 'charles': 'A kindergartner comes home with stories about a very badly behaved boy.',
 'after-you-my-dear-alphonse': 'Over lunch, a mother’s polite kindness turns out to rest on prejudice.',
 'flower-garden': 'A widow’s garden flourishes until the town decides she does not belong.',
 'elizabeth': 'A literary agent’s rainy day ends with a plan for a perfect evening.',
 'the-tooth': 'On an overnight bus to the dentist, a woman meets a man who talks of white sand.',
 'of-course': 'A friendly new neighbour turns out to be ruled by a husband who never appears.',
 'the-lottery': 'On a sunny morning in June, a village gathers in the square for its annual lottery.',
}
HUB_FILE = 'p03-the-stories-in-pictures.html'
HUB_TITLE = 'The Stories in Pictures'

def _file(slug): return 'p03-picture-%s.html' % slug
def _q(t): return '‘%s’' % t

def _fig(svg):
    return '<figure class="spic">%s</figure>' % soften(svg)

def _section(sid, title, inner):
    return '<section class="level4" id="%s"><h2 class="hl4">%s</h2>%s</section>' % (sid, E(title), inner)

def _mood(story):
    arc = story.get('arc', {})
    return _section('mood', arc.get('title', 'How the mood changes'),
                    _fig(mood_svg(story).replace('font-size="10"', 'font-size="13"')) + '<p>%s</p>' % E(arc.get('note', '')))

def _scenes(story):
    out = ''
    for sc in story['scenes']:
        tags = ''.join('<span class="spic-tag">%s</span>' % E(story['motif_labels'][m]) for m in sc['motifs'])
        out += ('<div class="spic-scene" id="scene-%d"><p class="spic-meta">Scene %d &middot; %s</p><h3>%s</h3>%s<p>%s</p>'
                '<blockquote>‘%s’</blockquote><p><strong>Look for:</strong> %s</p>%s</div>'
                % (sc['id'], sc['id'], E(sc['time']), E(sc['title']), _fig(scene_svg(sc)), E(sc['caption']),
                   E(sc['quote']), E(sc['look']), ('<p class="spic-tags">%s</p>' % tags) if tags else ''))
    return _section('scenes', 'The story, scene by scene', out)

def _route(r):
    items = ''.join('<li><b>%s</b><span>%s</span></li>' % (E(s['label']), E(s['note'])) for s in r['stops'])
    return _section('route', r['title'], '<ol class="spic-route">%s</ol>' % items + ('<p>%s</p>' % E(r['note']) if r.get('note') else ''))

def _compare(c):
    def col(side):
        return '<div class="spic-cmp"><h3>%s</h3><ul>%s</ul></div>' % (E(side['head']), ''.join('<li>%s</li>' % E(i) for i in side['items']))
    return _section('compare', c['title'], '<div class="spic-cmpwrap">%s%s</div>' % (col(c['left']), col(c['right'])) + ('<p>%s</p>' % E(c['note']) if c.get('note') else ''))

def _web(w):
    return _section('web', w['title'], _fig(web_svg(w)) + ('<p>%s</p>' % E(w['note']) if w.get('note') else ''))

def _map():
    pair = '<div class="spic-pair"><div><p class="spic-meta">Morning</p>%s</div><div><p class="spic-meta">The end</p>%s</div></div>' % (
        _fig(square_svg(0)), _fig(square_svg(1)))
    return _section('square', 'The square', pair + '<p>The boys have put the stones in one corner, and the men keep away from them. At the end, the crowd that kept its distance from the box closes in.</p>')

def _funnel(story):
    out = ''
    for stage in story['funnel']:
        out += '<div class="spic-stage"><h3>%s</h3>' % E(stage['head'])
        for i, st in enumerate(stage['steps']):
            out += '<div class="spic-fstep" style="width:%d%%"><b>%s</b><span>%s</span></div>' % (100 - i * 30, E(st['label']), E(st['detail']))
        out += '</div>'
    return _section('draw', 'How the draw works', out)

def _chars(story):
    cards = ''.join('<div class="spic-char"><p class="spic-meta">%s</p><h3>%s</h3><p>%s</p><p class="spic-notice"><strong>Notice:</strong> %s</p></div>'
                    % (E(c['group']), E(c['name']), E(c['facts']), E(c['notice'])) for c in story['characters'])
    return _section('characters', 'Who is who', '<div class="spic-chars">%s</div>' % cards)

def _motifs(story):
    sc = story['scenes']
    head = '<tr><th scope="col">Motif</th>' + ''.join('<th scope="col">%d</th>' % s['id'] for s in sc) + '</tr>'
    rows = ''.join('<tr><th scope="row">%s</th>' % E(lab) + ''.join('<td>%s</td>' % ('<span class="spic-dot" aria-label="present">&#9679;</span>' if k in s['motifs'] else '') for s in sc) + '</tr>'
                   for k, lab in story['motif_labels'].items())
    return _section('motifs', 'Motifs across the scenes', '<p>Where each repeated image or idea appears. The numbers are the scenes.</p><table class="spic-motifs"><thead>%s</thead><tbody>%s</tbody></table>' % (head, rows))

def story_page(story, k, total, part_file, part_title, part_num):
    parts = [('mood', story.get('arc', {}).get('title', 'How the mood changes')), ('scenes', 'The story, scene by scene')]
    body = _mood(story) + _scenes(story)
    if 'map' in story.get('extras', []): body += _map(); parts.append(('square', 'The square'))
    if 'funnel' in story.get('extras', []): body += _funnel(story); parts.append(('draw', 'How the draw works'))
    for key, fn, tkey in (('route', _route, 'route'), ('compare', _compare, 'compare'), ('web', _web, 'web')):
        if story.get(key): body += fn(story[key]); parts.append((tkey, story[key]['title']))
    body += _chars(story); parts.append(('characters', 'Who is who'))
    body += _motifs(story); parts.append(('motifs', 'Motifs across the scenes'))
    toc = '<details class="page-toc" open><summary>On this page</summary><ul>%s</ul></details>' % ''.join(
        '<li class="lvl2"><a href="#%s">%s</a></li>' % (i, E(t)) for i, t in parts)
    note = ('<div class="note-card"><p><strong>Content note.</strong> %s</p></div>' % E(story['note'])) if story.get('note') else ''
    crumb = ('<div class="part-label"><a href="%s">Part %d: %s</a> &rsaquo; <a href="%s">%s</a><span class="ch-pos">Story %d of %d</span></div>'
             % (part_file, part_num, E(part_title), HUB_FILE, HUB_TITLE, k, total))
    return ('%s<section class="level3 spic-page" id="%s"><h1>%s in Pictures</h1>%s<p>%s</p>%s%s'
            '<p class="spic-foot">The short quoted phrases are word-for-word from the text. Captions and notes are paraphrased.</p></section>'
            % (crumb, story['slug'], E(_q(story['title'])), toc, E(story['lede']), note, body))

def build(data_dir, part_file, part_title, part_num):
    """Returns the hub page (with a __CHPOS__ placeholder) and the twelve story pages, in reading order."""
    stories = [json.load(open(os.path.join(data_dir, s + '.json'), encoding='utf-8')) for s in ORDER]
    pages = [{'file': _file(s['slug']), 'title': '%s in Pictures' % _q(s['title']),
              'html': story_page(s, k, len(stories), part_file, part_title, part_num)} for k, s in enumerate(stories, 1)]
    cards = ''.join('<a class="ch-card" href="%s"><span class="ch-num">%d</span><span>%s<small>%s</small></span></a>'
                    % (_file(s['slug']), k, E(_q(s['title'])), E(BLURB[s['slug']] + (' (content note)' if s.get('note') else ''))) for k, s in enumerate(stories, 1))
    hub = ('<div class="part-label"><a href="%s">Part %d: %s</a><span class="ch-pos">__CHPOS__</span></div>'
           '<section class="level3" id="the-stories-in-pictures"><h1>%s</h1>'
           '<p>Each of the twelve stories on the study list, told in pictures, one scene at a time, in the order it happens. '
           'Use these pages after you have read a story and its Story Study Guide: they show the shape of the story at a glance, and make its mood, characters and repeated images easy to see.</p>'
           '<p>Every page has a mood chart, the story scene by scene (one quoted phrase for each scene), a diagram that suits that story, a guide to the characters and a grid of motifs.</p>'
           '<div class="note-card"><p>The short quoted phrases are word-for-word from the text. Captions and notes are paraphrased. Some stories carry a content note at the top of the page.</p></div>'
           '<h2 class="in-part-head">The stories</h2><div class="ch-list">%s</div></section>'
           % (part_file, part_num, E(part_title), HUB_TITLE, cards))
    return {'hub_file': HUB_FILE, 'hub_title': HUB_TITLE, 'hub_html': hub, 'pages': pages}
