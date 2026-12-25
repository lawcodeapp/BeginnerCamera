#!/usr/bin/env python3
"""Builds the site: src/ (pages, lessons, data) -> the .html files GitHub Pages
serves, plus sitemap.xml and llms.txt. Standard library only.

    python3 tools/build.py

Each source file starts with a JSON comment (title, description, slug...). The
body may use {{shot name guide | title | caption}}, {{lines guide}}, {{stores}},
{{num.guides}} and the other fields in values() below. src/site.json says which
stores have version 2.0, so the numbers and labels match what people can install.
"""
import datetime, html, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
from guide_svg import GUIDES, svg  # noqa: E402

URL = 'https://beginnercam.com'
PLAY = 'https://play.google.com/store/apps/details?id=com.reach.beginnercamera'
APPLE = 'https://apps.apple.com/app/id6823768363'
load = lambda p: json.loads((ROOT / 'src' / p).read_text())
SITE, LOOKS, SCENES, ALT = load('site.json'), load('data/looks.json'), load('data/scenes.json'), load('data/photos.json')
ICONS = load('data/icons.json')
NAME = 'Beginner Cam: Aesthetic Camera'
BOTH = SITE['android_2_live'] and SITE['ios_2_live']
SCENE_NAMES = {'people': 'People', 'food': 'Food', 'scenery': 'Scenery', 'city': 'City', 'pets': 'Pets',
               'cafes': 'Cafes', 'concert': 'Concerts', 'camping': 'Camping'}
NEW_LOOKS = {'pocket_05', 'flash_party'}  # 2.0 only
esc = lambda s: html.escape(s, quote=True)
plain = lambda s: html.unescape(re.sub(r'<[^>]+>', '', s)).strip()


def pretty(d):
    d = datetime.date.fromisoformat(d)
    return f'{d:%B} {d.day}, {d.year}'


def img(name, sizes='(max-width: 640px) 45vw, 300px', lazy=True):
    return (f'<img src="/assets/photos/{name}-480.webp" srcset="/assets/photos/{name}-480.webp 480w, '
            f'/assets/photos/{name}-960.webp 960w" sizes="{sizes}" width="480" height="640" alt="{esc(ALT[name])}"'
            + (' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high"') + '>')


def shot(name, guide, title, caption='', lazy=True):
    return (f'<figure class="shot"><div class="shot__print"><div class="shot__photo">{img(name, lazy=lazy)}{svg(guide)}</div></div>'
            f'<figcaption><span><strong>{title}</strong>{caption}</span>'
            f'<button class="switch" type="button" aria-pressed="true" aria-label="Guide lines on this photo">Lines<i></i></button></figcaption></figure>')


def sheet_photo(guide):
    best = {'rule_of_thirds': 'people', 'center_focus': 'pets', 'negative_space': 'cafes', 'layers': 'camping',
            'frame_in_frame': 'camping', 'golden_ratio': 'cafes', 'side_light': 'pets', 'leading_lines': 'cafes',
            'fill_frame': 'food', 'mirror_symmetry': 'cafes', 'lead_room': 'pets', 'eye_line': 'pets',
            'diagonal_flow': 'pets', 'triangle': 'camping', 'pair': 'people', 'rule_of_odds': 'food',
            'golden_spiral': 'people', 'pattern_break': 'city', 'cross_diagonals': 'city', 's_curve': 'camping',
            'split_half': 'cafes', 'l_frame': 'food', 'vanishing_point': 'city', 'head_shoulders': 'people'}
    scenes = GUIDES[guide]['scenes']
    scene = best.get(guide, scenes[0])
    return f'{scene if scene in scenes else scenes[0]}_{guide}'


def store(kind, slug):
    """A store link tagged with the page it is on (never with a person), so the
    stores' own reports show which pages bring downloads."""
    page = slug.replace('guides/', '').replace('index', 'home' if slug == 'index' else 'course')[:36]
    pt = f'&amp;pt={SITE["app_store_pt"]}' if SITE['app_store_pt'] else ''
    href, small, big, label = ((f'{APPLE}?ct=web-{page}{pt}&amp;mt=8', 'Download on the', 'App Store', 'Download Beginner Cam on the App Store') if kind == 'apple'
                               else (f'{PLAY}&amp;referrer=utm_source%3Dwebsite%26utm_medium%3Dweb%26utm_campaign%3D{page}', 'Get it on', 'Google Play', 'Get Beginner Cam on Google Play'))
    return (f'<a class="store" data-store="{kind}" href="{href}" aria-label="{label}">{ICONS[kind]}'
            f'<span><small>{small}</small>{big}</span></a>')


