"""Senso blog: posts written per language in _src/blog/<slug>.<lang>.html.

Each file starts with a JSON block inside <!--meta ... --> (title, desc, h1, lead, alt, crumb,
takeaways, faq), followed by the article sections (h2 with id). Sources are shared by all
languages and listed in POSTS below. Cover images are /assets/blog/<slug>.png (1200x630)."""
import html as H, json, os, re
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = 'https://sensoai.io'
LANGS = ['en', 'es', 'fr', 'de', 'he', 'ar']

POSTS = [
    dict(slug='why-kids-dont-tell-parents', published='2026-12-08', modified='2026-12-08',
         related=['monitor-without-spying', 'online-grooming-warning-signs'],
         sources=[
             ('Youth Perspectives on Online Safety, 2025', 'Thorn', '2026', 'https://www.thorn.org/research/library/2025-youth-perspectives-on-online-safety'),
             ('Why young people fail to report harmful online experiences', 'Child Mind Institute', '2026', 'https://childmind.org/blog/why-young-people-fail-to-report-harmful-online-experiences/'),
             ('Study in JAACAP Open on youth reporting of negative online experiences', 'JAACAP Open', '2026', 'https://www.jaacapopen.org/article/S2949-7329(26)00040-2/fulltext'),
             ('Cyberbullying: Parent and teen responses', 'University of Iowa Injury Prevention Research Center', '2018', 'https://iprc.public-health.uiowa.edu/wp-content/uploads/2021/11/UIIPRC_Cyberbullying.pdf'),
             ('Teens and Cyberbullying 2022', 'Pew Research Center', '2022', 'https://www.pewresearch.org/internet/2022/12/15/teens-and-cyberbullying-2022/'),
         ]),
    dict(slug='sextortion-what-parents-need-to-know', published='2026-12-08', modified='2026-12-08',
         related=['online-grooming-warning-signs', 'why-kids-dont-tell-parents'],
         sources=[
             ('Sextortion', 'National Center for Missing & Exploited Children (NCMEC)', '2024', 'https://www.missingkids.org/sextortion'),
             ('CyberTipline Data', 'NCMEC', '2026', 'https://www.missingkids.org/cybertiplinedata'),
             ('NCMEC Releases New Sextortion Data', 'NCMEC', '2024', 'https://www.missingkids.org/blog/2024/ncmec-releases-new-sextortion-data'),
             ('Trends in Financial Sextortion', 'Thorn and NCMEC', '2024', 'https://info.thorn.org/hubfs/Research/Thorn_TrendsInFinancialSextortion_June2024.pdf'),
             ('Sextortion: A Growing Threat Targeting Minors', 'FBI', '2024', 'https://www.fbi.gov/contact-us/field-offices/sanfrancisco/news/sextortion-a-growing-threat-targeting-minors'),
             ('Take It Down', 'NCMEC', '', 'https://takeitdown.ncmec.org/'),
         ]),
    dict(slug='online-grooming-warning-signs', published='2026-12-08', modified='2026-12-08',
         related=['sextortion-what-parents-need-to-know', 'why-kids-dont-tell-parents'],
         sources=[
             ('Online Grooming: Examining risky encounters amid everyday digital socialization', 'Thorn', '2022', 'https://info.thorn.org/hubfs/Research/2022_Online_Grooming_Report.pdf'),
             ('Grooming and sextortion', 'Thorn', '', 'https://www.thorn.org/research/grooming-and-sextortion/'),
             ('Youth Perspectives on Online Safety, 2025', 'Thorn', '2026', 'https://www.thorn.org/research/library/2025-youth-perspectives-on-online-safety'),
             ('Sextortion', 'NCMEC', '2024', 'https://www.missingkids.org/sextortion'),
             ('CyberTipline Data', 'NCMEC', '2026', 'https://www.missingkids.org/cybertiplinedata'),
         ]),
    dict(slug='monitor-without-spying', published='2026-12-08', modified='2026-12-08',
         related=['why-kids-dont-tell-parents', 'cyberbullying-class-whatsapp-group'],
         sources=[
             ('A matter of control or safety? Examining parental use of technical monitoring apps on teens’ mobile devices (Ghosh et al., CHI 2018)', 'Penn State / ACM', '2018', 'https://pure.psu.edu/en/publications/a-matter-of-control-or-safety-examining-parental-use-of-technical/'),
             ('Apps to keep children safe online may be counterproductive', 'University of Central Florida', '2018', 'https://www.ucf.edu/news/apps-keep-children-safe-online-may-counterproductive/'),
             ('Balancing Online Safety and Independence: Parental Monitoring by Age', 'American Academy of Pediatrics', '2025', 'https://www.aap.org/en/patient-care/media-and-children/center-of-excellence-on-social-media-and-youth-mental-health/qa-portal/qa-portal-library/qa-portal-library-questions/balancing-online-safety-and-independence-parental-monitoring-by-age/'),
             ('Parental Controls & Digital Monitoring', 'American Academy of Pediatrics', '', 'https://www.aap.org/en/patient-care/media-and-children/center-of-excellence-on-social-media-and-youth-mental-health/qa-portal/qa-portal-library/qa-portal-library-questions/parental-controls--digital-monitoring'),
             ('Center of Excellence on Social Media and Youth Mental Health', 'American Academy of Pediatrics', '', 'https://www.aap.org/socialmedia'),
         ]),
    dict(slug='cyberbullying-class-whatsapp-group', published='2026-12-08', modified='2026-12-08',
         related=['why-kids-dont-tell-parents', 'monitor-without-spying'],
         sources=[
             ('Teens and Cyberbullying 2022', 'Pew Research Center', '2022', 'https://www.pewresearch.org/internet/2022/12/15/teens-and-cyberbullying-2022/'),
             ('One in six school-aged children experiences cyberbullying, finds new WHO/Europe study', 'WHO Regional Office for Europe', '2024', 'https://www.who.int/europe/news/item/27-03-2024-one-in-six-school-aged-children-experiences-cyberbullying--finds-new-who-europe-study'),
             ('Cyberbullying: Parent and teen responses', 'University of Iowa Injury Prevention Research Center', '2018', 'https://iprc.public-health.uiowa.edu/wp-content/uploads/2021/11/UIIPRC_Cyberbullying.pdf'),
             ('How to change group privacy settings', 'WhatsApp Help Center', '', 'https://faq.whatsapp.com/1131457590844955/'),
             ('Staying safe in Communities', 'WhatsApp', '', 'https://www.whatsapp.com/communities/learning/staying-safe'),
         ]),
]

