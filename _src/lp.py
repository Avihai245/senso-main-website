#!/usr/bin/env python3
"""Build the landing page /lp (the scroll story "Noa's day") in all six site languages.

    python3 _src/lp.py preview        # writes /preview/lp/ and /preview/lp/<lang>/ (noindex), for review
    python3 _src/lp.py live           # writes /lp/ and /lp/<lang>/
    python3 _src/lp.py preview he     # one language only

Sources (nothing under /lp is edited by hand):
  _src/lp/template.html   the page, with {{k###}} for every word and {{HEAD}} / {{FOOTER}} / ... for the shared parts
  _src/lp/i18n/<lang>.json  the words: "html" (the {{k###}}), "js" (words the script writes), "meta" (title, description)
  _src/lp/app.js          the scroll story script (language-neutral)
  _src/lp/vendor/         gsap 3.12.5, ScrollTrigger 3.12.5, Lenis 1.1.13 (served from our own host, no CDN)

Page speed: the first screen is plain HTML + inline CSS; the headline's letters travel inside the page as a tiny font
(as on the homepage), only the body font is fetched early, and the four scripts (gsap, ScrollTrigger, Lenis, app.js,
each /assets/lp/<name>.<hash>.js, cached for a year) are fetched at low priority and run one by one after the page has
loaded, so none of them delays the first screen. Until then the page shows its first frame from CSS alone.

Same systems as the main site: GA4 inline from /analytics.js, /consent.js (GTM with the Meta Pixel, Clarity, cookie
notice), /cta.js (campaign parameters kept to the app, cta_click, sign-in popup), window.snMoney (shekels for Hebrew or
Israel, dollars elsewhere), the same Hebrew-for-Israel rule as the homepage, fonts from /assets/v1/fonts.
The page is noindex and is not in the sitemap: it is for campaigns, it does not compete with the homepage."""
import base64, hashlib, html, io, json, re, subprocess, sys
from pathlib import Path

import og  # link preview picture per language

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / '_src' / 'lp'
LANGS = ['en', 'he', 'es', 'de', 'fr', 'ar']           # order of the language menu, as on the homepage
NAMES = {'en': 'English', 'he': 'עברית', 'es': 'Español', 'de': 'Deutsch', 'fr': 'Français', 'ar': 'العربية'}
RTL = ('he', 'ar')
OG_LOCALE = {'en': 'en_US', 'he': 'he_IL', 'es': 'es_ES', 'fr': 'fr_FR', 'de': 'de_DE', 'ar': 'ar_AR'}
F = '/assets/v1/fonts/'
LATIN = 'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD'
LATIN_EXT = 'U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF'
HEBREW = 'U+0307-0308,U+0590-05FF,U+200C-2010,U+20AA,U+25CC,U+FB1D-FB4F'
ARABIC = ('U+0600-06FF,U+0750-077F,U+0870-088E,U+0890-0891,U+0897-08E1,U+08E3-08FF,U+200C-200E,U+2010-2011,U+204F,'
          'U+2E41,U+FB50-FDFF,U+FE70-FE74,U+FE76-FEFC')
RANGE = {'latin': LATIN, 'latin-ext': LATIN_EXT, 'hebrew': HEBREW, 'arabic': ARABIC}
# family -> (file slug, variable?, weights, subsets): the files the homepage already serves
FONTS = {
    'Inter': ('inter', True, None, ('latin-ext', 'latin')),
    'Inter Tight': ('inter-tight', True, None, ('latin-ext', 'latin')),
    'Heebo': ('heebo', True, None, ('hebrew', 'latin-ext', 'latin')),
    # two weights are enough for this page (500 is drawn as 400, 600 as 700): half the font downloads
    'IBM Plex Sans Hebrew': ('ibm-plex-sans-hebrew', False, (400, 700), ('hebrew', 'latin-ext', 'latin')),
    'IBM Plex Sans Arabic': ('ibm-plex-sans-arabic', False, (400, 700), ('arabic', 'latin-ext', 'latin')),
}
# lang -> (body family, heading family, fonts fetched first)
TYPE = {
    'he': ('IBM Plex Sans Hebrew', 'Heebo', ('ibm-plex-sans-hebrew-hebrew-400-normal',)),
    'ar': ('IBM Plex Sans Arabic', 'IBM Plex Sans Arabic', ('ibm-plex-sans-arabic-arabic-700-normal', 'ibm-plex-sans-arabic-arabic-400-normal')),
}
TYPE_DEFAULT = ('Inter', 'Inter Tight', ('inter-latin-wght-normal',))
# the headline's own font: lang -> font files it is cut from (Arabic uses the system's Arabic font, as on the homepage)
H1 = {'he': ('heebo-hebrew-wght-normal', 'heebo-latin-wght-normal')}
H1_DEFAULT = ('inter-tight-latin-wght-normal', 'inter-tight-latin-ext-wght-normal')
H1_DIR = SRC / 'h1-fonts'


