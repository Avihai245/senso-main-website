"""English sources for the Senso inner pages. Translations live in i18n.js and _src/i18n-pages.txt.
Elements with data-t are translated as one string (their inner HTML), so links and bold text stay
inside the sentence. Placeholders: {HOME} = language home, {URL:slug} = page in the same language."""

MODIFIED = '2026-12-14'
CSS_VERSION = '6'

APP = 'https://apps.apple.com/us/app/senso-gives-parents-control/id6758134651'
PLAY = 'https://play.google.com/store/apps/details?id=com.app.senso'

CHECK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 6 9 17l-5-5"/></svg>'
CROSS = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 6 6 18M6 6l12 12"/></svg>'
DASH = '<span class="na" aria-label="Not included"><svg aria-hidden="true" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><path d="M18 6 6 18M6 6l12 12"></path></svg></span>'

# ------------------------------------------------------------------ shared styles
CSS = r"""
/* Senso inner pages. Loaded after site.css (the homepage styles). */
.pg main{display:block}
.pg-table th.cmx b{display:block;font-weight:800}
.pg-table th.cmx small{display:block;margin-top:4px;font-size:.88em;font-weight:500;color:var(--muted-foreground);line-height:1.4}
.plan .trial{align-self:flex-start;display:inline-block;margin:0 0 10px;padding:4px 11px;border-radius:999px;background:#E9F8F1;color:#0F6B47;font-size:13px;font-weight:800;line-height:1.3}
.crumbs{display:flex;flex-wrap:wrap;align-items:center;gap:6px;padding:18px 0 0;font-size:14px;color:var(--muted-foreground)}
.crumbs a{color:var(--muted-foreground);text-decoration:none}
.crumbs a:hover{color:var(--primary);text-decoration:underline}
.crumbs .sep{opacity:.6}
html[dir="rtl"] .crumbs .sep{transform:scaleX(-1)}
.pg-hero{padding:28px 0 8px}
.pg-hero h1{font-size:clamp(36px,5vw,56px);line-height:1.06;margin:16px 0 16px;text-wrap:balance}
.pg-hero .answer{font-size:19px;line-height:1.6;max-width:760px;color:var(--foreground);margin:0}
.pg-hero .meta{margin-top:14px;font-size:14px;color:var(--muted-foreground)}
.pg-sec{padding:48px 0}
.pg-sec h2{font-size:clamp(26px,3.4vw,36px);line-height:1.15;margin:0 0 14px;text-wrap:balance}
.pg-sec h3{font-size:21px;line-height:1.25;margin:0 0 6px}
.pg-sec p{margin:0 0 14px;max-width:760px}
.pg-sec p a,.pg-sec li a,.pg-hero a{color:var(--primary);font-weight:600}
.pg-narrow{max-width:860px}
.pg-alt{background:var(--card);border-top:1px solid var(--border);border-bottom:1px solid var(--border)}
.pg-intro{color:var(--muted-foreground);font-size:17px}
.pg-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;margin-top:20px}
.pg-grid.three{grid-template-columns:repeat(3,minmax(0,1fr))}
.pg-card{background:var(--card);border:1px solid var(--border);border-radius:20px;padding:24px;box-shadow:var(--shadow-sm)}
.pg-alt .pg-card{background:var(--background)}
.pg-card p{margin:0;color:var(--muted-foreground);font-size:16px}
.pg-card .ic{width:44px;height:44px;border-radius:999px;display:grid;place-items:center;background:var(--accent);color:var(--accent-foreground);margin-bottom:14px}
.pg-card .ic svg{width:22px;height:22px}
.pg-card a.cta{display:inline-block;margin-top:12px;color:var(--primary);font-weight:700;text-decoration:none}
.pg-card a.cta:hover{text-decoration:underline}
.pg-flow{list-style:none;margin:20px 0 0;padding:0;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;counter-reset:f}
.pg-flow li{position:relative;background:var(--card);border:1px solid var(--border);border-radius:20px;padding:22px;counter-increment:f}
.pg-flow li::before{content:counter(f);display:grid;place-items:center;width:36px;height:36px;border-radius:999px;background-image:var(--gradient-primary);color:#fff;font:400 16px/1 var(--font-display);margin-bottom:12px}
.pg-flow p{margin:0;color:var(--muted-foreground);font-size:15.5px}
.pg-list{list-style:none;margin:16px 0 0;padding:0;display:flex;flex-direction:column;gap:10px}
.pg-list li{display:flex;gap:12px;align-items:flex-start;font-size:17px}
.pg-list svg{flex:none;width:22px;height:22px;padding:4px;border-radius:999px;margin-top:2px}
.pg-list.yes svg{background:var(--safe-muted);color:var(--safe)}
.pg-list.no svg{background:var(--harmful-muted);color:hsl(12 79% 42%)}
.pg-table-wrap{overflow-x:auto;margin:20px 0 8px;border:1px solid var(--border);border-radius:18px;background:var(--card)}
.pg-table{width:100%;border-collapse:collapse;font-size:16px;min-width:560px}
.pg-table caption{text-align:start;padding:14px 18px 0;font-weight:700;color:var(--muted-foreground);font-size:14px}
.pg-table th,.pg-table td{padding:14px 18px;text-align:start;vertical-align:top;border-bottom:1px solid var(--border)}
.pg-table tr:last-child td{border-bottom:0}
.pg-table thead th{font-size:14px;color:var(--muted-foreground);font-weight:700;background:var(--background)}
.pg-table tbody th{font-weight:700}
.pg-table td.num,.pg-table th.num{text-align:end;white-space:nowrap;font-variant-numeric:tabular-nums}
.pg-table svg{width:20px;height:20px;color:var(--safe);vertical-align:-4px}
.pg-table .na{color:var(--muted-foreground)}
.pg-table .hl{background:hsl(260 84% 95% / .55)}
.badge-lv{display:inline-block;font:700 12px/1 var(--font-sans);padding:6px 10px;border-radius:999px;white-space:nowrap}
.badge-lv.safe{background:var(--safe-muted);color:var(--safe)}
.badge-lv.border{background:var(--borderline-muted);color:hsl(35 92% 32%)}
.badge-lv.harm{background:var(--harmful-muted);color:hsl(12 79% 40%)}
.pg-note{font-size:15px;color:var(--muted-foreground);margin-top:8px}
.pg-callout{display:flex;gap:14px;align-items:flex-start;margin-top:22px;padding:20px 22px;border-radius:18px;background:var(--accent);color:var(--foreground)}
.pg-callout p{margin:0;font-size:16.5px}
.pg-links{display:flex;flex-wrap:wrap;gap:10px;margin-top:22px}
.pg-links a{display:inline-flex;align-items:center;gap:6px;height:40px;padding:0 16px;border-radius:999px;background:var(--card);border:1.5px solid var(--input);color:var(--primary);font-weight:700;font-size:15px;text-decoration:none}
.pg-links a:hover{background:var(--accent)}
html[dir="rtl"] .pg-links a .arr,html[dir="rtl"] .pg-more .arr{display:inline-block;transform:scaleX(-1)}
.pg-faq h2{margin-bottom:18px}
.qa-item{background:var(--card);border:1px solid var(--border);border-radius:16px;margin-bottom:10px}
.qa-item summary{list-style:none;cursor:pointer;padding:18px 52px 18px 20px;position:relative}
html[dir="rtl"] .qa-item summary{padding:18px 20px 18px 52px}
.qa-item summary::-webkit-details-marker{display:none}
.qa-item summary h3{font:700 17.5px/1.4 var(--font-sans);margin:0}
.qa-item summary::after{content:"";position:absolute;inset-inline-end:20px;top:50%;width:10px;height:10px;border-right:2.5px solid var(--primary);border-bottom:2.5px solid var(--primary);transform:translateY(-70%) rotate(45deg);transition:transform .2s}
.qa-item[open] summary::after{transform:translateY(-30%) rotate(-135deg)}
.qa-item summary:focus-visible{outline:3px solid var(--ring);outline-offset:2px;border-radius:16px}
.qa-a{padding:0 20px 18px;color:var(--muted-foreground)}
.qa-a p{margin:0}
.qa-a a{color:var(--primary);font-weight:600}
.pg-more{margin-top:16px}
.pg-more a{color:var(--primary);font-weight:700;text-decoration:none}
.faq-group{margin-bottom:34px}
.faq-group h2{font-size:26px;margin-bottom:14px}
.faq-toc{display:flex;flex-wrap:wrap;gap:8px;margin:22px 0 6px}
.faq-toc a{height:40px;display:inline-flex;align-items:center;padding:0 16px;border-radius:999px;background:var(--card);border:1px solid var(--border);box-shadow:var(--shadow-sm);color:var(--foreground);font-weight:600;text-decoration:none}
.faq-toc a:hover{background:var(--accent)}
.contact-card b{display:block;font-size:18px;margin-bottom:4px}
.contact-card .addr{font-weight:700;color:var(--primary);word-break:break-all}
.pg-sources{font-size:15px;color:var(--muted-foreground)}
.pg-sources li{margin-bottom:8px}
.pg-sources a{color:var(--primary)}
.pg .calc{margin:22px 0 30px}
@media (max-width:1024px){.pg-flow{grid-template-columns:repeat(2,minmax(0,1fr))}.pg-grid.three{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:640px){.pg-table{min-width:0;font-size:14.5px}.pg-table th,.pg-table td{padding:11px 10px}.pg-table td.num,.pg-table th.num{white-space:normal}.pg-grid,.pg-grid.three,.pg-flow{grid-template-columns:1fr}.pg-sec{padding:36px 0}.pg-hero .answer{font-size:17.5px}}
"""

