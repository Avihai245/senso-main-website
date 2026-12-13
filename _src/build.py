"""Builds the Senso inner pages (how-it-works, privacy, pricing, faq, about, contact,
editorial-policy, blog ...) in all six languages from the English sources in _src/pages.py.

Header, footer, download section and styles are taken from each language's homepage, so the
pages always match it. Text is translated with i18n.js (strings the homepage already has) plus
_src/i18n-pages.txt (new strings). Run from the repository root:

    python3 _src/build.py

The _src folder is removed by amplify.yml before publishing, so it never goes live.
"""
import copy, html as H, json, os, re, sys
from bs4 import BeautifulSoup, NavigableString, Comment

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, '_src'))
import pages as P  # noqa: E402
import og  # noqa: E402  link preview picture per language

SITE = 'https://sensoai.io'
LANGS = [('en', 'en_US'), ('es', 'es_ES'), ('fr', 'fr_FR'), ('de', 'de_DE'), ('he', 'he_IL'), ('ar', 'ar_AR')]
RTL = {'he', 'ar'}


# ---------- translations ----------
def load_dict():
    d = json.loads(open(os.path.join(ROOT, 'i18n.js')).read().split('=', 1)[1].rstrip().rstrip(';'))
    path = os.path.join(ROOT, '_src', 'i18n-pages.txt')
    if os.path.exists(path):
        for block in re.split(r'\n\s*\n', open(path).read().strip()):
            lines = block.strip().split('\n')
            en = lines[0].strip()
            for ln in lines[1:]:
                code, val = ln.split(': ', 1)
                d.setdefault(code.strip(), {})[en] = val.strip()
    return d


D = load_dict()
MISSING = {}


def norm(s):
    return re.sub(r'\s+', ' ', s).strip()


def t(lang, s):
    if lang == 'en':
        return s
    v = D.get(lang, {}).get(s)
    if v is None:
        MISSING.setdefault(lang, []).append(s)
        return s
    return v


def translate_tree(node, lang):
    """data-t elements: whole inner HTML is one string. Other text nodes: exact text."""
    for el in node.find_all(attrs={'data-t': True}):
        key = norm(el.decode_contents())
        el.clear()
        el.append(BeautifulSoup(t(lang, key), 'html.parser'))
        del el['data-t']
        el['data-tdone'] = '1'
    for tn in list(node.find_all(string=True)):
        if isinstance(tn, Comment):
            continue
        p = tn.parent
        if p.name in ('script', 'style') or tn.find_parent('svg') or tn.find_parent(attrs={'data-noi18n': True}) or tn.find_parent(attrs={'data-tdone': True}):
            continue
        m = re.match(r'^(\s*)([\s\S]*?)(\s*)$', str(tn))
        core = m.group(2)
        if core and re.search(r'[A-Za-z]', core):
            tn.replace_with(NavigableString(m.group(1) + t(lang, norm(core)) + m.group(3)))
    for el in node.find_all(True):
        if el.find_parent(attrs={'data-noi18n': True}):
            continue
        for a in ('aria-label', 'alt', 'title', 'placeholder'):
            if el.has_attr(a) and re.search(r'[A-Za-z]', el[a]):
                el[a] = t(lang, el[a])
    for el in node.find_all(attrs={'data-noi18n': True}):
        del el['data-noi18n']
    for el in node.find_all(attrs={'data-tdone': True}):
        del el['data-tdone']


def pt(lang, page, key):
    """A page value in this language: per-language content (blog posts) or the dictionary."""
    loc = page.get('i18n', {}).get(lang, {})
    if key in loc:
        return loc[key]
    return t(lang, page[key])


# ---------- urls ----------
def home(lang):
    return '/' if lang == 'en' else f'/{lang}/'


def url(lang, slug):
    return home(lang) + (slug + '/' if slug else '')


def abs_url(lang, slug):
    return SITE + url(lang, slug)


# ---------- shared parts from the homepage ----------
def home_file(lang):
    """The homepage the inner pages take their header, footer and styles from. English and Hebrew now have the
    new homepage design; the inner pages still use the earlier one, kept in _src/legacy-home."""
    legacy = os.path.join(ROOT, '_src', 'legacy-home', f'{lang}.html')
    return legacy if os.path.exists(legacy) else os.path.join(ROOT, 'index.html' if lang == 'en' else f'{lang}/index.html')


def homepage(lang):
    return BeautifulSoup(open(home_file(lang)).read(), 'html.parser')


NAV_TARGET = {'#how': 'how-it-works', '#privacy': 'privacy', '#pricing': 'pricing', '#faq': 'faq'}