def h1_font(lang, text):
    """'LP H1': only the characters of this page's headline, cut from the same font files (all weights kept). Handed to
    the browser as ready data before the first frame, so the headline never jumps. Cached in _src/lp/h1-fonts/<lang>.json
    and rebuilt (pip install fonttools brotli) only when the headline gets a new character."""
    if lang == 'ar':
        return ''
    files = H1.get(lang, H1_DEFAULT)
    chars = ''.join(sorted(set(text) | {' '}))
    cache = H1_DIR / (lang + '.json')
    data = json.loads(cache.read_text(encoding='utf-8')) if cache.exists() else None
    if not (data and set(chars) <= set(data['chars']) and data['files'] == list(files)):
        try:
            from fontTools import subset
            from fontTools.ttLib import TTFont
            import brotli  # noqa: F401
        except ImportError:
            raise SystemExit('%s: the headline changed, so its font must be rebuilt: pip install fonttools brotli' % lang)
        left, faces = set(chars), []
        for name in files:
            path = ROOT / F.strip('/') / (name + '.woff2')
            have = sorted(c for c in left if ord(c) in TTFont(path).getBestCmap())
            if not have:
                continue
            left -= set(have)
            font = TTFont(path)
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
        data = {'chars': chars, 'files': list(files), 'faces': faces}
        H1_DIR.mkdir(exist_ok=True)
        cache.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
    return ("<script>(function(){try{[%s].forEach(function(f){var b=atob(f[1]),u=new Uint8Array(b.length),i=0;"
            "for(;i<b.length;i++)u[i]=b.charCodeAt(i);"
            "document.fonts.add(new FontFace('LP H1',u.buffer,{weight:'100 900',unicodeRange:f[0]}))})}catch(e){}})();</script>"
            % ','.join("['%s','%s']" % (f['range'], f['woff2']) for f in data['faces']))


def font_css(families):
    out = []
    for fam in families:
        slug, variable, weights, subsets = FONTS[fam]
        for sub in subsets:
            if variable:
                f = '%s-%s-wght-normal' % (slug, sub)
                pairs = [('100 900', f)]
            else:
                pairs = [(str(w), '%s-%s-%d-normal' % (slug, sub, w)) for w in weights]
            for w, f in pairs:
                if not (ROOT / F.strip('/') / (f + '.woff2')).exists():
                    raise SystemExit('missing font file: ' + f)
                out.append("@font-face{font-family:'%s';font-style:normal;font-weight:%s;font-display:swap;"
                           "src:url(%s%s.woff2) format('woff2');unicode-range:%s}" % (fam, w, F, f, RANGE[sub]))
    return '\n'.join(out)


def analytics_inline():
    """GA4 with the settings of /analytics.js, inlined; the gtag library loads after the page (as on the homepage)."""
    js = (ROOT / 'analytics.js').read_text(encoding='utf-8')
    js = re.sub(r'/\*.*?\*/', '', js, flags=re.S).strip()
    if 'gtag(' not in js or '</script' in js:
        raise SystemExit('analytics.js: unexpected content')
    later = ("(function(){function l(){var s=document.createElement('script');s.async=true;"
             "s.src='https://www.googletagmanager.com/gtag/js?id=G-7BECKVTMK3';document.head.appendChild(s)}"
             "if(document.readyState==='complete')l();else addEventListener('load',function(){setTimeout(l,0)})})();")
    return '<script>' + js + '\n' + later + '</script>'


def money_script():
    """window.snMoney, exactly as on the homepage: shekels for Hebrew pages or visitors in Israel, dollars elsewhere."""
    s = (ROOT / 'he' / 'index.html').read_text(encoding='utf-8')
    m = re.search(r'<script>window\.snMoney=.*?</script>', s, flags=re.S)
    if not m:
        raise SystemExit('he/index.html: window.snMoney not found')
    return m.group(0)