HOME_FOOTER_CSS = (".f-grid{grid-template-columns:1.4fr repeat(4,minmax(0,1fr))}"
                   "@media (max-width:1024px){.f-grid{grid-template-columns:1fr 1fr}}"
                   "@media (max-width:640px){.f-grid{grid-template-columns:1fr}}"
                   # ---- mobile layout fixes (Dec 2026) ----
                   "@media (max-width:640px){"
                   "section{padding:40px 0}.sec-head{margin-bottom:24px}.sec-head h2{margin:12px 0 10px}.strip{padding-top:18px}"
                   ".f-grid{grid-template-columns:1fr 1fr;gap:28px 18px}.f-grid>div:first-child{grid-column:1/-1}"
                   "footer li a{word-break:break-word}"
                   ".stores{flex-wrap:nowrap;gap:10px}.store{flex:1 1 0;min-width:0;height:52px;padding:0 10px;gap:8px;justify-content:center}"
                   ".store img,.store svg{width:22px;height:22px}.store b{font-size:15px;white-space:nowrap}.store small{font-size:10px}"
                   ".strip-inner{grid-template-columns:1fr 1fr;gap:0;padding:6px;border-radius:20px}"
                   ".strip-item{padding:14px 10px;text-align:center;display:flex;flex-direction:column;gap:4px}"
                   ".strip-item:nth-child(-n+2){border-bottom:1px solid var(--border)}.strip-item:nth-child(odd){border-inline-end:1px solid var(--border)}"
                   ".strip-item b{font-size:21px}.strip-item>span{font-size:13px;line-height:1.35}"
                   ".flow{grid-template-columns:1fr auto 1fr;justify-items:center;align-items:start;gap:6px}"
                   ".side{gap:10px}.side figcaption{max-width:165px;min-height:62px}.side figcaption b{font-size:16px}.side figcaption span{font-size:12px;line-height:1.35}"
                   ".mp{width:159px;height:329px}.mp .iphone{transform:scale(.53)}"
                   ".bridge{margin:150px 0 0;gap:0;flex-direction:column}.bridge .b-line,.bridge .b-chip span:not(.b-ico){display:none}"
                   ".b-chip{padding:0;background:none;box-shadow:none;border:0}"
                   "}"
                   "@media (max-width:370px){.mp{width:144px;height:298px}.mp .iphone{transform:scale(.48)}.side figcaption{max-width:150px}.bridge{margin-top:135px}}")