def get(slug):
    """The download block: store buttons, and a QR code on computers."""
    return (f'<div class="get"><div class="stores">{store("apple", slug)}{store("google", slug)}</div>'
            f'<div class="qr">{ICONS["qr"]}<p>On a computer? Scan this with your phone.</p></div></div>')


def midway(meta):
    """After a lesson's first photos: the lesson's lines, on the reader's own camera."""
    return (f'<aside class="tryit tryit--mid dark"><div><p class="tryit__title">{meta.get("mid", "Get these lines on your own camera")}</p>'
            f'<p>Beginner Cam is free to start. No account, no subscription.</p></div>'
            f'<div class="stores">{store("apple", meta["slug"])}{store("google", meta["slug"])}</div></aside>')


def looks_list():
    out = ''
    for i, (k, v) in enumerate((k, v) for k, v in LOOKS.items() if BOTH or k not in NEW_LOOKS):
        on = k == 'warm_gold'
        out += (f'<li><button type="button" aria-pressed="{str(on).lower()}" data-src="/assets/looks/{k}.webp" '
                f'data-alt="The same portrait in the {v["name"]} look"><b>{v["name"]}</b><span>{v["best"]}</span></button></li>')
    return out


def cheat_sheet(level):
    out = ''
    poses = {'full_body', 'waist_up', 'selfie', 'two_people', 'sitting', 'walking', 'group'}
    for k, g in GUIDES.items():
        if (level == 'pose') == (k in poses) and (level == 'pose' or g['level'] == level):
            p = sheet_photo(k)
            out += (f'<li><div class="frame"><img src="/assets/photos/{p}-240.webp" width="240" height="320" loading="lazy" '
                    f'alt="Example of {g["name"].lower()}: {esc(ALT.get(p) or g["tip"])}">{svg(k)}</div>'
                    f'<h3>{g["name"]}</h3><p>{g["tip"].rstrip(".")}.</p></li>')
    return f'<ul class="sheet">{out}</ul>'


def values(slug='index'):
    v2 = {'guides': '37', 'looks': '22', 'examples': '127', 'people': '22 guides for people (seven of them poses) and 15 for each other scene',
          'free_guides': 'Two per scene, four for people'}
    v1 = {'guides': '30', 'looks': '20', 'examples': '120', 'people': '15 guides for each scene', 'free_guides': 'Two per scene'}
    num = v2 if BOTH else v1
    if BOTH:
        title, text = 'New in version 2.0', 'The guide now reacts while you move, and it can pick the guide for you.'
    elif SITE['android_2_live']:
        title, text = 'New on Android in 2.0', 'The guide now reacts while you move, and it can pick the guide for you. The iPhone version is next.'
    else:
        title, text = 'Coming in version 2.0', 'The guide will react while you move, and it can pick the guide for you. It arrives on Android first, then iPhone.'
    poses = ('' if BOTH else 'The body outlines are new in version 2.0, on Android now and iPhone next.' if SITE['android_2_live']
             else 'The full set of body outlines arrives in version 2.0.')
    return {**{f'num.{k}': v for k, v in num.items()}, 'stores': get(slug), 'poses': poses, 'midway': midway(PAGES[slug]) if slug in PAGES else '', 'new.title': title, 'new.text': text,
            'looks': looks_list(), 'updated': pretty(SITE['updated']), 'play': PLAY, 'apple': APPLE,
            'sheet.easy': cheat_sheet('easy'), 'sheet.medium': cheat_sheet('medium'),
            'sheet.advanced': cheat_sheet('advanced'), 'sheet.pose': cheat_sheet('pose')}


def expand(body, vals):
    def one(m):
        code = m.group(1).strip()
        if code.startswith('shot '):
            head, *rest = [x.strip() for x in code[5:].split('|')]
            name, guide, *flag = head.split()
            return shot(name, guide, rest[0], rest[1] if len(rest) > 1 else '', lazy='first' not in flag)
        if code.startswith('lines '):
            return svg(code[6:])
        if code.startswith('photo '):
            return img(code[6:], sizes='(max-width: 640px) 118px, 340px')
        if code.startswith('lesson '):
            return lesson_link(code[7:])
        return str(vals[code])
    return re.sub(r'\{\{(.+?)\}\}', one, body, flags=re.S)


