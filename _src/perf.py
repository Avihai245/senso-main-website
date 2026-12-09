#!/usr/bin/env python3
"""Page-speed step for the homepages (PageSpeed / Core Web Vitals). Runs at the end of home_v2.build().

Nothing here changes text or layout. It only changes how the same page is delivered:
  - fonts: the same families and weights as before, served from /assets/v1/fonts/ instead of Google Fonts
    (no render-blocking request to another host)
  - Google Analytics: the same settings as /analytics.js, inlined; the gtag library loads after the page has loaded
  - logo: a small WebP instead of the 254x323 PNG
  - footer column titles: h3 instead of h4 (heading order), same look
  - headline: its letters come with the page (a tiny copy of the same font), so the first screen never jumps
Files under /assets/v1/ are cached for a year (customHttp.yml). A changed file must get a NEW name or folder (v2).
"""
import base64
import html
import io
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
V = '/assets/v1'

LATIN = 'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD'
LATIN_EXT = 'U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF'
HEBREW = 'U+0307-0308,U+0590-05FF,U+200C-2010,U+20AA,U+25CC,U+FB1D-FB4F'
ARABIC = ('U+0600-06FF,U+0750-077F,U+0870-088E,U+0890-0891,U+0897-08E1,U+08E3-08FF,U+200C-200E,U+2010-2011,U+204F,U+2E41,'
          'U+FB50-FDFF,U+FE70-FE74,U+FE76-FEFC')
RANGE = {'latin': LATIN, 'latin-ext': LATIN_EXT, 'hebrew': HEBREW, 'arabic': ARABIC}

# family -> (file slug, variable font?, weights, subsets). The same list the Google Fonts link asked for.
FONTS = {
    'Inter': ('inter', True, (400, 500, 600), ('latin-ext', 'latin')),
    'Inter Tight': ('inter-tight', True, (600, 700, 800, 900), ('latin-ext', 'latin')),
    'Heebo': ('heebo', True, (500, 700, 800, 900), ('hebrew', 'latin-ext', 'latin')),
    'IBM Plex Sans Hebrew': ('ibm-plex-sans-hebrew', False, (400, 500, 600, 700), ('hebrew', 'latin-ext', 'latin')),
    'IBM Plex Sans Arabic': ('ibm-plex-sans-arabic', False, (400, 500, 600, 700), ('arabic', 'latin-ext', 'latin')),
}
# Fonts fetched early on each page: the font of the opening paragraph (the headline has its own, see H1).
PRELOAD = {'he': ('ibm-plex-sans-hebrew-hebrew-400-normal',),
           'ar': ('ibm-plex-sans-arabic-arabic-700-normal', 'ibm-plex-sans-arabic-arabic-400-normal')}
PRELOAD_DEFAULT = ('inter-latin-wght-normal',)

# The headline is the largest thing on the first screen. If it is first drawn in a system font and then redrawn in
# ours, its lines wrap differently and the whole first screen jumps (layout shift). So the few letters of the headline
# travel inside the page itself, as a tiny copy of the same font under its own name: lang -> (files, weights used).
# The Arabic headline is drawn in the system's own Arabic font, so it needs nothing.
H1 = {'he': (('heebo-hebrew-wght-normal', 'heebo-latin-wght-normal'), (800, 900))}
H1_DEFAULT = (('inter-tight-latin-wght-normal', 'inter-tight-latin-ext-wght-normal'), (700, 800))
H1_NONE = ('ar',)
H1_DIR = Path(__file__).resolve().parent / 'h1-fonts'

GA_ID = 'G-7BECKVTMK3'
GTAG_TAG = '<script async src="https://www.googletagmanager.com/gtag/js?id=%s"></script>\n' % GA_ID
ANALYTICS_TAG = '<script src="/analytics.js"></script>\n'
GTAG_LATER = ("(function(){function l(){var s=document.createElement('script');s.async=true;"
              "s.src='https://www.googletagmanager.com/gtag/js?id=%s';document.head.appendChild(s)}"
              "if(document.readyState==='complete')l();else addEventListener('load',function(){setTimeout(l,0)})})();" % GA_ID)


def font_css(families):
    out = []
    for fam in families:
        slug, variable, weights, subsets = FONTS[fam]
        for sub in subsets:
            for w in weights:
                f = '%s-%s-wght-normal' % (slug, sub) if variable else '%s-%s-%d-normal' % (slug, sub, w)
                if not (ROOT / V.strip('/') / 'fonts' / (f + '.woff2')).exists():
                    raise SystemExit('missing font file: ' + f)
                out.append("@font-face{font-family:'%s';font-style:normal;font-weight:%d;font-display:swap;"
                           "src:url(%s/fonts/%s.woff2) format('woff2');unicode-range:%s}" % (fam, w, V, f, RANGE[sub]))
    return '\n'.join(out) + '\n'


