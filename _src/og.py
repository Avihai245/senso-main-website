"""Link preview (Open Graph) images and tags for every page.

    python3 _src/og.py images   # writes /assets/og/senso-<lang>.jpg (1200x630) from the brand fonts and logo
    python3 _src/og.py tags     # points every page's og:image / twitter:image at its language's picture
    python3 _src/og.py          # both

Needs `pip install pillow fonttools brotli` (Pillow with raqm, for Hebrew and Arabic).
Blog posts keep their own pictures. Pages are matched to a language by their og:locale.
"""
import os
import re
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, 'assets', 'v1', 'fonts')
OUT = os.path.join(ROOT, 'assets', 'og')
SITE = 'https://sensoai.io'
OLD = SITE + '/assets/og-image.png'

LOCALES = {'en_US': 'en', 'es_ES': 'es', 'fr_FR': 'fr', 'de_DE': 'de', 'he_IL': 'he', 'ar_AR': 'ar'}

# Words come from the site itself: the og:title, the hero line and the 7-day trial pill of each homepage.
TEXT = {
    'en': ('Know when your child needs you',
           'Real-time protection from bullying, harassment and dangerous strangers on WhatsApp',
           'Try Senso free for 7 days'),
    'es': ('Sepa cuándo su hijo le necesita',
           'Protección en tiempo real frente al acoso escolar, el hostigamiento y desconocidos peligrosos en WhatsApp',
           'Pruebe Senso gratis durante 7 días'),
    'fr': ('Sachez quand votre enfant a besoin de vous',
           'Une protection en temps réel contre le harcèlement et les inconnus dangereux sur WhatsApp',
           'Essayez Senso gratuitement pendant 7 jours'),
    'de': ('Wissen, wann Ihr Kind Sie braucht',
           'Schutz in Echtzeit vor Mobbing, Belästigung und gefährlichen Fremden auf WhatsApp',
           'Testen Sie Senso 7 Tage kostenlos'),
    'he': ('לדעת מתי הילד שלך צריך אותך',
           'הגנה בזמן אמת מפני בריונות, הטרדות וזרים מסוכנים ב-WhatsApp',
           'נסו את Senso חינם ל-7 ימים'),
    'ar': ('اعرف متى يحتاجك طفلك',
           'حماية فورية من التنمّر والتحرّش والغرباء الخطرين على واتساب',
           'جرّبوا Senso مجانًا لمدة 7 أيام'),
}
ALT = {
    'en': 'Senso: know when your child needs you. Try it free for 7 days.',
    'es': 'Senso: sepa cuándo su hijo le necesita. Pruébelo gratis durante 7 días.',
    'fr': 'Senso : sachez quand votre enfant a besoin de vous. Essai gratuit de 7 jours.',
    'de': 'Senso: wissen, wann Ihr Kind Sie braucht. 7 Tage kostenlos testen.',
    'he': 'Senso: לדעת מתי הילד שלך צריך אותך. נסו חינם ל-7 ימים.',
    'ar': 'Senso: اعرف متى يحتاجك طفلك. جرّبوه مجانًا لمدة 7 أيام.',
}

W, H = 1200, 630
INDIGO, VIOLET, MAGENTA, CORAL, DEEP = (59, 42, 168), (109, 63, 217), (177, 59, 201), (232, 97, 63), (46, 42, 158)


def img_url(lang):
    return '%s/assets/og/senso-%s.jpg' % (SITE, lang)


# ---------------------------------------------------------------- images

def _fonts(tmp):
    from fontTools.ttLib import TTFont
    from fontTools.merge import Merger

    def ttf(name):
        dst = os.path.join(tmp, name.replace('.woff2', '.ttf'))
        f = TTFont(os.path.join(FONTS, name))
        f.flavor = None
        f.save(dst)
        return dst

    out = {'latin': ttf('inter-tight-latin-wght-normal.woff2')}
    for script in ('hebrew', 'arabic'):
        for w in ('500', '700'):
            parts = [ttf('ibm-plex-sans-%s-%s-%s-normal.woff2' % (script, s, w)) for s in (script, 'latin')]
            dst = os.path.join(tmp, 'plex-%s-%s.ttf' % (script, w))
            Merger().merge(parts).save(dst)
            out['%s%s' % (script, w)] = dst
    return out


def _font(paths, lang, size, bold):
    from PIL import ImageFont
    if lang in ('he', 'ar'):
        key = ('hebrew' if lang == 'he' else 'arabic') + ('700' if bold else '500')
        return ImageFont.truetype(paths[key], size, layout_engine=ImageFont.Layout.RAQM)
    f = ImageFont.truetype(paths['latin'], size, layout_engine=ImageFont.Layout.RAQM)
    f.set_variation_by_axes([800 if bold else 500])
    return f