L = {
    'Blog': dict(en='Blog', es='Blog', fr='Blog', de='Blog', he='בלוג', ar='المدونة'),
    'blog_title': dict(en='Senso Blog: research-backed guides for parents', es='Blog de Senso: guías para padres basadas en la investigación', fr='Blog Senso : des guides pour les parents fondés sur la recherche', de='Senso-Blog: forschungsbasierte Ratgeber für Eltern', he='הבלוג של Senso: מדריכים להורים שמבוססים על מחקר', ar='مدونة Senso: أدلة للآباء مبنية على الأبحاث'),
    'blog_h1': dict(en='The Senso Blog', es='El blog de Senso', fr='Le blog Senso', de='Der Senso-Blog', he='הבלוג של Senso', ar='مدونة Senso'),
    'blog_desc': dict(en='Clear, research-backed guides for parents on cyberbullying, grooming, sextortion and keeping kids safe online without spying.', es='Guías claras y basadas en la investigación sobre ciberacoso, grooming, sextorsión y cómo proteger a los hijos en internet sin espiarlos.', fr='Des guides clairs et fondés sur la recherche sur le cyberharcèlement, le grooming, la sextorsion et la sécurité des enfants en ligne sans les espionner.', de='Klare, forschungsbasierte Ratgeber zu Cybermobbing, Grooming, Sextortion und wie Sie Kinder online schützen, ohne sie auszuspionieren.', he='מדריכים ברורים ומבוססי מחקר על בריונות ברשת, גרומינג, סחטנות מינית ושמירה על ילדים ברשת בלי לרגל אחריהם.', ar='أدلة واضحة مبنية على الأبحاث حول التنمر الإلكتروني والاستدراج والابتزاز الجنسي وحماية الأطفال على الإنترنت دون التجسس عليهم.'),
    'blog_lead': dict(en='Guides for parents on the risks children meet in their chats, and what to do about them. Every fact links to its original source.', es='Guías para padres sobre los riesgos que los hijos encuentran en sus chats y qué hacer al respecto. Cada dato enlaza a su fuente original.', fr='Des guides pour les parents sur les risques que les enfants rencontrent dans leurs discussions, et comment y répondre. Chaque fait renvoie à sa source originale.', de='Ratgeber für Eltern zu den Risiken, denen Kinder in ihren Chats begegnen, und was dagegen hilft. Jede Angabe ist mit der Originalquelle verlinkt.', he='מדריכים להורים על הסיכונים שילדים פוגשים בצ\'אטים, ומה עושים לגביהם. כל עובדה מקושרת למקור המקורי שלה.', ar='أدلة للآباء حول المخاطر التي يواجهها الأطفال في محادثاتهم وما يمكن فعله حيالها. كل معلومة مرتبطة بمصدرها الأصلي.'),
    'by': dict(en='By <a href="{about}">the Senso team</a>', es='Por <a href="{about}">el equipo de Senso</a>', fr='Par <a href="{about}">l\'équipe Senso</a>', de='Von <a href="{about}">dem Senso-Team</a>', he='מאת <a href="{about}">צוות Senso</a>', ar='بقلم <a href="{about}">فريق Senso</a>'),
    'published': dict(en='Published', es='Publicado', fr='Publié le', de='Veröffentlicht', he='פורסם', ar='نُشر'),
    'updated': dict(en='Updated', es='Actualizado', fr='Mis à jour le', de='Aktualisiert', he='עודכן', ar='حُدّث'),
    'min': dict(en='{n} min read', es='{n} min de lectura', fr='{n} min de lecture', de='{n} Min. Lesezeit', he='{n} דקות קריאה', ar='{n} دقائق قراءة'),
    'key': dict(en='Key takeaways', es='Lo esencial', fr='À retenir', de='Das Wichtigste', he='בקצרה', ar='أهم النقاط'),
    'toc': dict(en='In this article', es='En este artículo', fr='Dans cet article', de='In diesem Artikel', he='במאמר הזה', ar='في هذا المقال'),
    'faq': dict(en='Questions parents ask', es='Preguntas de los padres', fr='Les questions des parents', de='Fragen, die Eltern stellen', he='שאלות שהורים שואלים', ar='أسئلة يطرحها الآباء'),
    'sources': dict(en='Sources', es='Fuentes', fr='Sources', de='Quellen', he='מקורות', ar='المصادر'),
    'related': dict(en='Keep reading', es='Sigue leyendo', fr='À lire aussi', de='Weiterlesen', he='להמשך קריאה', ar='تابع القراءة'),
    'read': dict(en='Read the guide', es='Leer la guía', fr='Lire le guide', de='Ratgeber lesen', he='לקריאת המדריך', ar='اقرأ الدليل'),
    'note': dict(en='This article is general information, not medical, psychological or legal advice. If a child is in immediate danger, contact your local emergency services. How we write and check our content: <a href="{ed}">editorial policy</a>.',
                 es='Este artículo es información general, no asesoramiento médico, psicológico ni legal. Si un niño está en peligro inmediato, contacte con los servicios de emergencia locales. Cómo escribimos y verificamos nuestro contenido: <a href="{ed}">política editorial</a>.',
                 fr='Cet article est une information générale, pas un conseil médical, psychologique ou juridique. Si un enfant est en danger immédiat, contactez les services d\'urgence locaux. Comment nous rédigeons et vérifions nos contenus : <a href="{ed}">politique éditoriale</a>.',
                 de='Dieser Artikel ist eine allgemeine Information, keine medizinische, psychologische oder rechtliche Beratung. Ist ein Kind in akuter Gefahr, wenden Sie sich an den örtlichen Notruf. Wie wir Inhalte schreiben und prüfen: <a href="{ed}">redaktionelle Richtlinien</a>.',
                 he='המאמר הזה הוא מידע כללי, לא ייעוץ רפואי, פסיכולוגי או משפטי. אם ילד בסכנה מיידית, פנו לשירותי החירום המקומיים. איך אנחנו כותבים ובודקים את התוכן: <a href="{ed}">מדיניות עריכה</a>.',
                 ar='هذا المقال معلومات عامة، وليس استشارة طبية أو نفسية أو قانونية. إذا كان طفل في خطر فوري، اتصل بخدمات الطوارئ المحلية. كيف نكتب محتوانا ونتحقق منه: <a href="{ed}">السياسة التحريرية</a>.'),
}