def site_footer(lang):
    """The links of the homepage footer in this language (pages, legal, help), without its in-page anchors."""
    page = ROOT / ('index.html' if lang == 'en' else lang + '/index.html')
    s = page.read_text(encoding='utf-8')
    f = re.search(r'<footer class="sn-foot">(.*?)</footer>', s, flags=re.S)
    if not f:
        raise SystemExit('%s: footer not found' % page)
    f = f.group(1)
    links = [(h, t) for h, t in re.findall(r'<a href="([^"#][^"]*)">([^<]+)</a>', f) if '/login' not in h]
    bottom = re.findall(r'<span>([^<]+)</span>', re.search(r'class="sn-fb[^"]*">(.*?)</div>', f, flags=re.S).group(1))
    tagline = re.search(r'</a><p>([^<]+)</p>', f).group(1)
    if len(links) < 8 or len(bottom) != 2:
        raise SystemExit('%s: unexpected footer' % page)
    nav = ''.join('<a href="%s">%s</a>' % (h, t) for h, t in links)
    return ('<footer class="ft"><p style="margin:0 0 18px;max-width:60ch">%s</p><nav aria-label="Senso">%s</nav>'
            '<div class="fb"><span>%s</span><span>%s</span></div></footer>' % (tagline, nav, bottom[0], bottom[1]))


def esc(s):
    return html.escape(s, quote=True)


def bundle():
    """The four scripts, each under a name that changes with its content: [url, ...] in the order they must run."""
    out = ROOT / 'assets' / 'lp'
    out.mkdir(parents=True, exist_ok=True)
    app = (SRC / 'app.js').read_text(encoding='utf-8')
    try:
        app = subprocess.run(['npx', '--yes', 'esbuild@0.24.0', '--minify', '--target=es2018', '--loader=js'],
                             input=app, capture_output=True, text=True, check=True).stdout
    except Exception:
        print('note: esbuild not available, app.js is shipped unminified')
    parts = [('gsap', (SRC / 'vendor' / 'gsap.min.js').read_text(encoding='utf-8')),
             ('scrolltrigger', (SRC / 'vendor' / 'ScrollTrigger.min.js').read_text(encoding='utf-8')),
             ('lenis', (SRC / 'vendor' / 'lenis.min.js').read_text(encoding='utf-8')),
             ('app', app)]
    urls = []
    for stem, js in parts:
        name = '%s.%s.js' % (stem, hashlib.sha256(js.encode('utf-8')).hexdigest()[:10])
        for old in out.glob(stem + '.*.js'):
            if old.name != name and not _in_use(old.name):
                old.unlink()
        (out / name).write_text(js, encoding='utf-8')
        urls.append('/assets/lp/' + name)
    return urls


def _in_use(name):
    """A bundle still referenced by the live /lp pages is kept, so building a preview never breaks the live page."""
    for p in (ROOT / 'lp').rglob('index.html') if (ROOT / 'lp').exists() else []:
        if name in p.read_text(encoding='utf-8'):
            return True
    return False