# ------------------------------------------------------------------ shared script
SCRIPT = r"""
(function(){
  var header=document.querySelector('.site-header');
  if(header)addEventListener('scroll',function(){header.classList.toggle('scrolled',scrollY>8)},{passive:true});
  var mb=document.getElementById('menuBtn'),mm=document.getElementById('mobileMenu');
  if(mb&&mm){mb.addEventListener('click',function(){var o=mm.classList.toggle('open');mb.setAttribute('aria-expanded',o)});
    mm.addEventListener('click',function(e){if(e.target.tagName==='A'){mm.classList.remove('open');mb.setAttribute('aria-expanded','false')}})}
  var lb=document.getElementById('langBox'),lbtn=document.getElementById('langBtn');
  if(lb&&lbtn){lbtn.addEventListener('click',function(e){e.stopPropagation();var o=lb.classList.toggle('open');lbtn.setAttribute('aria-expanded',o)});
    document.addEventListener('click',function(){lb.classList.remove('open');lbtn.setAttribute('aria-expanded','false')});
    document.addEventListener('keydown',function(e){if(e.key==='Escape'){lb.classList.remove('open');lbtn.setAttribute('aria-expanded','false')}})}
  var yr=document.getElementById('yr');if(yr)yr.textContent=new Date().getFullYear();
  document.querySelectorAll('.reveal').forEach(function(el){el.classList.add('in')});
  var tile=document.querySelector('.cta-box');if(tile)tile.classList.add('in');
})();
"""

# ------------------------------------------------------------------ helpers
def faq_items(pairs):
    return pairs


def li_list(items, kind):
    icon = CHECK if kind == 'yes' else CROSS
    return f'<ul class="pg-list {kind}">' + ''.join(f'<li>{icon}<span>{x}</span></li>' for x in items) + '</ul>'


def card(icon, title, text, extra=''):
    return f'<div class="pg-card"><div class="ic" aria-hidden="true">{icon}</div><h3>{title}</h3><p>{text}</p>{extra}</div>'


I = lambda d: f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{d}</svg>'
IC_BELL = I('<path d="M10.3 21a1.94 1.94 0 0 0 3.4 0"/><path d="M3.26 15.33A1 1 0 0 0 4 17h16a1 1 0 0 0 .74-1.67C19.41 13.96 18 12.5 18 8A6 6 0 0 0 6 8c0 4.5-1.41 5.96-2.74 7.33"/>')
IC_CHAT = I('<path d="M7.9 20A9 9 0 1 0 4 16.1L2 22Z"/>')
IC_CLOCK = I('<path d="M12 6v6l4 2"/><circle cx="12" cy="12" r="10"/>')
IC_USERS = I('<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/>')
IC_GRID = I('<rect width="7" height="9" x="3" y="3" rx="1"/><rect width="7" height="5" x="14" y="3" rx="1"/><rect width="7" height="9" x="14" y="12" rx="1"/><rect width="7" height="5" x="3" y="16" rx="1"/>')
IC_SHIELD = I('<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/>')
IC_EYEOFF = I('<path d="M9.88 9.88a3 3 0 1 0 4.24 4.24"/><path d="M10.73 5.08A10.43 10.43 0 0 1 12 5c7 0 10 7 10 7a13.16 13.16 0 0 1-1.67 2.68"/><path d="M6.61 6.61A13.53 13.53 0 0 0 2 12s3 7 10 7a9.74 9.74 0 0 0 5.39-1.61"/><line x1="2" x2="22" y1="2" y2="22"/>')
IC_LIST = I('<path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/>')
IC_TAG = I('<path d="M12.6 2.6A2 2 0 0 0 11.2 2H4a2 2 0 0 0-2 2v7.2a2 2 0 0 0 .6 1.4l8.7 8.7a2.4 2.4 0 0 0 3.4 0l6.6-6.6a2.4 2.4 0 0 0 0-3.4z"/><circle cx="7.5" cy="7.5" r=".5" fill="currentColor"/>')
IC_MAIL = I('<rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>')
IC_LOCK = I('<rect width="18" height="11" x="3" y="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>')
IC_HELP = I('<circle cx="12" cy="12" r="10"/><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/><path d="M12 17h.01"/>')
IC_USER = I('<circle cx="12" cy="8" r="4"/><path d="M5 21a7 7 0 0 1 14 0"/>')
IC_IG = I('<rect width="20" height="20" x="2" y="2" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r=".8" fill="currentColor"/>')


def hero(eyebrow, h1, answer):
    return (f'<section class="pg-hero"><div class="wrap">'
            f'<span class="eyebrow">{eyebrow}</span><h1>{h1}</h1>'
            f'<p class="answer" data-t>{answer}</p></div></section>')


def links(*pairs):
    return '<div class="pg-links">' + ''.join(f'<a href="{{URL:{slug}}}"><span>{label}</span> <span class="arr" aria-hidden="true">→</span></a>' for label, slug in pairs) + '</div>'