MONTHS = {
    'en': 'January February March April May June July August September October November December'.split(),
    'es': 'enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split(),
    'fr': 'janvier février mars avril mai juin juillet août septembre octobre novembre décembre'.split(),
    'de': 'Januar Februar März April Mai Juni Juli August September Oktober November Dezember'.split(),
    'he': 'ינואר פברואר מרץ אפריל מאי יוני יולי אוגוסט ספטמבר אוקטובר נובמבר דצמבר'.split(),
    'ar': 'يناير فبراير مارس أبريل مايو يونيو يوليو أغسطس سبتمبر أكتوبر نوفمبر ديسمبر'.split(),
}


def fdate(lang, iso):
    d = date.fromisoformat(iso)
    m = MONTHS[lang][d.month - 1]
    if lang == 'en':
        return f'{m} {d.day}, {d.year}'
    if lang == 'es':
        return f'{d.day} de {m} de {d.year}'
    if lang == 'de':
        return f'{d.day}. {m} {d.year}'
    if lang == 'he':
        return f'{d.day} ב{m} {d.year}'
    return f'{d.day} {m} {d.year}'


def url(lang, slug):
    return ('/' if lang == 'en' else f'/{lang}/') + (slug + '/' if slug else '')


def load(slug, lang):
    f = os.path.join(HERE, 'blog', f'{slug}.{lang}.html')
    if not os.path.exists(f):
        print('MISSING TRANSLATION', slug, lang)
        f = os.path.join(HERE, 'blog', f'{slug}.en.html')
    s = open(f, encoding='utf-8').read()
    m = re.match(r'\s*<!--meta\s*(\{.*?\})\s*-->\s*(.*)$', s, re.S)
    meta = json.loads(m.group(1))
    meta['body'] = m.group(2).strip()
    return meta


