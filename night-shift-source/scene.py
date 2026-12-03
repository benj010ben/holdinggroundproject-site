"""Hero pixel scene: a snowy Durango street at night, one lit door.

Emits an inline SVG (96 x 54 cells). Static layers are merged into horizontal
runs; animated layers (snowfall, flickering windows, the door's light spill)
are separate groups driven by CSS in site.css. Everything holds still under
prefers-reduced-motion.
"""
import random

W, H = 96, 54
GROUND = 44

PAL = dict(sky1='#070B1A', sky2='#0B1230', sky3='#111B45', moon='#EEF1FF', mtn='#0A1028', cap='#39447A',
           bldg='#0D1433', bldg2='#101840', winoff='#18214F', winlit='#3E4A86', frame='#070B1A',
           door='#C8FF2E', snow='#27305E', snow2='#1F2750', spill='#6D8A2A', car='#050811',
           carwin='#1A2350', tire='#000000', flake='#AEB6DE', flicker='#6A78C4')

DOOR_X0, DOOR_X1, DOOR_Y0 = 67, 71, 37


def _grid():
    rnd = random.Random(11)
    g = [[PAL['sky1']] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            if y < 12:
                c = PAL['sky1']
            elif y < 14:
                c = PAL['sky2'] if (x + y) % 2 == 0 else PAL['sky1']
            elif y < 22:
                c = PAL['sky2']
            elif y < 24:
                c = PAL['sky3'] if (x + y) % 2 == 0 else PAL['sky2']
            else:
                c = PAL['sky3']
            g[y][x] = c
    for y in range(H):
        for x in range(W):
            if (x - 82) ** 2 + (y - 8) ** 2 <= 9:
                g[y][x] = PAL['moon']
    peaks = [(8, 22), (21, 26), (33, 20), (50, 25), (63, 21), (78, 27), (91, 23)]
    for x in range(W):
        top = int(min(py + abs(x - px) * 0.9 for px, py in peaks + [(x, 40)]))
        for y in range(top, GROUND):
            g[y][x] = PAL['mtn']
        if top < 26:
            for y in range(top, min(top + 2, GROUND)):
                g[y][x] = PAL['cap']
    windows = []
    for i, (x0, x1, top) in enumerate([(52, 62, 33), (63, 74, 29), (75, 88, 31), (89, 96, 35)]):
        col = PAL['bldg'] if i % 2 == 0 else PAL['bldg2']
        for y in range(top, GROUND):
            for x in range(x0, x1):
                g[y][x] = col
        for x in range(x0, x1):
            g[top][x] = PAL['cap']
        for wy in range(top + 2, 41, 3):
            for wx in range(x0 + 1, x1 - 1, 3):
                if wx + 1 < x1 - 1:
                    lit = rnd.random() < 0.08
                    c = PAL['winlit'] if lit else PAL['winoff']
                    g[wy][wx] = g[wy][wx + 1] = c
                    if not lit:
                        windows.append((wx, wy))
    for y in range(DOOR_Y0 - 1, GROUND):
        for x in range(DOOR_X0 - 1, DOOR_X1 + 1):
            g[y][x] = PAL['frame']
    for y in range(DOOR_Y0, GROUND):
        for x in range(DOOR_X0, DOOR_X1):
            g[y][x] = PAL['door']
    g[40][DOOR_X1 - 1] = PAL['frame']
    for y in range(GROUND, H):
        for x in range(W):
            g[y][x] = PAL['snow'] if (y + x * 3) % 7 else PAL['snow2']
    car = ["....XXXXXXXX....", "...XWWXXXXWWX...", ".XXXXXXXXXXXXXX.", "XXXXXXXXXXXXXXXX", ".XOOX......XOOX."]
    for r, row in enumerate(car):
        for c, ch in enumerate(row):
            x, y = 30 + c, 40 + r
            if ch in 'XWO':
                g[y][x] = PAL[{'X': 'car', 'W': 'carwin', 'O': 'tire'}[ch]]
    for c in range(4, 12):
        g[39][30 + c] = PAL['cap']
    return g, windows


def _runs(cells):
    """cells: dict (x,y)->color. Merge horizontal runs of equal color."""
    out = []
    rows = {}
    for (x, y), c in cells.items():
        rows.setdefault(y, {})[x] = c
    for y in sorted(rows):
        xs = sorted(rows[y])
        i = 0
        while i < len(xs):
            x0, c = xs[i], rows[y][xs[i]]
            j = i
            while j + 1 < len(xs) and xs[j + 1] == xs[j] + 1 and rows[y][xs[j + 1]] == c:
                j += 1
            out.append(f'<rect x="{x0}" y="{y}" width="{xs[j] - x0 + 1}" height="1" fill="{c}"/>')
            i = j + 1
    return ''.join(out)


def scene_svg(css_class='scene', flakes=46, label=None):
    g, windows = _grid()
    base = {(x, y): g[y][x] for y in range(H) for x in range(W)}
    # light spill on the snow (animated group)
    spill = {}
    for y in range(GROUND, H):
        spread = (y - GROUND) // 2 + 1
        for x in range(DOOR_X0 - spread, DOOR_X1 + spread):
            if 0 <= x < W and ((x + y) % 2 == 0 or abs(x - (DOOR_X0 + DOOR_X1) / 2) < spread - 1):
                spill[(x, y)] = PAL['spill']
    rnd = random.Random(5)
    # flickering windows
    picks = rnd.sample(windows, 6)
    flick = []
    for k, (wx, wy) in enumerate(picks):
        dur = 11 + (k * 3) % 9
        delay = -(k * 2.7)
        flick.append(f'<rect class="w" x="{wx}" y="{wy}" width="2" height="1" fill="{PAL["flicker"]}" '
                     f'style="--d:{dur}s;--dl:{delay:.1f}s"/>')
    # snowfall
    fl = []
    for k in range(flakes):
        x = rnd.randrange(W)
        y = rnd.randrange(0, GROUND)
        dur = rnd.choice([6, 7, 8, 9, 10, 11])
        delay = -round(rnd.random() * dur, 1)
        fl.append(f'<rect class="f" x="{x}" y="{y}" width="1" height="1" fill="{PAL["flake"]}" '
                  f'style="--y:{y};--d:{dur}s;--dl:{delay}s"/>')
    aria = f' role="img" aria-label="{label}"' if label else ' aria-hidden="true" focusable="false"'
    return (f'<svg class="{css_class}" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice" '
            f'shape-rendering="crispEdges"{aria}>'
            f'<g>{_runs(base)}</g>'
            f'<g class="spill">{_runs(spill)}</g>'
            f'<g class="wins">{"".join(flick)}</g>'
            f'<g class="snow">{"".join(fl)}</g></svg>')


def door_svg(size=26, fg='#C8FF2E', bg='#070B1A', cls='door-mark'):
    rows = ["XXXXX", "X...X", "X...X", "X...X", "X..XX", "X...X", "X...X"]
    r = [f'<rect width="5" height="7" fill="{bg}"/>']
    for y, row in enumerate(rows):
        x = 0
        while x < 5:
            if row[x] == 'X':
                x1 = x
                while x1 < 5 and row[x1] == 'X':
                    x1 += 1
                r.append(f'<rect x="{x}" y="{y}" width="{x1 - x}" height="1" fill="{fg}"/>')
                x = x1
            else:
                x += 1
    w = round(size * 5 / 7)
    return (f'<svg class="{cls}" viewBox="0 0 5 7" width="{w}" height="{size}" shape-rendering="crispEdges" '
            f'aria-hidden="true" focusable="false">' + ''.join(r) + '</svg>')


def favicon_svg():
    """9x9 tile: the door centered on ink."""
    rows = ["XXXXX", "X...X", "X...X", "X...X", "X..XX", "X...X", "X...X"]
    r = ['<rect width="9" height="9" fill="#070B1A"/>']
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == 'X':
                r.append(f'<rect x="{x + 2}" y="{y + 1}" width="1" height="1" fill="#C8FF2E"/>')
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 9 9" shape-rendering="crispEdges">'
            + ''.join(r) + '</svg>')


def favicon_grid():
    rows = ["XXXXX", "X...X", "X...X", "X...X", "X..XX", "X...X", "X...X"]
    return [(x + 2, y + 1) for y, row in enumerate(rows) for x, ch in enumerate(row) if ch == 'X']