def lesson_link(slug):
    m = PAGES['guides/' + slug]
    return (f'<li><a href="/guides/{slug}"><div class="frame"><img src="/assets/photos/{m["og"][1]}-240.webp" width="78" height="104" '
            f'alt="" loading="lazy">{svg(m["og"][2])}</div><div><h3>{m["name"]}</h3><p>{m["short"]}</p></div></a></li>')


ORG = {'@type': 'Organization', '@id': f'{URL}/#org', 'name': 'Beginner Cam', 'alternateName': NAME, 'url': f'{URL}/',
       'logo': {'@type': 'ImageObject', 'url': f'{URL}/assets/icon-512.png', 'width': 512, 'height': 512},
       'sameAs': ['https://www.tiktok.com/@beginnercamapp', 'https://www.instagram.com/beginnercamapp/',
                  'https://www.youtube.com/@Beginnercamapp', 'https://www.facebook.com/beginnercamapp', PLAY,
                  'https://apps.apple.com/us/app/beginner-cam-aesthetic-guide/id6823768363']}


def app_schema(v):
    return {'@type': 'MobileApplication', '@id': f'{URL}/#app', 'name': 'Beginner Cam',
            'alternateName': [NAME, 'Beginner Cam: Aesthetic Guide'], 'url': f'{URL}/',
            'description': 'A composition camera app for iPhone and Android. It draws a guide for the scene over the live camera, '
                           'with an example photo for each guide, and adds film-inspired looks to photos and videos.',
            'operatingSystem': 'iOS 16 or later, Android 8.0 or later', 'applicationCategory': 'MultimediaApplication',
            'applicationSubCategory': 'Photography', 'image': f'{URL}/assets/icon-512.png', 'screenshot': f'{URL}/assets/og/home.jpg',
            'downloadUrl': [APPLE, PLAY], 'isAccessibleForFree': True,
            'inLanguage': ['en', 'ja', 'ko', 'de', 'zh-Hans', 'zh-Hant', 'es', 'fr', 'pt-BR', 'it', 'tr', 'id', 'th', 'vi', 'ar', 'km'],
            'featureList': [f'{v["num.guides"]} composition guides over the live camera', f'{v["num.examples"]} example photos',
                            f'{v["num.looks"]} film-inspired looks', 'Photo, video and Dual (back and front cameras together)',
                            'Non-destructive editing', 'No account, no ads, photos stay on the phone'],
            'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD',
                       'description': 'Free to download. One optional in-app purchase unlocks everything; no subscription.'},
            'publisher': {'@id': f'{URL}/#org'}}


def faq_schema(body):
    qa = re.findall(r'<details[^>]*>\s*<summary>(.*?)</summary>\s*(.*?)</details>', body, re.S)
    return qa and {'@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': plain(q), 'acceptedAnswer': {'@type': 'Answer', 'text': plain(a)}} for q, a in qa]}