def words(html):
    text = re.sub(r'<[^>]+>', ' ', html)
    return len(text.split())


def slugify_id(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')


def toc(body):
    items = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body, re.S)
    return ''.join(f'<li><a href="#{i}">{re.sub("<[^>]+>", "", h)}</a></li>' for i, h in items)


def card(lang, post, meta, n):
    u = url(lang, 'blog/' + post['slug'])
    return (f'<article class="post-card"><a class="post-img" href="{u}" tabindex="-1" aria-hidden="true">'
            f'<img src="/assets/blog/{post["slug"]}.png" width="1200" height="630" alt="" loading="lazy" decoding="async"></a>'
            f'<div class="post-body"><p class="post-meta"><time datetime="{post["published"]}">{fdate(lang, post["published"])}</time> · {L["min"][lang].format(n=n)}</p>'
            f'<h3><a href="{u}">{H.escape(meta["h1"])}</a></h3><p>{H.escape(meta["desc"])}</p></div></article>')


def minutes(meta):
    text = meta['body'] + ' ' + meta['lead'] + ' ' + ' '.join(meta.get('takeaways', [])) + ' ' + ' '.join(q + ' ' + a for q, a in meta['faq'])
    return max(3, round(words(text) / 200))


def post_page(post):
    i18n = {}
    for lang in LANGS:
        meta = load(post['slug'], lang)
        n = minutes(meta)
        about, ed = url(lang, 'about'), url(lang, 'editorial-policy')
        body = meta['body']
        for p in POSTS:
            body = body.replace('{POST:' + p['slug'] + '}', url(lang, 'blog/' + p['slug']))
        faq = ''.join(f'<details class="qa-item"><summary><h3>{H.escape(q)}</h3></summary><div class="qa-a"><p>{a}</p></div></details>'
                      for q, a in meta['faq'])
        srcs = ''.join(f'<li><a href="{u}" rel="noopener">{H.escape(tt)}</a>. {H.escape(pub)}{", " + y if y else ""}.</li>'
                       for tt, pub, y, u in post['sources'])
        related = ''.join(card(lang, p, load(p['slug'], lang), minutes(load(p['slug'], lang)))
                          for p in POSTS if p['slug'] in post['related'])
        upd = (f' · {L["updated"][lang]} <time datetime="{post["modified"]}">{fdate(lang, post["modified"])}</time>'
               if post['modified'] != post['published'] else '')
        html = f'''<article class="art">
<header class="pg-hero art-hero"><div class="wrap art-w">
<a class="eyebrow" href="{url(lang, 'blog')}">{L['Blog'][lang]}</a>
<h1>{H.escape(meta['h1'])}</h1>
<p class="answer">{meta['lead']}</p>
<p class="art-meta">{L['by'][lang].format(about=about)} · {L['published'][lang]} <time datetime="{post['published']}">{fdate(lang, post['published'])}</time>{upd} · {L['min'][lang].format(n=n)}</p>
</div></header>
<div class="wrap art-w">
<figure class="art-cover"><img src="/assets/blog/{post['slug']}.png" width="1200" height="630" alt="{H.escape(meta['alt'])}" fetchpriority="high"></figure>
<div class="art-key"><h2>{L['key'][lang]}</h2><ul>{''.join(f'<li>{x}</li>' for x in meta['takeaways'])}</ul></div>
<nav class="art-toc" aria-label="{L['toc'][lang]}"><h2>{L['toc'][lang]}</h2><ol>{toc(body)}<li><a href="#faq">{L['faq'][lang]}</a></li><li><a href="#sources">{L['sources'][lang]}</a></li></ol></nav>
<div class="art-body">
{body}
<section class="art-faq"><h2 id="faq">{L['faq'][lang]}</h2>{faq}</section>
<section class="art-sources"><h2 id="sources">{L['sources'][lang]}</h2><ol>{srcs}</ol></section>
<p class="art-note">{L['note'][lang].format(ed=ed)}</p>
</div>
</div>
</article>
<section class="pg-sec pg-alt"><div class="wrap"><h2>{L['related'][lang]}</h2><div class="post-grid two">{related}</div></div></section>
'''
        i18n[lang] = dict(title=meta['title'], desc=meta['desc'], crumb=meta['crumb'], body=html, _meta=meta, _n=n)
    slug = 'blog/' + post['slug']

    def ld_article(lang, u, post=post, i18n=i18n):
        m = i18n[lang]['_meta']
        return {"@type": "BlogPosting", "@id": u + "#article", "mainEntityOfPage": {"@id": u + "#webpage"},
                "headline": m['h1'], "description": m['desc'], "inLanguage": lang,
                "image": {"@type": "ImageObject", "url": SITE + f"/assets/blog/{post['slug']}.png", "width": 1200, "height": 630},
                "datePublished": post['published'], "dateModified": post['modified'],
                "author": {"@type": "Organization", "@id": SITE + "/#org", "name": "Senso", "url": SITE + url(lang, 'about')},
                "publisher": {"@id": SITE + "/#org"}, "isPartOf": {"@id": SITE + url(lang, 'blog') + "#blog"},
                "wordCount": words(m['body']),
                "citation": [{"@type": "CreativeWork", "name": tt, "url": u2, "publisher": pub} for tt, pub, y, u2 in post['sources']]}

    def ld_faq(lang, u, i18n=i18n):
        m = i18n[lang]['_meta']
        return {"@type": "FAQPage", "@id": u + "#faq", "inLanguage": lang,
                "mainEntity": [{"@type": "Question", "name": q,
                                "acceptedAnswer": {"@type": "Answer", "text": re.sub('<[^>]+>', '', a)}} for q, a in m['faq']]}
    for lang in LANGS:
        i18n[lang].pop('_meta_keep', None)
    return dict(slug=slug, crumbs=[('Blog', 'blog')], crumb=post['slug'], title='', desc='', priority='0.7',
                modified=post['modified'], og_type='article', image=f"/assets/blog/{post['slug']}.png",
                head=f'<meta property="article:published_time" content="{post["published"]}">\n<meta property="article:modified_time" content="{post["modified"]}">',
                i18n=i18n, jsonld=[ld_article, ld_faq], body='')