# ------------------------------------------------------------------ FAQ content (shared)
Q_MONITOR = ('What does Senso monitor?', "Your child's WhatsApp: both private chats and group chats, like the class group or the team group. Senso's AI analyzes message patterns and content to detect risks like bullying, harassment, sexual solicitation or concerning contacts.")
Q_READ = ("Can I read all of my child's messages?", "No, and that's on purpose. Senso doesn't give you access to your child's WhatsApp. You can read a full conversation only when it's rated High or Critical risk, for 30 days. For Low and Medium risk you see a short summary and the basic context, never the raw chat.")
Q_EXCLUDE = ("Can I exclude the family group or my child's partner?", "Yes. Exclude any contact or group, like the family group, a sibling, or your child's boyfriend or girlfriend. Excluded chats are not stored, not analyzed and never raise alerts. You can also switch to “Only what I selected” and monitor just the chats you choose.")
Q_NOT = ('What is not monitored?', "Contacts and groups you excluded, chats you didn't select if you chose “Only what I selected”, voice and video calls, and platforms you haven't connected.")
Q_CONNECT = ('How do I connect my child?', "After choosing a plan, scan a code from your child's phone to connect their WhatsApp. It takes a couple of minutes, and you can stop halfway and come back to the same place.")
Q_QUIET = ("What's the difference between blocking and quiet hours?", 'Blocking means a chat is not monitored at all. Quiet hours mean the chat is monitored, but non-critical alerts reach you only when the window ends. Critical alerts always come through.')
Q_CHOOSE = ('Can I choose which alerts I get?', 'Yes. For each child, pick the categories you want (such as bullying, harassment or sexual solicitation) and a minimum severity. You can also add safe words, so slang and inside jokes don’t raise the risk score.')
Q_WHY = ("Why didn't I get an alert about a chat?", "The chat may be blocked or not selected, the alert may be held until quiet hours end, the messages may not have been concerning enough, or your child's WhatsApp may be disconnected. Check the privacy and connections screens in the app.")
Q_PARENTS = ('Can both parents use Senso?', 'Yes. Invite a second parent by email and choose whether they see all children or only some of them.')
Q_CANCEL = ('Can I cancel?', 'Anytime, from the app. You can also delete your account and data at any time.')
Q_FIRST = ('Is the price per child?', 'Yes. Each child costs the plan price: two children on Care are $29.80 a month. The first 7 days are free.')
Q_CAP = ("What happens when the day's messages run out?", 'Keyword scanning continues until midnight, when the count resets. You can add 300, 700 or 1,200 messages in one tap, valid for 30 days, or turn on auto refill so every message keeps being checked by Senso AI.')
Q_WHICH = ('Which plan should I choose?', 'Watch fits a child getting started on WhatsApp, with 200 messages a day checked by Senso AI. Care adds Telegram, voice messages and the AI advisor for parents, with 500 a day. Shield checks 1,000 a day, upgrades the AI advisor and sends you a summary every evening.')
Q_KNOW = ('Will my child know Senso is connected?', "Senso is connected from your child's phone by scanning a code, so it is set up with the phone in hand. Nothing in your child's WhatsApp changes afterwards: there are no marks or warnings in their chats. We encourage families to talk about it openly.")
Q_PLATFORMS = ('Which apps does Senso cover?', "WhatsApp private chats and group chats are covered on every plan, and Telegram on Care and Shield. Voice and video calls are not monitored.")

PAGES = []

# ------------------------------------------------------------------ how it works
PAGES.append(dict(
    slug='how-it-works', crumb='How it works', priority='0.9',
    title='How Senso works: AI alerts for your child’s WhatsApp',
    desc="Set up Senso in three steps. It checks your child's WhatsApp chats and groups in the background and alerts you only when a conversation is risky.",
    schema='WebPage',
    faq=[Q_CONNECT, Q_MONITOR, Q_KNOW, Q_QUIET, Q_WHY],
    body=hero('How it works', 'How Senso works',
              "Senso connects to your child's WhatsApp, checks private chats and groups in the background, and alerts you only when a conversation looks risky. Setup takes three steps, and your child's everyday chats stay private.") + f'''
<section class="pg-sec"><div class="wrap">
  <h2>Set up in three steps</h2>
  <p class="pg-intro">You can stop halfway and come back to the same place.</p>
  <div class="steps">
    <div class="step"><div class="num">1</div><h3>Download Senso</h3><p>Get the app on iPhone or Android, create your parent account and watch a one-minute video on how it works.</p></div>
    <div class="step"><div class="num">2</div><h3>Choose a plan</h3><p>Pick the plan that fits your family. Your first child is included and you can cancel anytime.</p></div>
    <div class="step"><div class="num">3</div><h3>Connect your child</h3><p>Scan a code from your child's phone to connect their WhatsApp. From then on Senso works quietly in the background.</p></div>
  </div>
</div></section>
<section class="pg-sec pg-alt"><div class="wrap">
  <h2>What happens after setup</h2>
  <ol class="pg-flow">
    <li><h3>Your child chats as usual</h3><p>Nothing changes on your child's phone: no marks and no warnings in WhatsApp.</p></li>
    <li><h3>Senso's AI checks in the background</h3><p>It reads the tone and pattern of each conversation, not just keywords.</p></li>
    <li><h3>Each conversation gets a level</h3><p>Safe, Borderline or Harmful, so you know at a glance what needs you.</p></li>
    <li><h3>You hear about it only when it matters</h3><p>Alerts arrive in the Senso app with a short summary and the reason.</p></li>
  </ol>
</div></section>
<section class="pg-sec"><div class="wrap pg-narrow">
  <h2>What each level means for you</h2>
  <div class="pg-table-wrap"><table class="pg-table">
    <thead><tr><th scope="col">Level</th><th scope="col">What you see</th><th scope="col">Example</th></tr></thead>
    <tbody>
      <tr><th scope="row"><span class="badge-lv safe">Safe</span></th><td>Nothing. The chat stays private and you get no alert.</td><td>Everyday chats with friends</td></tr>
      <tr><th scope="row"><span class="badge-lv border">Borderline</span></th><td>A heads-up with a short AI summary, not the messages.</td><td>A new contact who flatters your child a lot</td></tr>
      <tr><th scope="row"><span class="badge-lv harm">Harmful</span></th><td>An alert. The chat opens in Senso with each risky message marked and the reason next to it.</td><td>An adult asking your child to keep a chat secret</td></tr>
    </tbody>
  </table></div>
  <p class="pg-note">Critical alerts always come through, even during quiet hours.</p>
  {links(('What parents see, and what stays private', 'privacy'), ('Pricing', 'pricing'))}
</div></section>
<section class="pg-sec pg-alt"><div class="wrap">
  <h2>Tools that help you act</h2>
  <div class="pg-grid">
    {card(IC_CHAT, 'An AI advisor for the hard talks', "Not sure how to bring it up? Talk it through with an advisor that knows your child's recent alerts.")}
    {card(IC_CLOCK, 'Quiet hours', 'Hold non-critical alerts at night or during school. Threats and risk to life always get through immediately.')}
    {card(IC_USERS, 'Two parents, one family', 'Invite a second parent by email and decide which children they can see. Settings stay shared.')}
    {card(IC_GRID, 'Reports and history', 'Child-level reports and a 30-day archive of every handled event, so you can see whether things are improving.')}
  </div>
</div></section>
<section class="pg-sec"><div class="wrap pg-narrow">
  <h2>What Senso covers</h2>
  {li_list(["WhatsApp private chats and group chats, on every plan", 'Instagram and TikTok are coming soon', 'Apps for iPhone and Android, and a web app at app.sensoai.io'], 'yes')}
  {li_list(['Voice and video calls', "Contacts and groups you excluded: not stored, not analyzed"], 'no')}
</div></section>
'''))