def schema(meta, body, vals):
    url = canonical(meta['slug'])
    graph, kind = [], meta.get('kind')
    if kind == 'home':
        graph = [ORG, {'@type': 'WebSite', '@id': f'{URL}/#site', 'name': 'Beginner Cam', 'alternateName': NAME,
                       'url': f'{URL}/', 'inLanguage': 'en', 'publisher': {'@id': f'{URL}/#org'}}, app_schema(vals)]
    if kind == 'about':
        graph = [ORG, app_schema(vals), {'@type': 'AboutPage', 'name': plain(meta['title']), 'url': url, 'about': {'@id': f'{URL}/#app'}}]
    if kind == 'lesson':
        photos = list(dict.fromkeys(re.findall(r'/assets/photos/([a-z_]+)-960\.webp', body)))
        graph.append({'@type': 'Article', 'headline': meta['h1'], 'description': meta['description'], 'mainEntityOfPage': url, 'inLanguage': 'en',
                      'image': [f'{URL}/assets/og/{meta["slug"].split("/")[-1]}.jpg'] + [f'{URL}/assets/photos/{p}-960.webp' for p in photos[:4]],
                      'datePublished': meta['published'], 'dateModified': SITE['updated'],
                      'author': {'@type': 'Organization', 'name': 'Beginner Cam', 'url': f'{URL}/about'},
                      'publisher': ORG, 'isPartOf': {'@type': 'WebPage', 'name': 'Photo composition course', 'url': f'{URL}/guides/'}})
    if kind == 'hub':
        graph.append({'@type': 'CollectionPage', 'name': meta['h1'], 'description': meta['description'], 'url': url, 'publisher': ORG,
                      'mainEntity': {'@type': 'ItemList', 'itemListElement': [
                          {'@type': 'ListItem', 'position': i + 1, 'url': canonical(s), 'name': PAGES[s]['h1']}
                          for i, s in enumerate(LESSONS)]}})
    if kind in ('lesson', 'hub'):
        crumbs = [('Beginner Cam', f'{URL}/'), ('Composition course', f'{URL}/guides/')] + ([(meta['name'], url)] if kind == 'lesson' else [])
        graph.append({'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate(crumbs)]})
    if meta.get('faq') and (f := faq_schema(body)):
        graph.append(f)
    return f'<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)}</script>' if graph else ''


def canonical(slug):
    return URL + '/' + {'index': '', 'guides/index': 'guides/'}.get(slug, slug)


def head(meta, body, vals):
    url, t, d = canonical(meta['slug']), esc(meta['title']), esc(meta['description'])
    og = meta['slug'].split('/')[-1] if meta.get('og') else 'home'
    og = 'home' if meta['slug'] == 'index' else og
    og = 'guides' if meta['slug'] == 'guides/index' else og
    robots = 'noindex' if meta.get('noindex') else 'index, follow, max-image-preview:large, max-snippet:-1'
    return f'''<!doctype html>
<!-- Built by tools/build.py from src/. Edit there, not here. -->
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{t}</title>
<meta name="description" content="{d}">
<meta name="robots" content="{robots}">
{'' if meta.get('noindex') else f'<link rel="canonical" href="{url}">'}
<meta name="theme-color" content="#0c0c0b">
<meta name="apple-itunes-app" content="app-id=6823768363">
<meta property="og:type" content="{'article' if meta.get('kind') == 'lesson' else 'website'}">
<meta property="og:site_name" content="Beginner Cam">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{URL}/assets/og/{og}.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(meta.get('h1', NAME))}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/assets/favicon-96.png" sizes="96x96" type="image/png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="preload" href="/assets/fonts/archivo.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/css/site.css">
<script>document.documentElement.classList.add('js')</script>
{schema(meta, body, vals)}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
'''


BRAND = '<a class="brand" href="/"><img src="/assets/icon.webp" alt="" width="32" height="32">Beginner Cam</a>'


def header(slug):
    cur = lambda s: ' aria-current="page"' if slug == s else ''
    return f'''<header class="top"><div class="wrap top__in">{BRAND}
<nav aria-label="Main"><a href="/#how">How it works</a><a href="/#looks">Film looks</a><a href="/#pro">Free and Pro</a><a href="/guides/" data-keep{cur('guides/index')}>Course</a><a href="/support"{cur('support')}>Support</a></nav>
<a class="btn btn--small" data-get href="/download">Get the app</a></div></header>
'''


SOCIAL = [('TikTok', 'https://www.tiktok.com/@beginnercamapp'), ('Instagram', 'https://www.instagram.com/beginnercamapp/'),
          ('YouTube', 'https://www.youtube.com/@Beginnercamapp'), ('Facebook', 'https://www.facebook.com/beginnercamapp')]


def footer():
    li = lambda items: ''.join(f'<li><a href="{h}">{t}</a></li>' for t, h in items)
    popular = [(PAGES['guides/' + s]['name'], '/guides/' + s) for s in
               ('rule-of-thirds-iphone', 'camera-grid-iphone-android', 'photos-of-people-phone', 'composition-cheat-sheet')]
    social = ''.join(f'<li><a href="{h}" rel="me noopener">{t}</a></li>' for t, h in SOCIAL)
    return f'''<footer class="foot"><div class="wrap"><div class="foot__in">
<div>{BRAND}<p>The camera that shows you where everything goes. For iPhone and Android.</p></div>
<nav aria-labelledby="f1"><h2 id="f1">Composition course</h2><ul>{li([('All lessons', '/guides/')] + popular)}</ul></nav>
<nav aria-labelledby="f2"><h2 id="f2">Beginner Cam</h2><ul>{li([('About', '/about'), ('Support', '/support'), ('Privacy Policy', '/privacy'), ('Terms of Use', '/terms')])}</ul></nav>
<nav aria-labelledby="f3"><h2 id="f3">Follow</h2><ul>{social}</ul></nav></div>
<div class="foot__legal"><p>The example photos on this site were made with AI to show each layout clearly. They were not taken with Beginner Cam.</p>
<p>© 2026 Beginner Cam. Apple and App Store are trademarks of Apple Inc. Google Play and Android are trademarks of Google LLC. Galaxy is a trademark of Samsung Electronics.</p></div></div></footer>
<div class="bar"><div><strong>Beginner Cam</strong><span>Free to start. No account.</span></div><a class="btn btn--small" data-get href="/download">Get the app</a></div>
<script src="/js/site.js" defer></script>
</body>
</html>
'''


def lesson(meta, body):
    # The first photos are the moment the reader wants the lines: offer the app there.
    first = re.search(r'<div class="shots">.*?</div>\n', body, re.S)
    if first and '{{midway}}' not in body:
        body = body[:first.end()] + midway(meta) + body[first.end():]
    related = ''.join('{{lesson %s}}' % s for s in meta['related'])
    wide = 'article article--sheet' if meta.get('sheet') else 'article article--wide'
    return f'''<main id="main"><article class="{wide}">
<p class="crumb"><a href="/guides/">Composition course</a></p>
<h1>{meta['h1']}</h1>
{body}
<aside class="tryit dark"><h2>{meta.get('cta', 'See the lines while you shoot')}</h2><p>{meta.get('ctatext', 'Beginner Cam draws this guide over your live camera, beside an example photo of the same scene. Free to start. Pay once. No subscription.')}</p>{{{{stores}}}}</aside>
<section class="noprint" aria-labelledby="next"><h2 id="next">Next lessons</h2><ul class="lessons">{related}</ul></section>
</article></main>
'''


# Pages still written by hand in the root, with the date each last changed.
# A file for one of them in src/pages/ takes over.
KEPT = {'support': '2026-11-08', 'privacy': '2026-12-17', 'terms': '2026-11-18'}
PAGES, BODIES = {}, {}
for f in sorted((ROOT / 'src').rglob('*.html')):
    m = re.match(r'<!--(\{.*?\})-->\s*(.*)', f.read_text(), re.S)
    meta = json.loads(m.group(1))
    PAGES[meta['slug']], BODIES[meta['slug']] = meta, m.group(2)
LESSONS = [s for s in load('data/course.json') if s in PAGES]


def main():
    for slug, meta in PAGES.items():
        vals, body = values(slug), BODIES[slug]
        if meta.get('kind') == 'lesson':
            body = lesson(meta, body.replace('</p>', '</p>\n<p class="stamp">Updated {{updated}} by the maker of Beginner Cam</p>', 1))
        body = expand(expand(body, vals), vals)
        page = head(meta, body, vals) + ('' if meta.get('bare') else header(slug)) + body + (
            '</body>\n</html>\n' if meta.get('bare') else footer())
        out = ROOT / f'{slug}.html'
        out.parent.mkdir(exist_ok=True)
        out.write_text(re.sub(r'\n{2,}', '\n', page))
    listed = {s for s, m in PAGES.items() if not m.get('noindex')} | set(KEPT)
    order = ['index', 'guides/index', *LESSONS] + sorted(listed - {'index', 'guides/index', *LESSONS})
    urls = ''
    for s in order:
        meta = PAGES.get(s, {})
        date = meta.get('effective') or (KEPT[s] if s not in PAGES else SITE['updated'])
        pics = f'<image:image><image:loc>{URL}/assets/og/{s.split("/")[-1]}.jpg</image:loc></image:image>' if meta.get('kind') == 'lesson' else ''
        urls += f'  <url><loc>{canonical(s)}</loc><lastmod>{date}</lastmod>{pics}</url>\n'
    (ROOT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
                                      f'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n{urls}</urlset>\n')
    lines = '\n'.join(f'- [{PAGES[s]["h1"]}]({canonical(s)}): {PAGES[s]["description"]}' for s in LESSONS)
    (ROOT / 'llms.txt').write_text(expand((ROOT / 'src/llms.txt').read_text(), {**vals, 'lessons': lines}))
    print(len(PAGES), 'pages')


if __name__ == '__main__':
    main()