def fix_links(node, lang, slug):
    for a in node.find_all('a', href=True):
        h = a['href']
        if h == '#top':
            a['href'] = home(lang)
        elif h in NAV_TARGET:
            a['href'] = url(lang, NAV_TARGET[h])
            if NAV_TARGET[h] == slug:
                a['aria-current'] = 'page'
        elif h == '#download':
            pass
        elif h.startswith('#'):
            a['href'] = home(lang) + h
    for img in node.find_all('img', src=True):
        if not img['src'].startswith(('http', '/')):
            img['src'] = '/' + re.sub(r'^(\.\./)+', '', img['src'])


def header(base, lang, slug):
    h = copy.copy(base.find('header', class_='site-header'))
    fix_links(h, lang, slug)
    menu = h.find(id='langMenu')
    for a in menu.find_all('a'):
        code = a['data-l']
        a['href'] = url(code, slug)
        if code == lang:
            a['aria-current'] = 'true'
        elif a.has_attr('aria-current'):
            del a['aria-current']
    return h


FOOT_COL_ALL = ['About', 'Contact', 'FAQ', 'Blog', 'Editorial policy']
FOOT_SLUG = {'About': 'about', 'Contact': 'contact', 'FAQ': 'faq', 'Blog': 'blog', 'Editorial policy': 'editorial-policy'}


def footer_column(lang):
    built = {p['slug'] for p in P.PAGES}
    items = ''.join(f'<li><a href="{url(lang, FOOT_SLUG[x])}">{H.escape(t(lang, x))}</a></li>' for x in FOOT_COL_ALL if FOOT_SLUG[x] in built)
    return f'<div class="f-senso"><h4>Senso</h4><ul>{items}</ul></div>'


def footer(base, lang, slug):
    f = copy.copy(base.find('footer'))
    fix_links(f, lang, slug)
    grid = f.find(class_='f-grid')
    old = grid.find(class_='f-senso')
    if old:
        old.replace_with(BeautifulSoup(footer_column(lang), 'html.parser'))
    else:
        cols = grid.find_all('div', recursive=False)
        cols[1].insert_after(BeautifulSoup(footer_column(lang), 'html.parser'))
    return f


def sticky_cta(base):
    """The mobile sign-up / log-in bar from the homepage (cta.js shows it on scroll)."""
    b = base.find(id='stickyCta')
    return str(b) if b else ''


def download(base, lang):
    d = copy.copy(base.find('section', id='download'))
    fix_links(d, lang, None)
    return d


# ---------- head ----------
def jsonld(lang, page, title, desc):
    u = abs_url(lang, page['slug'])
    crumbs = [{"@type": "ListItem", "position": 1, "name": "Senso", "item": SITE + home(lang)}]
    for i, (name, slug) in enumerate(page.get('crumbs', []), start=2):
        crumbs.append({"@type": "ListItem", "position": i, "name": t(lang, name), "item": abs_url(lang, slug)})
    crumbs.append({"@type": "ListItem", "position": len(crumbs) + 1, "name": pt(lang, page, 'crumb'), "item": u})
    graph = [
        {"@type": page.get('schema', 'WebPage'), "@id": u + "#webpage", "url": u, "name": title, "description": desc,
         "inLanguage": lang, "isPartOf": {"@id": SITE + "/#website"}, "about": {"@id": SITE + "/#app"},
         "publisher": {"@id": SITE + "/#org"}, "dateModified": page.get('modified', P.MODIFIED),
         "breadcrumb": {"@id": u + "#breadcrumb"}},
        {"@type": "BreadcrumbList", "@id": u + "#breadcrumb", "itemListElement": crumbs},
    ]
    if page.get('faq'):
        graph.append({"@type": "FAQPage", "@id": u + "#faq", "inLanguage": lang,
                      "mainEntity": [{"@type": "Question", "name": t(lang, q),
                                      "acceptedAnswer": {"@type": "Answer", "text": BeautifulSoup(t(lang, a), 'html.parser').get_text()}}
                                     for q, a in page['faq']]})
    for extra in page.get('jsonld', []):
        graph.append(extra(lang, u) if callable(extra) else extra)
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace('</', '<\\/')