def h1_font(lang, text):
    """The headline's own font, 'Senso H1': only the characters of this page's headline, cut from the same font files.
    Returns (script, css). The script hands the font to the browser as ready data before the page is drawn
    (a font written as a CSS data: URL is still loaded a moment later, which is too late for the first frame).
    The cut is kept in _src/h1-fonts/<lang>.json and rebuilt (needs fontTools + brotli) only when the headline gets
    a character it did not have. Without JavaScript the headline simply uses its normal font."""
    files, weights = H1.get(lang, H1_DEFAULT)
    chars = ''.join(sorted(set(text) | {' '}))
    cache = H1_DIR / (lang + '.json')
    data = json.loads(cache.read_text(encoding='utf-8')) if cache.exists() else None
    if not (data and set(chars) <= set(data['chars']) and data['files'] == list(files) and data['weights'] == list(weights)):
        try:
            from fontTools import subset
            from fontTools.ttLib import TTFont
            import brotli  # noqa: F401  (woff2)
        except ImportError:
            raise SystemExit('%s: the headline changed, so its font must be rebuilt: pip install fonttools brotli' % lang)
        left, faces = set(chars), []
        for name in files:
            path = ROOT / V.strip('/') / 'fonts' / (name + '.woff2')
            have = sorted(c for c in left if ord(c) in TTFont(path).getBestCmap())
            if not have:
                continue
            left -= set(have)
            font = TTFont(path)  # all weights are kept, so the outlines stay exactly those of the full font
            opt = subset.Options()
            opt.layout_features = ['kern', 'liga', 'calt', 'ccmp', 'locl', 'mark', 'mkmk']
            opt.name_IDs = [1, 2]
            opt.notdef_outline = True
            sub = subset.Subsetter(opt)
            sub.populate(text=''.join(have))
            sub.subset(font)
            buf = io.BytesIO()
            font.flavor = 'woff2'
            font.save(buf)
            faces.append({'range': ','.join('U+%X' % ord(c) for c in have), 'woff2': base64.b64encode(buf.getvalue()).decode()})
        if left:
            raise SystemExit('%s: headline characters missing from %r: %r' % (lang, files, sorted(left)))
        data = {'chars': chars, 'files': list(files), 'weights': list(weights), 'faces': faces}
        H1_DIR.mkdir(exist_ok=True)
        cache.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
    script = ("<script>(function(){try{[%s].forEach(function(f){var b=atob(f[1]),u=new Uint8Array(b.length),i=0;"
              "for(;i<b.length;i++)u[i]=b.charCodeAt(i);"
              "document.fonts.add(new FontFace('Senso H1',u.buffer,{weight:'%d %d',unicodeRange:f[0]}))})}catch(e){}})();</script>\n"
              % (','.join("['%s','%s']" % (f['range'], f['woff2']) for f in data['faces']), weights[0], weights[1]))
    return script, ".sn-h1{font-family:'Senso H1',var(--fh)}\n"


def analytics_inline():
    js = (ROOT / 'analytics.js').read_text(encoding='utf-8')
    js = re.sub(r'/\*.*?\*/', '', js, flags=re.S).strip()
    if 'gtag(' not in js or '</script' in js:
        raise SystemExit('analytics.js: unexpected content')
    return '<script>' + js + '\n' + GTAG_LATER + '</script>\n'


def optimize(s, lang):
    # ---------- fonts: same families, from our own host ----------
    link = re.search(r'<link rel="preconnect" href="https://fonts\.googleapis\.com">'
                     r'<link rel="preconnect" href="https://fonts\.gstatic\.com" crossorigin>\n'
                     r'<link href="https://fonts\.googleapis\.com/css2\?([^"]*)" rel="stylesheet">\n', s)
    if not link:
        raise SystemExit('%s: Google Fonts link not found' % lang)
    asked = [f.split(':')[0].replace('+', ' ') for f in re.findall(r'family=([^&]+)', link.group(1).replace('&amp;', '&'))]
    unknown = [f for f in asked if f not in FONTS]
    if unknown:
        raise SystemExit('%s: fonts with no local files: %r' % (lang, unknown))
    pre = PRELOAD.get(lang, PRELOAD_DEFAULT)
    s = s.replace(link.group(0),
                  ''.join('<link rel="preload" href="%s/fonts/%s.woff2" as="font" type="font/woff2" crossorigin>\n' % (V, f)
                          for f in pre), 1)
    i = s.index('<style>') + len('<style>')
    s = s[:i] + '\n' + font_css(asked) + s[i:]
    if lang not in H1_NONE:
        h1 = re.search(r'<h1 id="sn-h1"[^>]*>(.*?)</h1>', s, re.S)
        if not h1:
            raise SystemExit('%s: headline not found' % lang)
        script, css = h1_font(lang, html.unescape(re.sub(r'<[^>]+>', '', h1.group(1))))
        i = s.rindex('</style>')  # last, so it wins over the font the headline had
        s = s[:i] + css + s[i:]
        s = s.replace('</head>', script + '</head>', 1)

    # ---------- Google Analytics: nothing that blocks the first paint ----------
    if ANALYTICS_TAG in s:  # the preview has no analytics
        if GTAG_TAG not in s:
            raise SystemExit('%s: gtag tag not found' % lang)
        s = s.replace(GTAG_TAG, '', 1).replace(ANALYTICS_TAG, analytics_inline(), 1)

    # ---------- logo: small WebP; the two large uses get the larger file ----------
    def logo(m):
        big = 'class="m"' in m.group(0) or m.group(1).rstrip().endswith('<span class="sn-core">')
        return m.group(1) + m.group(0)[len(m.group(1)):].replace('/assets/senso-mark.png', '%s/senso-mark-%d.webp' % (V, 128 if big else 64))
    s, n = re.subn(r'((?:<span class="sn-core">\s*)?)<img\b[^>]*src="/assets/senso-mark\.png"[^>]*>', logo, s)
    if n < 5 or '<img src="/assets/senso-mark.png"' in s:
        raise SystemExit('%s: logo images: %d replaced' % (lang, n))
    s = s.replace('<img src="/assets/apple_logo.png"', '<img src="%s/apple_logo.png"' % V)

    # ---------- heading order: footer column titles follow an h2 ----------
    foot = re.search(r'<footer class="sn-foot">.*?</footer>', s, re.S)
    fixed, n = re.subn(r'<h4>(.*?)</h4>', r'<h3>\1</h3>', foot.group(0))
    if not n:
        raise SystemExit('%s: footer titles not found' % lang)
    return s.replace(foot.group(0), fixed, 1)
