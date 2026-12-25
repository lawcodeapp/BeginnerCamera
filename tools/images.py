#!/usr/bin/env python3
"""Makes the site's images from the app repo's photos, looks and screenshots.

    pip install pillow
    python3 tools/images.py ../../StudioProjects/Beginner_Cam_android

- assets/photos/<scene>_<guide>-{480,960}.webp for every photo named in src/
- assets/photos/<...>-240.webp for the cheat sheet
- assets/looks/<look>.webp: one photo through the app's real LUTs
- assets/app/*.webp: app screens
- assets/og/*.jpg: share images (photo, its guide lines, the page title)

The example photos are AI-made, so each file says so in its IPTC metadata.
"""
import json, pathlib, re, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
APP = pathlib.Path(sys.argv[1])
GUIDES = json.loads((ROOT / 'src/data/guides.json').read_text())
LOOKS = json.loads((ROOT / 'src/data/looks.json').read_text())
AI = ('<?xpacket begin="\ufeff" id="W5M0MpCehiHzreSzNTczkc9d"?><x:xmpmeta xmlns:x="adobe:ns:meta/">'
      '<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"><rdf:Description rdf:about="" '
      'xmlns:Iptc4xmpExt="http://iptc.org/std/Iptc4xmpExt/2008-02-29/" xmlns:photoshop="http://ns.adobe.com/photoshop/1.0/">'
      '<photoshop:Credit>Beginner Cam</photoshop:Credit><Iptc4xmpExt:DigitalSourceType>'
      'http://cv.iptc.org/newscodes/digitalsourcetype/trainedAlgorithmicMedia</Iptc4xmpExt:DigitalSourceType>'
      '</rdf:Description></rdf:RDF></x:xmpmeta><?xpacket end="w"?>').encode()


def save(im, path, quality=76, ai=True):
    path.parent.mkdir(parents=True, exist_ok=True)
    im.convert('RGB').save(path, quality=quality, method=6, **({'xmp': AI} if ai else {}))


def example(name):
    return Image.open(APP / f'assets/examples/{name}.jpg').convert('RGB')


def lut(look_id):
    """The app's 33-step LUT strip (tools/src/lut_strip.dart) as a Pillow table."""
    im = Image.open(APP / f'assets/luts/{look_id}_33.png').convert('RGB')
    px = im.load()
    table = [px[r + b * 33, g] for b in range(33) for g in range(33) for r in range(33)]
    return ImageFilter.Color3DLUT(33, [c / 255 for rgb in table for c in rgb])


def draw_lines(im, guide_id, color=(255, 214, 10)):
    d = ImageDraw.Draw(im)
    w, h = im.size
    pt = lambda p: (p[0] * w, p[1] * h)
    def stroke(points):
        for width, c in ((9, (0, 0, 0)), (4, color)):
            d.line(points, fill=c, width=width, joint='curve')
    for s in GUIDES[guide_id]['shapes']:
        if s['type'] == 'line':
            stroke([pt(s['from']), pt(s['to'])])
        elif s['type'] == 'polyline':
            stroke([pt(p) for p in s['points']])
        elif s['type'] in ('rect', 'zone'):
            x, y, a, b = s['rect']
            stroke([pt(p) for p in ((x, y), (x + a, y), (x + a, y + b), (x, y + b), (x, y))])
        elif s['type'] == 'circle':
            (cx, cy), r = pt(s['center']), s['radius'] * w
            for width, c in ((9, (0, 0, 0)), (4, color)):
                d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=c, width=width)


def font(size, weight=650, width=108):
    f = ImageFont.truetype(str(APP / 'assets/fonts/Archivo-Variable.ttf'), size)
    f.set_variation_by_axes([{b'Weight': weight, b'Width': width}[a['name']] for a in f.get_variation_axes()])
    return f