# ------------------------------------------------------------------ privacy
PAGES.append(dict(
    slug='privacy', crumb='Privacy', priority='0.9',
    title='What parents see, and what stays private | Senso',
    desc="Senso doesn't open your child's WhatsApp to you. You see a chat only when it's risky; everyday chats, excluded contacts and calls stay private.",
    faq=[Q_READ, Q_EXCLUDE, Q_NOT, Q_KNOW, Q_CANCEL],
    body=hero('Privacy by design', 'What parents see, and what stays private',
              "Senso doesn't give parents access to their child's WhatsApp. Its AI checks conversations in the background and shows you a chat only when something in it is risky. Everything else stays between your child and their friends.") + f'''
<section class="pg-sec"><div class="wrap">
  <div class="pg-grid">
    <div class="pg-card"><h3>What you see</h3>{li_list(['An alert when a conversation is risky', "The full chat only when it's rated High or Critical, for 30 days", 'A short summary for Low and Medium risk, never the raw messages', 'A clear answer to "is my child safe right now?"'], 'yes')}</div>
    <div class="pg-card"><h3>What stays private</h3>{li_list(["Your child's everyday chats with friends", 'Contacts and groups you excluded: not stored, not analyzed', 'Voice and video calls', "Apps you haven't connected"], 'no')}</div>
  </div>
  <div class="pg-callout"><span class="ic" aria-hidden="true">{IC_SHIELD}</span><p data-t><b>Easier to agree on, for both of you.</b> Because Senso isn't a window into every message, your child keeps their privacy and you keep your peace of mind. It's a safety net, not a spy.</p></div>
</div></section>
<section class="pg-sec pg-alt"><div class="wrap pg-narrow">
  <h2>How much of a flagged chat you can see</h2>
  <div class="pg-table-wrap"><table class="pg-table">
    <thead><tr><th scope="col">Risk level</th><th scope="col">What you can see</th></tr></thead>
    <tbody>
      <tr><th scope="row">No risk</th><td>Nothing. The chat is not shown.</td></tr>
      <tr><th scope="row">Low or Medium</th><td>A short summary and the basic context, never the messages</td></tr>
      <tr><th scope="row">High or Critical</th><td>The full conversation for 30 days, with the risky messages marked. After that, only the summary, date, platform and severity.</td></tr>
    </tbody>
  </table></div>
</div></section>
<section class="pg-sec"><div class="wrap">
  <h2>You decide what Senso looks at</h2>
  <div class="pg-grid three">
    {card(IC_EYEOFF, 'Exclude people and groups', "Leave out the family group, a sibling, or your child's boyfriend or girlfriend. Excluded chats are not stored, not analyzed and never raise alerts.")}
    {card(IC_LIST, 'Monitor only what you choose', "Switch to “Only what I selected” and Senso checks just the chats you picked. Everything else isn't monitored at all.")}
    {card(IC_TAG, 'Safe words', "Mark slang, nicknames and inside jokes as OK, so they don't raise your child's risk score.")}
  </div>
</div></section>
<section class="pg-sec pg-alt"><div class="wrap pg-narrow">
  <h2>The legal details</h2>
  <p data-t>This page explains how Senso works in plain words. The binding terms are in our <a href="https://app.sensoai.io/privacy">Privacy Policy</a> and <a href="https://app.sensoai.io/terms">Terms of Service</a>. For privacy questions, write to privacy@sensoai.io.</p>
  {links(('How Senso works', 'how-it-works'), ('Contact', 'contact'))}
</div></section>
'''))

# ------------------------------------------------------------------ pricing
# Plans v2 (2026-12-13): per child, a daily number of messages checked by Senso AI, 7 free days.
PRICES = (("Watch", 9.90), ("Care", 14.90), ("Shield", 19.90))
ROWS = ''.join(f'<tr><th scope="row" class="num">{n}</th>' + ''.join(f'<td class="num">${p * n:.2f}</td>' for _, p in PRICES) + '</tr>' for n in range(1, 6))