def index_page():
    i18n = {}
    for lang in LANGS:
        cards = ''.join(card(lang, p, load(p['slug'], lang), minutes(load(p['slug'], lang))) for p in POSTS)
        html = f'''<section class="pg-hero"><div class="wrap">
<span class="eyebrow">{L['Blog'][lang]}</span><h1>{L['blog_h1'][lang]}</h1>
<p class="answer">{L['blog_lead'][lang]}</p></div></section>
<section class="pg-sec" style="padding-top:20px"><div class="wrap"><div class="post-grid">{cards}</div></div></section>'''
        i18n[lang] = dict(title=L['blog_title'][lang], desc=L['blog_desc'][lang], crumb=L['Blog'][lang], body=html)

    def ld_blog(lang, u):
        return {"@type": "Blog", "@id": u + "#blog", "name": L['blog_h1'][lang], "url": u, "inLanguage": lang,
                "publisher": {"@id": SITE + "/#org"},
                "blogPost": [{"@type": "BlogPosting", "headline": load(p['slug'], lang)['h1'],
                              "url": SITE + url(lang, 'blog/' + p['slug']), "datePublished": p['published']} for p in POSTS]}
    return dict(slug='blog', crumb='Blog', title='', desc='', priority='0.8', schema='CollectionPage',
                modified=max(p['modified'] for p in POSTS), i18n=i18n, jsonld=[ld_blog], body='')