def og(slug, title, photo, guide):
    im = Image.new('RGB', (1200, 630), (12, 12, 11))
    shot = example(photo).resize((960, 1280))
    draw_lines(shot, guide)
    shot = shot.resize((420, 560), Image.LANCZOS)
    im.paste(shot, (1200 - 420 - 35, 35))
    d = ImageDraw.Draw(im)
    size = 74
    while True:
        f, lines, line = font(size), [], ''
        for word in title.split():
            if d.textlength(f'{line} {word}'.strip(), font=f) > 640:
                lines.append(line); line = word
            else:
                line = f'{line} {word}'.strip()
        lines.append(line)
        if len(lines) <= 4 or size < 44:
            break
        size -= 4
    y = 70
    for line in lines:
        d.text((60, y), line, font=f, fill=(242, 240, 234)); y += size * 1.1
    icon = Image.open(ROOT / 'assets/icon-512.png').convert('RGBA').resize((64, 64), Image.LANCZOS)
    im.paste(icon, (60, 500), icon)
    d.text((142, 514), 'Beginner Cam', font=font(32, 600, 100), fill=(242, 240, 234))
    (ROOT / 'assets/og').mkdir(exist_ok=True)
    im.save(ROOT / f'assets/og/{slug}.jpg', quality=84, optimize=True)


def main():
    scenes = 'people|food|scenery|city|pets|cafes|concert|camping'
    used, share = set(), []
    for f in sorted((ROOT / 'src').rglob('*.html')):
        text = f.read_text()
        used |= set(re.findall(rf'\b((?:{scenes})_[a-z_]+)', text))
        m = re.match(r'<!--(\{.*?\})-->', text, re.S)
        if m and (meta := json.loads(m.group(1))).get('og'):
            slug = {'index': 'home', 'guides/index': 'guides'}.get(meta['slug'], meta['slug'].split('/')[-1])
            share.append((slug, meta['og'][0], meta['og'][1], meta['og'][2]))
    used = {u for u in used if (APP / f'assets/examples/{u}.jpg').exists()}
    for name in sorted(used):
        im = example(name)
        for w, q in ((480, 74), (960, 74)):
            save(im.resize((w, w * 4 // 3), Image.LANCZOS), ROOT / f'assets/photos/{name}-{w}.webp', q)
    for *_, photo, _guide in share:  # lesson list thumbnails
        save(example(photo).resize((240, 320), Image.LANCZOS), ROOT / f'assets/photos/{photo}-240.webp', 70)
    for guide_id, g in GUIDES.items():  # the cheat sheet: the photo sheet_photo() in build.py picks
        from build import sheet_photo
        save(example(sheet_photo(guide_id)).resize((240, 320), Image.LANCZOS),
             ROOT / f'assets/photos/{sheet_photo(guide_id)}-240.webp', 70)
    hero = Image.open(APP / 'assets/samples/people.jpg').convert('RGB')
    for w in (900, 1400):
        save(hero.resize((w, w * 4 // 3), Image.LANCZOS), ROOT / f'assets/photos/hero-{w}.webp', 74)
    base = example('people_side_light').resize((720, 960), Image.LANCZOS)
    save(base, ROOT / 'assets/looks/original.webp')
    for look_id, look in LOOKS.items():
        graded = base.filter(lut(look_id)).convert('RGB')
        save(Image.blend(base, graded, look['intensity']), ROOT / f'assets/looks/{look_id}.webp')
    for name in ('coach', 'cam_thirds', 'suggest', 'handoff', 'collage', 'edit_looks', 'cam_food'):
        im = Image.open(APP / f'listing/play/raw/{name}.png').convert('RGB')
        im = im.crop((0, 118, 1080, 2424)) if im.height > 2400 else im  # no status bar
        save(im.resize((540, 540 * im.height // im.width), Image.LANCZOS), ROOT / f'assets/app/{name}.webp', 78)
    for item in share:
        og(*item)
    print(len(used), 'photos,', len(share), 'share images')


if __name__ == '__main__':
    main()