PAGES.append(dict(
    slug='pricing', crumb='Pricing', priority='0.9',
    title='Senso pricing: plans from $9.90 a month per child',
    desc='Senso has three monthly plans per child: Watch $9.90, Care $14.90 and Shield $19.90, each with a daily number of messages checked by Senso AI. First 7 days free.',
    faq=[Q_FIRST, Q_WHICH, Q_CAP, Q_CANCEL, Q_PLATFORMS],
    jsonld=[lambda lang, u: {"@type": "OfferCatalog", "@id": u + "#plans", "name": "Senso plans",
                             "itemListElement": [{"@type": "Offer", "name": n, "price": "%.2f" % p, "priceCurrency": "USD",
                                                  "priceSpecification": {"@type": "UnitPriceSpecification", "price": "%.2f" % p, "priceCurrency": "USD", "billingDuration": "P1M", "unitText": "month"},
                                                  "itemOffered": {"@id": "https://sensoai.io/#app"}, "url": u}
                                                 for n, p in PRICES]}],
    body=hero('Pricing', 'Senso pricing',
              'Senso has three monthly plans, priced per child: <b>Watch at $9.90</b>, <b>Care at $14.90</b> and <b>Shield at $19.90</b>. Each plan checks a set number of messages a day with Senso AI, and every message is also scanned by keywords with no limit. The first 7 days are free.') + f'''
<section class="pg-sec"><div class="wrap">
  <div class="calc">
    <label id="kidsLabel">Children</label>
    <div class="stepper">
      <button type="button" id="kidsMinus" aria-label="Fewer children">−</button>
      <output id="kids" aria-labelledby="kidsLabel" aria-live="polite" data-noi18n>1</output>
      <button type="button" id="kidsPlus" aria-label="More children">+</button>
    </div>
  </div>
  <div class="plans">
    <div class="plan in"><h3>Watch</h3><p class="for">For a child getting started on WhatsApp</p>
      <span class="trial">7 days free</span><div class="price"><b data-base="9.90" data-noi18n>$9.90</b><span>/ month</span></div><div class="breakdown"></div>
      <ul><li>{CHECK}<span>200 messages a day checked by Senso AI</span></li><li>{CHECK}<span>Scan of all messages, unlimited</span></li><li>{CHECK}<span>Dashboard live 24/7</span></li><li>{CHECK}<span>WhatsApp chats and groups</span></li></ul>
      <a class="btn btn-outline" data-cta="signup_pricing_starter" href="https://app.sensoai.io/signup">Get started</a></div>
    <div class="plan popular in"><span class="tag">MOST POPULAR</span><h3>Care</h3><p class="for">For a child active on WhatsApp and Telegram, with an AI advisor for you</p>
      <span class="trial">7 days free</span><div class="price"><b data-base="14.90" data-noi18n>$14.90</b><span>/ month</span></div><div class="breakdown"></div>
      <ul><li>{CHECK}<span>500 messages a day checked by Senso AI</span></li><li>{CHECK}<span>Scan of all messages, unlimited</span></li><li>{CHECK}<span>Dashboard live 24/7</span></li><li>{CHECK}<span>WhatsApp and Telegram chats and groups</span></li><li>{CHECK}<span>Voice messages</span></li><li>{CHECK}<span>AI advisor for the parent</span></li></ul>
      <a class="btn btn-primary" data-cta="signup_pricing_family" href="https://app.sensoai.io/signup">Get started</a></div>
    <div class="plan in"><h3>Shield</h3><p class="for">For a child with lots of chats, and a parent who wants a summary every evening</p>
      <span class="trial">7 days free</span><div class="price"><b data-base="19.90" data-noi18n>$19.90</b><span>/ month</span></div><div class="breakdown"></div>
      <ul><li>{CHECK}<span>1,000 messages a day checked by Senso AI</span></li><li>{CHECK}<span>Scan of all messages, unlimited</span></li><li>{CHECK}<span>Dashboard live 24/7</span></li><li>{CHECK}<span>WhatsApp and Telegram chats and groups</span></li><li>{CHECK}<span>Voice messages</span></li><li>{CHECK}<span>Upgraded AI advisor for the parent</span></li><li>{CHECK}<span>Daily summary for the parent</span></li></ul>
      <a class="btn btn-outline" data-cta="signup_pricing_premium" href="https://app.sensoai.io/signup">Get started</a></div>
  </div>
  <p class="price-notes" data-t>Prices in USD per child, billed monthly. The first 7 days are free: you sign up with a card and the first charge is on day 7. Cancel anytime. <a href="https://app.sensoai.io/subscriptions">Subscription terms</a></p>
  <p class="pg-note" data-t><b>What does "checked by Senso AI" mean?</b> Each of these messages is read by the Senso AI engine together with the whole conversation and its context, not just by words. On top of that, every message is scanned by keywords with no limit. The count resets at midnight; if it runs out, you can add more messages in one tap.</p>
</div></section>
<section class="pg-sec pg-alt"><div class="wrap pg-narrow">
  <h2>Compare the plans</h2>
  <div class="pg-table-wrap"><table class="pg-table">
    <thead><tr><th scope="col">Feature</th><th scope="col">Watch</th><th scope="col" class="hl">Care</th><th scope="col">Shield</th></tr></thead>
    <tbody>
      <tr><th scope="row">Price a month, per child</th><td class="num" data-noi18n>$9.90</td><td class="num hl" data-noi18n>$14.90</td><td class="num" data-noi18n>$19.90</td></tr>
      <tr><th scope="row">Messages a day checked by Senso AI</th><td class="num" data-noi18n>200</td><td class="num hl" data-noi18n>500</td><td class="num" data-noi18n>1,000</td></tr>
      <tr><th scope="row">Scan of all messages</th><td>Unlimited</td><td class="hl">Unlimited</td><td>Unlimited</td></tr>
      <tr><th scope="row">WhatsApp chats and groups</th><td>{CHECK}</td><td class="hl">{CHECK}</td><td>{CHECK}</td></tr>
      <tr><th scope="row">Telegram</th><td>{DASH}</td><td class="hl">{CHECK}</td><td>{CHECK}</td></tr>
      <tr><th scope="row">Voice messages</th><td>{DASH}</td><td class="hl">{CHECK}</td><td>{CHECK}</td></tr>
      <tr><th scope="row">AI advisor for the parent</th><td>{DASH}</td><td class="hl">{CHECK}</td><td>Upgraded</td></tr>
      <tr><th scope="row">Daily summary for the parent</th><td>{DASH}</td><td class="hl">{DASH}</td><td>{CHECK}</td></tr>
    </tbody>
  </table></div>
</div></section>
<section class="pg-sec"><div class="wrap pg-narrow">
  <h2>Why Senso AI</h2>
  <p>It's not just how many messages are checked. It's how they are checked.</p>
  <div class="pg-table-wrap"><table class="pg-table">
    <thead><tr><th scope="col">Feature</th><th scope="col" class="hl" data-noi18n>Senso AI</th><th scope="col">Keyword-based tools</th></tr></thead>
    <tbody><tr><th scope="row">Every message is checked by an AI engine</th><td class="hl">{CHECK}</td><td>{DASH}</td></tr><tr><th scope="row">Understands context, not just words</th><td class="hl">{CHECK}</td><td>{DASH}</td></tr><tr><th scope="row">Reads all the chats together and learns the child</th><td class="hl">{CHECK}</td><td>{DASH}</td></tr><tr><th scope="row">Notices when the child is removed from a group, and why</th><td class="hl">{CHECK}</td><td>{DASH}</td></tr><tr><th scope="row">WhatsApp and Telegram in one picture</th><td class="hl">{CHECK}</td><td>Partly</td></tr><tr><th scope="row" class="cmx"><b>Alerts you before harm happens</b><small>Growing exclusion, a suspicious approach, sexual grooming</small></th><td class="hl">{CHECK}</td><td>{DASH}</td></tr></tbody>
  </table></div>
</div></section>
<section class="pg-sec pg-alt"><div class="wrap pg-narrow">
  <h2>Monthly price by number of children</h2>
  <div class="pg-table-wrap"><table class="pg-table">
    <thead><tr><th scope="col" class="num">Children</th><th scope="col" class="num">Watch</th><th scope="col" class="num">Care</th><th scope="col" class="num">Shield</th></tr></thead>
    <tbody data-noi18n>{ROWS}</tbody>
  </table></div>
  <p class="pg-note">Prices in USD. Up to 11 children per family.</p>
  {links(('How Senso works', 'how-it-works'), ('FAQ', 'faq'))}
</div></section>
''',
    script_vars={'INC': lambda lang: None},
    script=r"""
(function(){
  var kids=1,out=document.getElementById('kids'),minus=document.getElementById('kidsMinus'),plus=document.getElementById('kidsPlus');
  if(!out)return;
  var T=window.__PRICE_T||{inc:'Includes 1 child',more:'{base} incl. 1 child + {extra} for {n} more'};
  function render(){out.textContent=kids;minus.disabled=kids<=1;plus.disabled=kids>=11;
    document.querySelectorAll('.plan').forEach(function(p){var b=p.querySelector('[data-base]'),base=+b.getAttribute('data-base');
      b.textContent='$'+(base*kids).toFixed(2);
      p.querySelector('.breakdown').textContent=kids>1?'$'+base.toFixed(2)+' \u00d7 '+kids:T.inc})}
  minus.addEventListener('click',function(){if(kids>1){kids--;render()}});
  plus.addEventListener('click',function(){if(kids<11){kids++;render()}});
  render();
})();
""",
))