def head(lang, locale, page):
    title = pt(lang, page, 'title')
    desc = pt(lang, page, 'desc')
    u = abs_url(lang, page['slug'])
    alts = '\n'.join(f'<link rel="alternate" hreflang="{c}" href="{abs_url(c, page["slug"])}">' for c, _ in LANGS)
    alts += f'\n<link rel="alternate" hreflang="x-default" href="{abs_url("en", page["slug"])}">'
    og_alt = '\n'.join(f'<meta property="og:locale:alternate" content="{l}">' for c, l in LANGS if c != lang)
    img = SITE + page.get('image', '/assets/og-image.png')
    arabic = ('<link href="https://fonts.googleapis.com/css2?family=Noto+Kufi+Arabic:wght@500;700&family=Noto+Sans+Arabic:wght@400;600;700&display=swap" rel="stylesheet">'
              if lang == 'ar' else '')
    extra_head = page.get('head', '')
    rss = (f'<link rel="alternate" type="application/rss+xml" title="Senso Blog" href="{SITE}{url(lang, "blog")}feed.xml">\n'
           if any(p['slug'] == 'blog' for p in P.PAGES) else '')
    return f'''<meta charset="utf-8">
<script async src="https://www.googletagmanager.com/gtag/js?id=G-7BECKVTMK3"></script>
<script src="/analytics.js"></script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{H.escape(title)}</title>
<meta name="description" content="{H.escape(desc)}">
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="canonical" href="{u}">
{alts}
<meta property="og:type" content="{page.get('og_type', 'website')}">
<meta property="og:site_name" content="Senso">
<meta property="og:title" content="{H.escape(title)}">
<meta property="og:description" content="{H.escape(desc)}">
<meta property="og:url" content="{u}">
<meta property="og:image" content="{img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="{locale}">
{og_alt}
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{H.escape(title)}">
<meta name="twitter:description" content="{H.escape(desc)}">
<meta name="twitter:image" content="{img}">
<meta name="apple-itunes-app" content="app-id=6758134651">
<meta name="theme-color" content="#3b2aa8">
<link rel="icon" href="/favicon.ico">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-32x32.png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
{rss}<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Assistant:wght@400;600;700&family=Secular+One&display=swap" rel="stylesheet">
{arabic}
<link rel="stylesheet" href="/assets/site.css?v={P.CSS_VERSION}">
<link rel="stylesheet" href="/assets/pages.css?v={P.CSS_VERSION}">
{extra_head}
<script type="application/ld+json">{jsonld(lang, page, title, desc)}</script>'''


# ---------- page ----------
def breadcrumb_html(lang, page):
    parts = [f'<a href="{home(lang)}">Senso</a>']
    for name, slug in page.get('crumbs', []):
        parts.append(f'<a href="{url(lang, slug)}">{H.escape(t(lang, name))}</a>')
    parts.append(f'<span aria-current="page">{H.escape(pt(lang, page, "crumb"))}</span>')
    return '<nav class="crumbs" aria-label="Breadcrumb">' + '<span class="sep" aria-hidden="true">›</span>'.join(parts) + '</nav>'


def faq_html(lang, page):
    if not page.get('faq') or page.get('faq_inline'):
        return ''
    items = ''.join(
        f'<details class="qa-item"><summary><h3>{H.escape(t(lang, q))}</h3></summary><div class="qa-a"><p>{t(lang, a)}</p></div></details>'
        for q, a in page['faq'])
    return (f'<section class="pg-sec pg-faq" id="questions"><div class="wrap pg-narrow">'
            f'<h2>{H.escape(t(lang, "Common questions"))}</h2>{items}'
            f'<p class="pg-more"><a href="{url(lang, "faq")}">{H.escape(t(lang, "See all questions"))} <span class="arr" aria-hidden="true">→</span></a></p></div></section>')