def rss(root):
    """Writes /blog/feed.xml and /<lang>/blog/feed.xml."""
    from email.utils import format_datetime
    from datetime import datetime, timezone
    for lang in LANGS:
        items = []
        for p in sorted(POSTS, key=lambda p: p['published'], reverse=True):
            m = load(p['slug'], lang)
            link = SITE + url(lang, 'blog/' + p['slug'])
            d = datetime.fromisoformat(p['published']).replace(hour=8, tzinfo=timezone.utc)
            items.append(f'''  <item>
    <title>{H.escape(m['h1'])}</title>
    <link>{link}</link>
    <guid isPermaLink="true">{link}</guid>
    <pubDate>{format_datetime(d)}</pubDate>
    <description>{H.escape(m['desc'])}</description>
  </item>''')
        feed = f'''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
<channel>
  <title>{H.escape(L['blog_h1'][lang])}</title>
  <link>{SITE + url(lang, 'blog')}</link>
  <atom:link href="{SITE + url(lang, 'blog')}feed.xml" rel="self" type="application/rss+xml"/>
  <description>{H.escape(L['blog_desc'][lang])}</description>
  <language>{lang}</language>
{chr(10).join(items)}
</channel>
</rss>
'''
        out = os.path.join(root, (lang + '/' if lang != 'en' else '') + 'blog')
        os.makedirs(out, exist_ok=True)
        open(os.path.join(out, 'feed.xml'), 'w', encoding='utf-8').write(feed)