# ------------------------------------------------------------------ faq
FAQ_GROUPS = [
    ('Privacy', [Q_MONITOR, Q_READ, Q_EXCLUDE, Q_NOT, Q_KNOW]),
    ('Setup', [Q_CONNECT, Q_PLATFORMS]),
    ('Alerts', [Q_QUIET, Q_CHOOSE, Q_WHY]),
    ('Account', [Q_PARENTS, Q_CANCEL, Q_FIRST, Q_WHICH, Q_CAP]),
]


def faq_body():
    toc = '<nav class="faq-toc" aria-label="Topics">' + ''.join(f'<a href="#t-{g.lower()}">{g}</a>' for g, _ in FAQ_GROUPS) + '</nav>'
    groups = ''
    for g, qs in FAQ_GROUPS:
        items = ''.join(f'<details class="qa-item"><summary><h3>{q}</h3></summary><div class="qa-a"><p data-t>{a}</p></div></details>' for q, a in qs)
        groups += f'<div class="faq-group" id="t-{g.lower()}"><h2>{g}</h2>{items}</div>'
    return hero('FAQ', 'Questions parents ask',
                'Answers about what Senso monitors, what stays private, how alerts work, plans and your account. Can’t find yours? Write to support@sensoai.io.') + \
        f'<section class="pg-sec" style="padding-top:8px"><div class="wrap pg-narrow">{toc}{groups}</div></section>'


PAGES.append(dict(
    slug='faq', crumb='FAQ', priority='0.8',
    title='Senso FAQ: questions parents ask',
    desc="Answers about what Senso monitors on your child's WhatsApp, what stays private, how alerts and quiet hours work, plans, and your account.",
    faq=[q for _, qs in FAQ_GROUPS for q in qs], faq_inline=True,
    body=faq_body(),
))

# ------------------------------------------------------------------ about
PAGES.append(dict(
    slug='about', crumb='About', priority='0.7', schema='AboutPage',
    title='About Senso: the AI child-safety app for parents',
    desc="Senso is an AI child-safety app that alerts parents to bullying, harassment and dangerous contacts on WhatsApp, and keeps everyday chats private.",
    body=hero('About Senso', 'About Senso',
              "Senso is an AI child-safety app for parents. It alerts parents when their child faces bullying, harassment or a dangerous contact on WhatsApp, and keeps the child's everyday chats private.") + f'''
<section class="pg-sec"><div class="wrap pg-narrow">
  <h2>Why Senso exists</h2>
  <p data-t>Children meet real risks in the chats they use every day. In a 2022 Pew Research Center survey, <a href="https://www.pewresearch.org/internet/2022/12/15/teens-and-cyberbullying-2022/">46% of U.S. teens</a> said they had been bullied or harassed online. The WHO's 2024 HBSC study found that <a href="https://www.who.int/europe/news/item/27-03-2024-one-in-six-school-aged-children-experiences-cyberbullying--finds-new-who-europe-study">about 1 in 6 adolescents</a> in 44 countries had been cyberbullied.</p>
  <p data-t>At the same time, most parents can't read every message, and most children don't want them to. Senso was built for the space between those two facts: it reads in the background, so a parent hears about the conversations that matter and nothing else.</p>
</div></section>
<section class="pg-sec pg-alt"><div class="wrap">
  <h2>What we believe</h2>
  <div class="pg-grid">
    {card(IC_LOCK, 'Privacy first', "A parent sees a chat only when it's risky. Everyday chats, excluded contacts and calls stay private.")}
    {card(IC_CHAT, 'Help, not surveillance', 'Senso supports the conversation between parent and child. It is a safety net, not a spy.')}
    {card(IC_BELL, 'Calm when it’s fine, clear when it’s not', 'No flood of notifications. Each alert says what happened and why it matters.')}
    {card(IC_SHIELD, 'Honest about limits', "Senso doesn't monitor calls or apps you haven't connected, and it does not replace a parent's judgment or professional help.")}
  </div>
</div></section>
<section class="pg-sec"><div class="wrap pg-narrow">
  <h2>Where to find Senso</h2>
  {li_list(['<a href="' + APP + '">Senso on the App Store</a>', '<a href="' + PLAY + '">Senso on Google Play</a>', '<a href="https://app.sensoai.io/login">The web app at app.sensoai.io</a>', '<a href="https://www.instagram.com/senso_ai_app/">@senso_ai_app on Instagram</a>'], 'yes')}
  {links(('How Senso works', 'how-it-works'), ('Contact', 'contact'), ('Editorial policy', 'editorial-policy'))}
</div></section>
'''))