def page(lang, tpl, base, script):
    d = json.loads((SRC / 'i18n' / (lang + '.json')).read_text(encoding='utf-8'))
    he = json.loads((SRC / 'i18n' / 'he.json').read_text(encoding='utf-8'))
    missing = set(he['html']) - set(d['html'])
    if missing:
        raise SystemExit('%s.json: missing %s' % (lang, sorted(missing)[:10]))
    rtl = lang in RTL
    url = 'https://sensoai.io%s%s' % (base, '' if lang == 'en' else lang + '/')
    body_f, head_f, preload = TYPE.get(lang, TYPE_DEFAULT)
    fams = list(dict.fromkeys([body_f, head_f]))
    stack = {'IBM Plex Sans Hebrew': '"IBM Plex Sans Hebrew"', 'IBM Plex Sans Arabic': '"IBM Plex Sans Arabic"',
             'Inter': 'Inter', 'Inter Tight': '"Inter Tight"', 'Heebo': 'Heebo'}
    m = d['meta']
    redirect = ''
    if lang == 'en':
        # the homepage rule: Hebrew for visitors in Israel (or a Hebrew browser), unless they chose another language
        redirect = ("<script>(function(){try{var q=new URLSearchParams(location.search),c=q.get('lang')||localStorage.getItem('senso.site.lang');"
                    "if(q.get('lang'))localStorage.setItem('senso.site.lang',q.get('lang'));if(c&&c!=='he')return;"
                    "var he=c==='he'||/^he\\b/i.test(navigator.language||'')||Intl.DateTimeFormat().resolvedOptions().timeZone==='Asia/Jerusalem';"
                    "if(he)location.replace('%she/'+location.search+location.hash)}catch(e){}})();</script>\n" % base)
    head = '\n'.join([
        '<!doctype html>',
        '<html lang="%s" dir="%s">' % (lang, 'rtl' if rtl else 'ltr'),
        '<head>',
        '<meta charset="utf-8">',
        "<script>document.documentElement.classList.add('pre');setTimeout(function(){if(!window.LPREADY)document.documentElement.classList.remove('pre')},5000)</script>",
        analytics_inline(),
        redirect + '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">',
        '<title>%s</title>' % esc(m['title']),
        '<meta name="description" content="%s">' % esc(m['desc']),
        '<meta name="robots" content="noindex, follow">',
        '<link rel="canonical" href="%s">' % url,
        '<meta property="og:type" content="website">',
        '<meta property="og:site_name" content="Senso">',
        '<meta property="og:title" content="%s">' % esc(m['title']),
        '<meta property="og:description" content="%s">' % esc(m['desc']),
        '<meta property="og:url" content="%s">' % url,
        '<meta property="og:image" content="https://sensoai.io/assets/og-image.png">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        '<meta property="og:locale" content="%s">' % OG_LOCALE[lang],
        '<meta name="twitter:card" content="summary_large_image">',
        '<meta name="twitter:title" content="%s">' % esc(m['title']),
        '<meta name="twitter:description" content="%s">' % esc(m['desc']),
        '<meta name="twitter:image" content="https://sensoai.io/assets/og-image.png">',
        '<meta name="apple-itunes-app" content="app-id=6758134651">',
        '<meta name="theme-color" content="#07060f">',
        '<link href="/favicon.ico" rel="icon">',
        '<link href="/assets/favicon-32x32.png" rel="icon" sizes="32x32" type="image/png">',
        '<link href="/assets/apple-touch-icon.png" rel="apple-touch-icon">',
        ''.join('<link rel="preload" href="%s%s.woff2" as="font" type="font/woff2" crossorigin>\n' % (F, f) for f in preload).rstrip(),
        ''.join('<link rel="preload" href="%s" as="script" fetchpriority="low">\n' % u for u in script).rstrip(),
        h1_font(lang, re.sub(r'<[^>]+>', '', d['html']['k042'] + d['html']['k043'])),
        money_script(),
        '<style>\n%s\n:root{--fb:%s,system-ui,sans-serif;--fh:%s,%s,system-ui,sans-serif}%s\n</style>' % (
            font_css(fams), stack[body_f], stack[head_f], stack[body_f],
            '\n[lang=ar] h1,[lang=ar] h2,[lang=ar] h3,[lang=ar] .what,[lang=ar] .rcap{font-weight:700}[lang=ar] h1,[lang=ar] h2,[lang=ar] h3{line-height:1.3}' if lang == 'ar' else ''),
    ])
    # the language menu: the same page in the other languages, keeping the campaign parameters
    items = ''.join('<li><a href="%s%s" lang="%s"%s>%s</a></li>' % (base, '' if l == 'en' else l + '/', l,
                    ' aria-current="true"' if l == lang else '', NAMES[l]) for l in LANGS)
    langsw = ('<details class="lsw"><summary aria-label="%s · Language"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
              'stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.2 3 14.8 0 18M12 3c-3 3.2-3 14.8 0 18"/></svg>'
              '<span class="full">%s</span><span class="code">%s</span></summary><ul>%s</ul></details>' % (NAMES[lang] + ' ' + lang.upper(), NAMES[lang], lang.upper(), items))
    words = {'beats': d['js']['beats'], 'draft': d['js']['draft'], 'fine': d['js']['fine'], 'locked': d['js']['locked'],
             'online': d['js']['online'], 'typing': d['js']['typing'], 'plab': d['js']['plab'], 'day': d['js']['day'],
             'bill': d['js']['bill'], 'fine_ils': d['js']['fine_ils'], 'fine_usd': d['js']['fine_usd'], 'from': d['js']['from']}
    lpt = json.dumps(words, ensure_ascii=False).replace('</', '<\\/')
    inline = ("<script>window.LPT=%s;\n(function(){var M=window.snMoney,T=window.LPT,d=document;function a(s){return d.querySelectorAll(s)}\n"
              "function R(v){return M.ils?Math.round(v*3.7)/3.7:v}a('[data-usd]').forEach(function(e){e.textContent=M(R(+e.getAttribute('data-usd')))});\n"
              "a('[data-day]').forEach(function(e){e.textContent=T.day.replace('{a}',M(+e.getAttribute('data-day')/30,1))});\n"
              "if(M.ils)a('[data-bill]').forEach(function(e){e.textContent=T.bill.replace('{u}','$'+e.getAttribute('data-bill'));e.hidden=false});\n"
              "d.getElementById('pfine').textContent=M.ils?T.fine_ils:T.fine_usd;d.getElementById('cfrom').textContent=T.from.replace('{a}',M(R(9.9)));\n"
              "/* campaign match: ?topic=exclusion|bullying|strangers (harassment counts as bullying) puts that word first */\n"
              "try{var t=(new URLSearchParams(location.search).get('topic')||'').toLowerCase();if(t==='harassment')t='bullying';"
              "var w=[].slice.call(a('#hsub .tw')),o=w.map(function(x){return x.getAttribute('data-t')}),k=o.indexOf(t);"
              "if(k>0){var tx=w.map(function(x){return x.textContent});w.forEach(function(x,i){x.textContent=tx[(i+k)%%tx.length]})}}catch(e){}\n"
              "a('.lsw a[lang]').forEach(function(x){x.href+=location.search;x.addEventListener('click',function(){try{localStorage.setItem('senso.site.lang',x.lang)}catch(e){}})});\n"
              "(window.dataLayer=window.dataLayer||[]).push({event:'lp_view',page_language:d.documentElement.lang})})();</script>\n"
              % lpt)
    loader = ("<script>(function(){var s=%s,i=0;function n(){if(i>=s.length)return;var e=document.createElement('script');"
              "e.src=s[i++];e.onload=e.onerror=function(){setTimeout(n,0)};document.body.appendChild(e)}"
              "if(document.readyState==='complete')setTimeout(n,0);else addEventListener('load',function(){setTimeout(n,0)})})();</script>\n"
              % json.dumps(script))
    scripts = inline + loader + '<script src="/cta.js" defer></script>\n<script src="/consent.js" defer></script>'
    login = 'https://app.sensoai.io/login?lang=' + lang
    signup = 'https://app.sensoai.io/signup?lang=' + lang
    out = tpl
    for k, v in d['html'].items():
        out = out.replace('{{%s}}' % k, esc(v))
    ph = d['meta']['ph'].replace('\\', '').replace('"', '')
    out = (out.replace('{{HEAD}}', head).replace('{{LANGSW}}', langsw).replace('{{LOGIN}}', login)
           .replace('{{SIGNUP}}', signup).replace('{{PH}}', ph).replace('{{FOOTER}}', site_footer(lang))
           .replace('{{SCRIPTS}}', scripts).replace('{{PFINE}}', esc(d['js']['fine_usd'])))
    left = re.findall(r'\{\{[A-Za-z0-9_]+\}\}', out)
    if left:
        raise SystemExit('%s: unfilled %s' % (lang, left[:5]))
    return out


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ('preview', 'live'):
        raise SystemExit(__doc__)
    mode = sys.argv[1]
    langs = sys.argv[2:] or LANGS
    base = '/preview/lp/' if mode == 'preview' else '/lp/'
    tpl = (SRC / 'template.html').read_text(encoding='utf-8')
    script = bundle()
    for lang in langs:
        if lang not in LANGS:
            raise SystemExit('unknown language: ' + lang)
        s = page(lang, tpl, base, script)
        p = ROOT / base.strip('/') / ('' if lang == 'en' else lang) / 'index.html'
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(og.patch_html(s), encoding='utf-8')
        print('wrote', p.relative_to(ROOT), len(s.encode('utf-8')), 'bytes')


if __name__ == '__main__':
    main()
