"""Draws a guide's shapes (src/data/guides.json) as SVG, the way the app does:
relative 0-1 coordinates on a 3:4 frame, one light line over a dark one."""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
GUIDES = json.loads((ROOT / 'src/data/guides.json').read_text())
W, H = 300, 400
POSES = {'full_body', 'waist_up', 'selfie', 'two_people', 'sitting', 'walking', 'group', 'head_shoulders'}

n = lambda v: f'{v:.1f}'.rstrip('0').rstrip('.')


def smooth(points):
    """Catmull-Rom through the points, as cubic Beziers (the app's PosePainting)."""
    p = [points[0], *points, points[-1]]
    d = f'M{n(points[0][0])} {n(points[0][1])}'
    for i in range(1, len(p) - 2):
        a, b, c, e = p[i - 1], p[i], p[i + 1], p[i + 2]
        c1 = (b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6)
        c2 = (c[0] - (e[0] - b[0]) / 6, c[1] - (e[1] - b[1]) / 6)
        d += f'C{n(c1[0])} {n(c1[1])} {n(c2[0])} {n(c2[1])} {n(c[0])} {n(c[1])}'
    return d


def corners(x, y, w, h, arm=None):
    a = arm or min(w, h) * .28
    return (f'M{n(x)} {n(y+a)}V{n(y)}H{n(x+a)}M{n(x+w-a)} {n(y)}H{n(x+w)}V{n(y+a)}'
            f'M{n(x+w)} {n(y+h-a)}V{n(y+h)}H{n(x+w-a)}M{n(x+a)} {n(y+h)}H{n(x)}V{n(y+h-a)}')


def paths(guide_id):
    """(path data, dashed) for every shape of a guide."""
    out = []
    for s in GUIDES[guide_id]['shapes']:
        t, dashed = s['type'], bool(s.get('dashed'))
        if t == 'line':
            (x1, y1), (x2, y2) = s['from'], s['to']
            out.append((f'M{n(x1*W)} {n(y1*H)}L{n(x2*W)} {n(y2*H)}', dashed))
        elif t == 'rect':
            x, y, w, h = s['rect']
            out.append((f'M{n(x*W)} {n(y*H)}h{n(w*W)}v{n(h*H)}h{n(-w*W)}z', dashed))
        elif t == 'zone':
            x, y, w, h = s['rect']
            x, y, w, h = x*W, y*H, w*W, h*H
            out.append((corners(x, y, w, h), dashed or s.get('label') == 'Space'))
        elif t == 'circle':
            (cx, cy), r = s['center'], s['radius'] * W
            cx, cy = cx*W, cy*H
            out.append((f'M{n(cx-r)} {n(cy)}a{n(r)} {n(r)} 0 1 0 {n(2*r)} 0a{n(r)} {n(r)} 0 1 0 {n(-2*r)} 0', dashed))
        elif t == 'polyline':
            pts = [(x*W, y*H) for x, y in s['points']]
            curved = guide_id in POSES | {'s_curve', 'golden_spiral'}
            d = smooth(pts) if curved else 'M' + 'L'.join(f'{n(x)} {n(y)}' for x, y in pts)
            out.append((d, dashed))
    return out


def svg(guide_id, cls='lines', title=None):
    solid = ''.join(d for d, dash in paths(guide_id) if not dash)
    dash = ''.join(d for d, dashed in paths(guide_id) if dashed)
    body = ''
    for d, extra in ((solid, ''), (dash, ' stroke-dasharray="7 5"')):
        if d:
            body += f'<path class="u" d="{d}"{extra}/><path class="l" d="{d}"{extra}/>'
    label = f' role="img" aria-label="{title}"' if title else ' aria-hidden="true"'
    return f'<svg class="{cls}" viewBox="0 0 {W} {H}"{label}>{body}</svg>'