# ------------------------------------------------------------------ contact
PAGES.append(dict(
    slug='contact', crumb='Contact', priority='0.6', schema='ContactPage',
    title='Contact Senso',
    desc='Contact Senso: support@sensoai.io for help with the app, privacy@sensoai.io for privacy and data questions, plus the help center and account links.',
    jsonld=[{"@type": "Organization", "@id": "https://sensoai.io/#org", "name": "Senso", "url": "https://sensoai.io/",
             "contactPoint": [{"@type": "ContactPoint", "contactType": "customer support", "email": "support@sensoai.io", "availableLanguage": ["en", "es", "fr", "de", "he", "ar"]},
                              {"@type": "ContactPoint", "contactType": "privacy", "email": "privacy@sensoai.io"}]}],
    body=hero('Contact', 'Contact Senso',
              'Write to support@sensoai.io for help with the app, or to privacy@sensoai.io for privacy and data questions.') + f'''
<section class="pg-sec"><div class="wrap">
  <div class="pg-grid">
    <div class="pg-card contact-card"><div class="ic" aria-hidden="true">{IC_MAIL}</div><b>Support</b><p>Questions about the app, alerts or your plan.</p><p class="addr" data-noi18n><a href="mailto:support@sensoai.io">support@sensoai.io</a></p></div>
    <div class="pg-card contact-card"><div class="ic" aria-hidden="true">{IC_LOCK}</div><b>Privacy</b><p>Questions about your data and how it is used.</p><p class="addr" data-noi18n><a href="mailto:privacy@sensoai.io">privacy@sensoai.io</a></p></div>
    <div class="pg-card contact-card"><div class="ic" aria-hidden="true">{IC_HELP}</div><b>Help center</b><p>Guides for setup, alerts and settings.</p><a class="cta" href="https://app.sensoai.io/support">Open the help center</a></div>
    <div class="pg-card contact-card"><div class="ic" aria-hidden="true">{IC_USER}</div><b>Your account</b><p>Log in, manage your plan, or delete your account and data.</p><a class="cta" href="https://app.sensoai.io/login">Log in</a> · <a class="cta" href="https://app.sensoai.io/delete-account">Delete account</a></div>
  </div>
  <div class="pg-callout"><span class="ic" aria-hidden="true">{IC_SHIELD}</span><p>If a child is in immediate danger, contact your local emergency services first.</p></div>
</div></section>
'''))

# ------------------------------------------------------------------ editorial policy
PAGES.append(dict(
    slug='editorial-policy', crumb='Editorial policy', priority='0.5',
    title='How Senso writes and checks its content',
    desc='Every fact on sensoai.io comes from a named, linked source. How we choose sources, check numbers, update articles and correct mistakes.',
    body=hero('Editorial policy', 'How we write and check our content',
              'Every fact on sensoai.io comes from a named, linked source, and we update our pages when the research changes.') + f'''
<section class="pg-sec"><div class="wrap pg-narrow">
  <h2>Sources</h2>
  <p>We rely on primary research first: public health bodies, child-protection organizations, national surveys and peer-reviewed studies. We link to the original report, name the organization and give the year of the data.</p>
  <h2>Checking facts</h2>
  <p>Before an article is published, every number in it is checked against the original source, not against a news story that quotes it. If a source is unclear, we leave the claim out.</p>
  <h2>Review and updates</h2>
  <p>Every article is reviewed by the Senso team before it is published. Each article shows when it was published and last updated, and we review articles at least every six months.</p>
  <h2>Corrections</h2>
  <p data-t>If you find a mistake, write to <a href="mailto:support@sensoai.io">support@sensoai.io</a>. We fix confirmed errors quickly and update the date on the article.</p>
  <h2>Use of AI tools</h2>
  <p>We may use AI tools to help draft and translate content. A person checks every fact and source before anything is published.</p>
  <h2>Translations</h2>
  <p>Our content is published in English, Spanish, French, German, Hebrew and Arabic. The English version is the reference; translated versions link to the same sources.</p>
  <h2>Product mentions</h2>
  <p>Our articles are written to inform parents first. When an article mentions Senso, it does so in a clearly marked section.</p>
  <div class="pg-callout"><span class="ic" aria-hidden="true">{IC_SHIELD}</span><p>Our content is general information, not medical, psychological or legal advice. If a child is in immediate danger, contact your local emergency services.</p></div>
  {links(('About', 'about'), ('Contact', 'contact'))}
</div></section>
'''))

SLUGS = [p['slug'] for p in PAGES] + ['blog']

# ------------------------------------------------------------------ blog
import blog as B  # noqa: E402

PAGES.append(B.index_page())
PAGES.extend(B.post_page(p) for p in B.POSTS)
SLUGS = [p['slug'] for p in PAGES]
CSS += B.CSS


def after_build(root, t, langs, url, abs_url):
    B.rss(root)