def _wrap(draw, text, font, width, direction):
    lines, cur = [], ''
    for word in text.split():
        test = (cur + ' ' + word).strip()
        if cur and draw.textlength(test, font=font, direction=direction) > width:
            lines.append(cur)
            cur = word
        else:
            cur = test
    lines.append(cur)
    if len(lines) == 2:  # balance two lines, so no single word hangs on the second
        words = text.split()
        best = min(range(1, len(words)),
                   key=lambda i: max(draw.textlength(' '.join(words[:i]), font=font, direction=direction),
                                     draw.textlength(' '.join(words[i:]), font=font, direction=direction)))
        lines = [' '.join(words[:best]), ' '.join(words[best:])]
    return lines


def _fit(draw, paths, lang, text, size, min_size, width, max_lines, bold, direction):
    while True:
        font = _font(paths, lang, size, bold)
        lines = _wrap(draw, text, font, width, direction)
        if len(lines) <= max_lines or size <= min_size:
            return font, lines
        size -= 2


def _background():
    from PIL import Image, ImageDraw, ImageFilter
    import numpy as np
    x = np.linspace(0, 1, W)[None, :]
    y = np.linspace(0, 1, H)[:, None]
    t = np.clip(0.75 * x + 0.25 * y, 0, 1)[..., None]
    stops = [(0.0, DEEP), (0.55, VIOLET), (1.0, MAGENTA)]
    rgb = np.zeros((H, W, 3))
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        k = np.clip((t - a) / (b - a), 0, 1)
        seg = (t >= a) & (t <= b)
        rgb = np.where(seg, np.array(ca) * (1 - k) + np.array(cb) * k, rgb)
    bg = Image.fromarray(rgb.astype('uint8'), 'RGB')
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    g = ImageDraw.Draw(glow)
    g.ellipse((780, 330, 1380, 860), fill=CORAL + (120,))
    g.ellipse((-260, -300, 420, 260), fill=(255, 255, 255, 46))
    glow = glow.filter(ImageFilter.GaussianBlur(110))
    bg = Image.alpha_composite(bg.convert('RGBA'), glow)
    return bg