CSS = r"""
/* blog */
.art-w{max-width:780px}
.art-hero{padding-bottom:4px}
.art-hero .eyebrow{text-decoration:none}
.art-hero h1{font-size:clamp(32px,4.4vw,48px)}
.art-meta{margin:16px 0 0;font-size:15px;color:var(--muted-foreground)}
.art-meta a{color:var(--primary);font-weight:600}
.art-cover{margin:22px 0 26px}
.art-cover img{display:block;width:100%;height:auto;border-radius:22px;border:1px solid var(--border)}
.art-key{background:var(--accent);border-radius:20px;padding:22px 24px;margin-bottom:22px}
.art-key h2,.art-toc h2{font:700 15px/1.3 var(--font-sans);text-transform:uppercase;letter-spacing:.06em;margin:0 0 10px;color:var(--primary)}
.art-key ul{margin:0;padding-inline-start:20px}
.art-key li{margin:6px 0;font-size:17px}
.art-toc{border:1px solid var(--border);border-radius:20px;padding:20px 24px;margin-bottom:10px;background:var(--card)}
.art-toc ol{margin:0;padding-inline-start:22px;columns:2;column-gap:28px}
.art-toc li{margin:5px 0;break-inside:avoid}
.art-toc a{color:var(--foreground);text-decoration:none}
.art-toc a:hover{color:var(--primary);text-decoration:underline}
.art-body{font-size:18px;line-height:1.7}
.art-body h2{font-size:clamp(25px,3vw,32px);line-height:1.2;margin:44px 0 12px;scroll-margin-top:90px}
.art-body h3{font-size:21px;margin:26px 0 8px}
.art-body p{margin:0 0 16px}
.art-body ul,.art-body ol{margin:0 0 18px;padding-inline-start:24px}
.art-body li{margin:6px 0}
.art-body a{color:var(--primary);font-weight:600}
.art-body .pg-table-wrap{margin:18px 0 22px}
.art-body .pg-table{font-size:16px;line-height:1.5}
.art-body blockquote{margin:20px 0;padding:14px 20px;border-inline-start:4px solid var(--primary);background:var(--card);border-radius:12px}
.art-steps{counter-reset:s;list-style:none;padding:0!important}
.art-steps>li{counter-increment:s;position:relative;padding-inline-start:48px;margin:14px 0}
.art-steps>li::before{content:counter(s);position:absolute;inset-inline-start:0;top:2px;width:32px;height:32px;border-radius:999px;display:grid;place-items:center;background-image:var(--gradient-primary);color:#fff;font:400 15px/1 var(--font-display)}
.art-senso{margin:34px 0;padding:24px 26px;border-radius:22px;background:var(--card);border:1.5px solid var(--primary)}
.art-senso h2{margin-top:0!important;font-size:24px!important}
.art-senso .tag{display:inline-block;font:700 12px/1 var(--font-sans);text-transform:uppercase;letter-spacing:.06em;padding:6px 10px;border-radius:999px;background:var(--accent);color:var(--primary);margin-bottom:10px}
.art-senso p:last-child{margin-bottom:0}
.art-help{margin:22px 0;padding:18px 22px;border-radius:16px;background:var(--harmful-muted)}
.art-help p{margin:0}
.art-faq{margin-top:40px}
.art-faq .qa-a{font-size:16.5px}
.art-sources ol{font-size:15px;color:var(--muted-foreground);padding-inline-start:22px}
.art-sources li{margin:8px 0}
.art-sources a{font-weight:600;word-break:break-word}
.art-note{margin-top:28px;font-size:14.5px;color:var(--muted-foreground);border-top:1px solid var(--border);padding-top:16px}
.post-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px}
.post-grid.two{grid-template-columns:repeat(2,minmax(0,1fr));margin-top:18px}
.post-card{background:var(--card);border:1px solid var(--border);border-radius:22px;overflow:hidden;box-shadow:var(--shadow-sm);display:flex;flex-direction:column}
.pg-alt .post-card{background:var(--background)}
.post-img img{display:block;width:100%;height:auto;aspect-ratio:1200/630;object-fit:cover}
.post-body{padding:18px 20px 22px}
.post-meta{margin:0 0 6px;font-size:13.5px;color:var(--muted-foreground)}
.post-card h3{font:700 19px/1.35 var(--font-sans);margin:0 0 8px}
.post-card h3 a{color:var(--foreground);text-decoration:none}
.post-card h3 a:hover{color:var(--primary)}
.post-card p{margin:0;color:var(--muted-foreground);font-size:15.5px}
@media (max-width:1024px){.post-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){.post-grid,.post-grid.two{grid-template-columns:1fr}.art-toc ol{columns:1}.art-body{font-size:17px}}
"""