def build(page, lang, locale):
    base = homepage(lang)
    if 'i18n' in page:
        body_html = page['i18n'][lang]['body']
    else:
        body = BeautifulSoup(page['body'], 'html.parser')
        translate_tree(body, lang)
        body_html = str(body)
    body_html = body_html.replace('{HOME}', home(lang))
    for slug in P.SLUGS:
        body_html = body_html.replace('{URL:' + slug + '}', url(lang, slug))
    faq = BeautifulSoup(faq_html(lang, page), 'html.parser')
    script = P.SCRIPT.replace('{LANG}', lang)
    for k, v in page.get('script_vars', {}).items():
        script = script.replace('{' + k + '}', json.dumps(v(lang) if callable(v) else v, ensure_ascii=False))
    page_script = page.get('script', '')
    if page['slug'] == 'pricing':
        page_script = 'window.__PRICE_T=' + json.dumps({'inc': t(lang, 'Includes 1 child'), 'more': t(lang, '{base} incl. 1 child + {extra} for {n} more')}, ensure_ascii=False) + ';' + page_script
    for k, v in page.get('script_vars', {}).items():
        page_script = page_script.replace('{' + k + '}', json.dumps(v(lang) if callable(v) else v, ensure_ascii=False))
    doc = f'''<!DOCTYPE html>
<html lang="{lang}" dir="{'rtl' if lang in RTL else 'ltr'}">
<head>
{head(lang, locale, page)}
</head>
<body class="pg pg-{page['slug'].replace('/', '-')}">
{header(base, lang, page['slug'])}
<main id="main">
<div class="wrap">{breadcrumb_html(lang, page)}</div>
{body_html}
{faq}
{download(base, lang)}
</main>
{footer(base, lang, page['slug'])}
{sticky_cta(base)}
<script>{script}{page_script}</script>
<script src="/cta.js"></script>
<script src="/consent.js" defer></script>
</body>
</html>
'''
    out_dir = os.path.join(ROOT, (lang + '/' if lang != 'en' else '') + page['slug'])
    os.makedirs(out_dir, exist_ok=True)
    open(os.path.join(out_dir, 'index.html'), 'w').write(og.patch_html(doc))


def write_css():
    s = open(home_file('en')).read()
    css = re.search(r'<style>(.*?)</style>', s, re.S).group(1)
    open(os.path.join(ROOT, 'assets', 'site.css'), 'w').write(css)
    open(os.path.join(ROOT, 'assets', 'pages.css'), 'w').write(P.CSS)


OLD_HOME_CSS = ".f-grid{grid-template-columns:1.4fr repeat(4,minmax(0,1fr))}@media (max-width:1024px){.f-grid{grid-template-columns:1fr 1fr}}@media (max-width:640px){.f-grid{grid-template-columns:1fr}}"


def add_footer_to_homepages():
    """Adds the 'Senso' footer column (About, Contact, FAQ, Blog, Editorial policy) to each homepage."""
    for lang, _ in LANGS:
        f = home_file(lang)
        s = open(f).read()
        if 'class="f-senso"' in s:
            s = re.sub(r'<div class="f-senso">.*?</ul></div>', footer_column(lang), s, flags=re.S)
        else:
            marker = '<div><h4>' + H.escape(t(lang, 'Legal'))
            i = s.find(marker)
            if i < 0:
                print('footer marker not found', lang)
                continue
            s = s[:i] + footer_column(lang) + s[i:]
        s = re.sub(r'/\*senso-home\*/.*?/\*/senso-home\*/', '', s, flags=re.S)
        s = s.replace(OLD_HOME_CSS, '')
        s = s.replace('</style>', '/*senso-home*/' + P.HOME_FOOTER_CSS + '/*/senso-home*/</style>', 1)
        open(f, 'w').write(s)


def sitemap():
    entries = [('', '1.0')] + [(p['slug'], p.get('priority', '0.8')) for p in P.PAGES]
    xs = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    mod = {p['slug']: p.get('modified', P.MODIFIED) for p in P.PAGES}
    for slug, prio in entries:
        for c, _ in LANGS:
            xs.append(f'  <url>\n    <loc>{abs_url(c, slug)}</loc>\n    <lastmod>{mod.get(slug, P.MODIFIED)}</lastmod>\n    <priority>{prio}</priority>')
            for c2, _ in LANGS:
                xs.append(f'    <xhtml:link rel="alternate" hreflang="{c2}" href="{abs_url(c2, slug)}"/>')
            xs.append(f'    <xhtml:link rel="alternate" hreflang="x-default" href="{abs_url("en", slug)}"/>\n  </url>')
    xs.append('</urlset>')
    open(os.path.join(ROOT, 'sitemap.xml'), 'w').write('\n'.join(xs) + '\n')


if __name__ == '__main__':
    add_footer_to_homepages()
    write_css()
    for page in P.PAGES:
        for lang, locale in LANGS:
            build(page, lang, locale)
    sitemap()
    if hasattr(P, 'after_build'):
        P.after_build(ROOT, t, LANGS, url, abs_url)
    total = sum(len(set(v)) for v in MISSING.values())
    if total:
        miss = sorted(set(x for v in MISSING.values() for x in v))
        open(os.path.join(ROOT, '_src', 'missing.txt'), 'w').write('\n\n'.join(miss) + '\n')
        print(f'{len(miss)} strings missing translations (see _src/missing.txt):',
              {k: len(set(v)) for k, v in MISSING.items()})
    else:
        print('all strings translated')
    print('built', len(P.PAGES), 'pages x', len(LANGS), 'languages')