def _logo_pill():
    """White pill with the Senso mark and wordmark, cut from the original brand picture."""
    from PIL import Image, ImageDraw
    src = Image.open(os.path.join(ROOT, 'assets', 'og-image.png')).convert('RGB')
    mark = Image.open(os.path.join(ROOT, 'assets', 'senso-mark.png')).convert('RGBA')
    word = src.crop((336, 440, 864, 550))
    wh = 50
    word = word.resize((round(word.width * wh / word.height), wh), Image.LANCZOS)
    mh = 62
    mark = mark.resize((round(mark.width * mh / mark.height), mh), Image.LANCZOS)
    pad, gap, ph = 30, 14, 86
    pw = pad + mark.width + gap + word.width + pad
    pill = Image.new('RGBA', (pw, ph), (0, 0, 0, 0))
    mask = Image.new('L', (pw, ph), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, pw - 1, ph - 1), radius=ph // 2, fill=255)
    pill.paste(Image.new('RGBA', (pw, ph), (255, 255, 255, 255)), (0, 0), mask)
    pill.alpha_composite(mark, (pad, (ph - mh) // 2))
    pill.paste(word, (pad + mark.width + gap, (ph - wh) // 2 + 2))
    pill.putalpha(mask)
    return pill


def render(lang, paths):
    from PIL import Image, ImageDraw, ImageFilter
    head, sub, trial = TEXT[lang]
    rtl = lang in ('he', 'ar')
    d = 'rtl' if rtl else 'ltr'
    im = _background()
    draw = ImageDraw.Draw(im)

    pill = _logo_pill()
    hf, hl = _fit(draw, paths, lang, head, 78, 56, 1000, 2, True, d)
    sf, sl = _fit(draw, paths, lang, sub, 34, 26, 940, 2, False, d)
    tf = _font(paths, lang, 30, True)

    def lh(f):
        a, b = f.getmetrics()
        return a + b

    hlh, slh = round(lh(hf) * 1.02), round(lh(sf) * 1.15)
    tw = draw.textlength(trial, font=tf, direction=d)
    th = lh(tf) + 28
    gap1, gap2, gap3 = 34, 22, 34
    total = pill.height + gap1 + hlh * len(hl) + gap2 + slh * len(sl) + gap3 + th
    y = (H - total) // 2

    shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(((W - pill.width) // 2, y + 8, (W + pill.width) // 2, y + 8 + pill.height),
                                             radius=pill.height // 2, fill=(20, 10, 60, 90))
    im = Image.alpha_composite(im, shadow.filter(ImageFilter.GaussianBlur(14)))
    im.alpha_composite(pill, ((W - pill.width) // 2, y))
    draw = ImageDraw.Draw(im)
    y += pill.height + gap1

    for line in hl:
        w = draw.textlength(line, font=hf, direction=d)
        draw.text(((W - w) / 2, y), line, font=hf, fill=(255, 255, 255), direction=d)
        y += hlh
    y += gap2
    for line in sl:
        w = draw.textlength(line, font=sf, direction=d)
        draw.text(((W - w) / 2, y), line, font=sf, fill=(255, 255, 255, 225), direction=d)
        y += slh
    y += gap3

    bw = tw + 64
    x0 = (W - bw) / 2
    draw.rounded_rectangle((x0, y, x0 + bw, y + th), radius=th / 2, fill=(255, 255, 255))
    draw.text(((W - tw) / 2, y + 14), trial, font=tf, fill=INDIGO, direction=d)

    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, 'senso-%s.jpg' % lang)
    im.convert('RGB').save(path, 'JPEG', quality=88, optimize=True, progressive=True)
    return path


def images():
    with tempfile.TemporaryDirectory() as tmp:
        paths = _fonts(tmp)
        for lang in TEXT:
            p = render(lang, paths)
            print('wrote', os.path.relpath(p, ROOT), os.path.getsize(p) // 1024, 'KB')


# ---------------------------------------------------------------- tags

def _esc(s):
    return s.replace('&', '&amp;').replace('"', '&quot;').replace('<', '&lt;').replace('>', '&gt;')


def patch_html(html):
    """Return html with og:image/twitter:image set to its language's picture (not for blog pictures)."""
    m = re.search(r'<meta property="og:locale" content="([a-z]{2}_[A-Z]{2})"', html)
    lang = LOCALES.get(m.group(1)) if m else None
    if not lang or OLD not in html and img_url(lang) not in html:
        return html
    new = img_url(lang)
    html = html.replace(OLD, new)
    # drop extras from an earlier run, then add them once after og:image:height
    html = re.sub(r'\n?<meta property="og:image:(?:secure_url|type|alt)" content="[^"]*">', '', html)
    html = re.sub(r'\n?<meta name="twitter:image:alt" content="[^"]*">', '', html)
    extra = ('\n<meta property="og:image:secure_url" content="%s">'
             '\n<meta property="og:image:type" content="image/jpeg">'
             '\n<meta property="og:image:alt" content="%s">') % (new, _esc(ALT[lang]))
    html = re.sub(r'(<meta property="og:image:height" content="630">)', lambda x: x.group(1) + extra, html, count=1)
    html = re.sub(r'(<meta name="twitter:image" content="[^"]*">)',
                  lambda x: x.group(1) + '\n<meta name="twitter:image:alt" content="%s">' % _esc(ALT[lang]), html, count=1)
    return tags_first(html)


SOCIAL = re.compile(r'<meta (?:property="og:[a-z:_]+"|name="twitter:[a-z:_]+") content="[^"]*"\s*/?>')
CHARSET = re.compile(r'<meta charset="[^"]*"\s*/?>')


def tags_first(html):
    """Put the og:/twitter: tags right after <meta charset>, ahead of scripts and styles,
    so a preview reader that only looks at the start of the page still finds them."""
    end = html.find('</head>')
    cs = CHARSET.search(html)
    if end < 0 or not cs or cs.start() > end:
        return html
    head = html[:end]
    found = SOCIAL.findall(head)
    if not found:
        return html
    rest = re.sub(r'\n?[ \t]*' + SOCIAL.pattern, '', head[cs.end():])
    return head[:cs.end()] + ''.join('\n' + t for t in found) + rest + html[end:]


def tags(root=ROOT):
    n = 0
    for base, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in ('.git', 'node_modules')]
        for f in files:
            if not f.endswith('.html'):
                continue
            p = os.path.join(base, f)
            with open(p, encoding='utf-8') as fh:
                s = fh.read()
            t = patch_html(s)
            if t != s:
                with open(p, 'w', encoding='utf-8') as fh:
                    fh.write(t)
                n += 1
    print('updated', n, 'pages')


if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if what in ('images', 'all'):
        images()
    if what in ('tags', 'all'):
        tags()
