#!/usr/bin/env python3
"""Copies guide geometry, names and look descriptions from the app repo into
src/data/ (run after the app's content changes, then tools/build.py).

    python3 tools/sync_app.py ../../StudioProjects/Beginner_Cam_android
"""
import json, pathlib, re, sys

app = pathlib.Path(sys.argv[1])
out = pathlib.Path(__file__).resolve().parent.parent / 'src/data'
load = lambda p: json.loads((app / p).read_text())
arb = load('lib/l10n/app_en.arb')
text = lambda key: arb[re.sub(r'[._]([a-z0-9])', lambda m: m.group(1).upper(), key)]

guides = {}
for g in load('assets/content/guides.json'):
    shapes = []
    for s in g['shapes']:
        s = dict(s)
        if 'labelKey' in s:
            s['label'] = text(s.pop('labelKey'))
        shapes.append(s)
    guides[g['id']] = {'name': text(g['nameKey']), 'tip': text(g['tipKey']),
                       'level': g['level'], 'shapes': shapes, 'scenes': list(g['examples'])}
looks = {f['id']: {'name': text(f['nameKey']), 'best': text(f['bestForKey']),
                   'intensity': f['defaultIntensity']} for f in load('assets/content/filters.json')}
scenes = {s['id']: {'guides': s['guides'], 'free': s['freeGuides']} for s in load('assets/content/subjects.json')}
for name, data in (('guides', guides), ('looks', looks), ('scenes', scenes)):
    (out / f'{name}.json').write_text(json.dumps(data, indent=1, ensure_ascii=False) + '\n')
print(len(guides), 'guides,', len(looks), 'looks,', len(scenes), 'scenes')
