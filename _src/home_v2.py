#!/usr/bin/env python3
"""Homepage v2: new page order, private-chat messaging, mobile clarity, hard FAQ.

Reads the untouched homepages from _src/home-base/{lang}.html and writes the
restructured page. Nothing in the base files is edited by hand, so the change
can be re-run, reviewed and rolled back as one step.

    python3 _src/home_v2.py preview        # -> /preview/ and /preview/he/  (noindex)
    python3 _src/home_v2.py live           # -> /index.html and /he/index.html
    python3 _src/home_v2.py preview he     # one language only
"""
import json
import re
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
CSS = (SRC / 'home-v2' / 'v2.css').read_text(encoding='utf-8')
JS = (SRC / 'home-v2' / 'v2.js').read_text(encoding='utf-8')

# Problem (why now) -> answer (what Senso does, how) -> depth -> trust -> price -> questions.
ORDER = ['top', 'sn-strip', 'first', 'cost', 'why', 'danger', 'how', 'try',
         'features', 'predict', 'advisor', 'privacy', 'together', 'pricing', 'faq', 'sn-cta']

CHECK = ('<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3.4" '
         'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4.5 12.5l5 5L19.5 7"/></svg>')
IC = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg>'
IC_GROUP = IC % '<circle cx="9" cy="8" r="3.2"/><path d="M3 19c0-3 2.700-5 6-5s6 2 6 5"/><circle cx="17" cy="9" r="2.400"/><path d="M16.500 14c2.600.2 4.500 1.900 4.500 4.500"/>'
IC_CHAT = IC % '<path d="M20 12a8 8 0 0 1-11.800 7L4 20l1.100-4A8 8 0 1 1 20 12z"/>'
IC_BARS = '<svg class="b" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>'
IC_X = '<svg class="x" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>'
IC_LOOP = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 11a8 8 0 0 0-14.300-4.500L4 8"/><path d="M4 4v4h4"/><path d="M4 13a8 8 0 0 0 14.300 4.500L20 16"/><path d="M20 20v-4h-4"/></svg>'
IC_DOWN = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>'

FACE = '<circle cx="{x1}" cy="{y}" r="2" fill="#1E1840"/><circle cx="{x2}" cy="{y}" r="2" fill="#1E1840"/>'


def kid(cx, cy=48, r=20):
    """The child Senso protects: always the same colour, with the brand ring."""
    return ('<circle cx="{0}" cy="{1}" r="{3}" fill="none" stroke="#6D3FD9" stroke-width="2"/>'
            '<circle cx="{0}" cy="{1}" r="{2}" fill="#F9A8D4"/>'
            '<circle cx="{4}" cy="{6}" r="2" fill="#1E1840"/><circle cx="{5}" cy="{6}" r="2" fill="#1E1840"/>'
            '<path d="M{4} {7} q7 -5 14 0" fill="none" stroke="#1E1840" stroke-width="2" stroke-linecap="round"/>'
            ).format(cx, cy, r, r + 5, cx - 7, cx + 7, cy - 4, cy + 9)


def other(cx, cy, r, fill, extra=''):
    return ('<g{5}><circle cx="{0}" cy="{1}" r="{2}" fill="{3}"/>'
            '<circle cx="{4}" cy="{6}" r="1.800" fill="#1E1840"/><circle cx="{7}" cy="{6}" r="1.800" fill="#1E1840"/></g>'
            ).format(cx, cy, r, fill, cx - r * .35, extra, cy - r * .15, cx + r * .35)


SVG_ONE = ('<svg viewBox="0 0 220 96" aria-hidden="true">' + other(44, 48, 20, '#93C5FD')
           + '<rect class="mv" x="72" y="42" width="18" height="12" rx="6" fill="#D9482B"/>'
           + '<rect class="mv d2" x="72" y="42" width="18" height="12" rx="6" fill="#D9482B"/>'
           + '<rect class="mv d3" x="72" y="42" width="18" height="12" rx="6" fill="#D9482B"/>'
           + kid(176) + '</svg>')
SVG_MANY = ('<svg viewBox="0 0 220 96" aria-hidden="true">'
            '<g fill="none" stroke="#D9482B" stroke-width="2.200" stroke-linecap="round" stroke-dasharray="3 7">'
            '<path class="ds" d="M56 22 L146 42"/><path class="ds" d="M48 48 L144 48"/><path class="ds" d="M56 74 L146 54"/></g>'
            + other(40, 19, 13, '#93C5FD') + other(30, 48, 13, '#FCD34D') + other(40, 77, 13, '#86EFAC')
            + kid(176) + '</svg>')
SVG_QUIET = ('<svg viewBox="0 0 220 96" aria-hidden="true">' + kid(44)
             + '<rect x="76" y="43" width="14" height="10" rx="5" fill="#6D3FD9"/>'
             + '<rect class="fd" x="98" y="43" width="14" height="10" rx="5" fill="#6D3FD9"/>'
             + '<rect class="fd d2" x="120" y="43" width="14" height="10" rx="5" fill="#6D3FD9"/>'
             + '<rect class="fd d3" x="142" y="43" width="14" height="10" rx="5" fill="#6D3FD9"/>'
             + other(182, 48, 20, '#C4B5FD', ' opacity=".45"')
             + '<circle cx="182" cy="48" r="25" fill="none" stroke="#B7AEDB" stroke-width="2" stroke-dasharray="3 6"/></svg>')

T = {
 'he': dict(
  faq_nav='שאלות ותשובות', menu='תפריט',
  lead=('Senso הוא המגן השקט של הילד בוואטסאפ: הוא מאתר',
        'Senso הוא המגן השקט של הילד בוואטסאפ, בשיחות אישיות ובקבוצות: הוא מאתר'),
  tabs=('קבוצת הכיתה', 'שיחה אישית'), tabs_label='איפה זה קורה',
  s2=dict(lbl='מה שקורה עכשיו בשיחה אישית של דניאל',
          m=['ראיתי אותך לבד בהפסקה 😂', 'אתה אפס', 'די, תעזוב אותי', 'אם תספר למישהו אתה גמור', 'מחר אחרי בית ספר אני מחכה לך'],
          tg=['השפלה', 'איום', 'אלימות'], det='Senso זיהה בריונות ואיום',
          kid='סתם עייף, אבא', kidby='דניאל, בהודעה אליכם',
          al='איום בשיחה אישית', alp='ילד מהכיתה מאיים על דניאל. הכנו לכם הנחיה לשיחה הערב.'),
  meta=['שיחות אישיות וקבוצות', 'גם הודעות קוליות', 'מסביב לשעון'],
  nodes=['כל השיחות, אישיות וקבוצות', 'מבין הקשר, לא מילות מפתח', 'התראה רק כשיש סיכון'],
  proof='כבר קרה',
  gap_h='שלוש שאלות. בכנות.',
  gap_q=['אתם יודעים מה נכתב לילד שלכם היום?', 'אם מישהו היה מאיים עליו בפרטי, הייתם יודעים?', 'אם הייתה נפתחת קבוצה בלעדיו, הוא היה מספר לכם?'],
  gap_a='אם עניתם ״לא בטוח״ אפילו על אחת, אתם לא לבד.',
  gap_b='רוב ההורים לא יודעים. לא כי לא אכפת להם, אלא כי אין להם איך לדעת.',
  brg_why='עכשיו דמיינו את אותו שבוע בדיוק, פעמיים.',
  brg_danger='ההבדל בין שני הסופים הוא לא מזל. זו התראה אחת, בזמן.',
  brg_try='כבר הבחנתם בין צחוק לסכנה. Senso עושה את זה על כל הודעה, מסביב לשעון.',
  yes_h='למה שהילד יסכים?',
  yes_p='כי Senso בנוי כך שגם לילד יהיה נוח איתו. ארבעה דברים שאפשר להגיד לו:',
  yes=[('אתם לא קוראים את ההודעות שלו', 'רואים רק את מה שחריג. כל השאר נשאר פרטי.'),
       ('יש שיחות שנשארות בחוץ', 'אפשר להחריג אנשי קשר, למשל בן או בת זוג. שיחה מוחרגת לא מנותחת, ולא מגיעה עליה התראה.'),
       ('זה תופס דברים לפני שהם מחמירים', 'Senso מזהה מגמה שיכולה להבשיל לחרם או לשידול מיני, ומתריע מוקדם.'),
       ('Senso מתריע. אתם מחליטים.', 'הוא לא מחליט במקומכם, ולא במקום הילד. הוא רק דואג שתדעו בזמן.')],
  yes_end='ילד שמבין את הכללים, מסכים הרבה יותר בקלות.',
  cx=('קבוצה', 'אישי'),
  q4='אתה אפס. אל תדבר איתי יותר', r4='בריונות בשיחה אישית',
  r4p='השפלה ישירה מילד לילד בצ\'אט פרטי, בלי טון של צחוק. גם בלי קבוצה ובלי קהל, מקבלים התראה עם הנחיה לשיחה.',
  risks=['בריונות', 'זרים מסוכנים', 'סחיטה מינית', 'אלימות', 'מצוקה'],
  rel_h='לא רק בקבוצות. גם אחד על אחד.',
  rel_p='Senso מנתח את כל השיחות סביב הילד, אישיות וקבוצתיות, כי פגיעה לא תמיד קורית מול כל הכיתה.',
  rel=[('ילד מול ילד', 'שיחה אישית שהופכת לקללות, להשפלות או לאיומים.'),
       ('כמה ילדים על ילד אחד', 'כמה ילדים שמקללים או יורדים על אותו ילד, בקבוצה או בפרטי.'),
       ('חבר קרוב שנעלם', 'החבר הכי טוב כבר הרבה זמן לא כותב. גם שתיקה יכולה להיות סימן.')],
  pr_li='קשר קרוב שמתרחק או משתתק',
  learn='Senso מנתח את כל השיחות סביב הילד, אישיות וקבוצתיות, ולומד את הסביבה שלו עם הזמן. כך ההתראות נעשות מדויקות יותר.',
  more='עוד נתונים', less='פחות נתונים',
  faq_h='והשאלות הקשות.', faq_p='אלה ששואלים רגע לפני שמחליטים. תשובות ישרות.',
  faq=[
   ('Senso עובד רק בקבוצות?',
    'לא. Senso מנתח את כל השיחות סביב הילד בוואטסאפ: צ\'אטים אישיים, אחד על אחד, וגם קבוצות. הוא מזהה ילד שפוגע בילד בשיחה פרטית, כמה ילדים שיורדים על ילד אחד, וגם שינויים שקטים, כמו חבר קרוב שהפסיק לכתוב.'),
   ('הילד יכול פשוט לנתק את Senso, או למחוק הודעות?',
    'הוא יכול לנתק, כי החיבור הוא מכשיר מקושר בוואטסאפ שלו. אבל לא בלי שתדעו: אתם מקבלים הודעת Push ומייל, והחיבור מוצג באפליקציה כמנותק. ולגבי מחיקה: Senso בודק הודעות כשהן מגיעות, כך שמחיקה מאוחרת לא מבטלת את מה שכבר נבדק, ומחיקות חוזרות הן בעצמן סימן ש-Senso שם לב אליו. ועדיין, שום מערכת לא רואה הכול. לכן אנחנו ממליצים לחבר יחד ובשקיפות: ילד שמבין למה זה שם, פחות מחפש איך לעקוף.'),
   ('זה לא ריגול? במה זה שונה מאפליקציית מעקב?',
    'אפליקציית מעקב מראה להורה הכול. Senso בנוי הפוך: אתם לא גוללים בשיחות של הילד, ורואים משהו רק כשיש בו סיכון. אין מצב נסתר. החיבור נעשה מהטלפון של הילד, יחד איתו, אחרי שהסברתם לו והוא הסכים.'),
   ('ה-AI יכול לטעות?',
    'כן, ועדיף שנגיד את זה בעצמנו. Senso יכול להתריע על משהו שיתברר כצחוק, והוא יכול גם לפספס. לכן כל התראה מגיעה עם ההקשר שלה, ואתם מסמנים אם היא הייתה נכונה, כך שהתראות דומות באותה שיחה מתכווננות. העדר התראה הוא לא הבטחה שהכול בסדר, ו-Senso לא מחליף את הקשר שלכם עם הילד.'),
   ('מה עם הילדים האחרים בשיחה? אני אראה מה הם כותבים?',
    'רק מה שנוגע לסיכון של הילד שלכם. Senso לא פותח לכם את הקבוצה, והוא לא נועד לעקוב אחרי ילדים של אחרים. כשיש התראה, רואים רק את מה שקשור אליה, בהתאם לרמת הסיכון, כדי להבין מה קרה ולפעול בכבוד כלפי כולם.'),
   ('מה קורה עם המידע של הילד? מוכרים אותו, או מאמנים עליו AI?',
    'לא מוכרים מידע אישי, ולא משתמשים בהודעות של ילדים לפרסום. ספק ה-AI שמנתח את ההודעות לא מאמן עליהן את המודלים שלו. Senso משתפר מהמשוב שלכם על ההתראות. ואפשר למחוק את החשבון ואת המידע בכל עת.'),
  ]),
 'en': dict(
  faq_nav='FAQ', menu='Menu',
  lead=("Senso is your child's quiet shield on WhatsApp: it picks up",
        "Senso is your child's quiet shield on WhatsApp, in private chats and in groups: it picks up"),
  tabs=('Class group', 'Private chat'), tabs_label='Where it happens',
  s2=dict(lbl="What's happening in Daniel's private chat right now",
          m=['saw you alone at recess 😂', "you're such a loser", 'stop, leave me alone', "tell anyone and you're done", "I'll be waiting after school tomorrow"],
          tg=['Humiliation', 'Threat', 'Violence'], det='Senso detected bullying and a threat',
          kid='Just tired, dad', kidby='Daniel, texting you',
          al='Threat in a private chat', alp="A classmate is threatening Daniel. Here's how to bring it up tonight."),
  meta=['Private chats and groups', 'Voice messages too', 'Around the clock'],
  nodes=['Every chat, private and group', 'Understands context, not keywords', "An alert only when there's a risk"],
  proof='Already happened',
  gap_h='Three questions. Honestly.',
  gap_q=['Do you know what was written to your child today?', 'If someone threatened them in a private chat, would you know?', 'If a group was opened without them, would they tell you?'],
  gap_a="If you answered “not sure” to even one, you're not alone.",
  gap_b="Most parents don't know. Not because they don't care, but because they have no way of knowing.",
  brg_why='Now picture the exact same week, twice.',
  brg_danger="The difference between the two endings isn't luck. It's one alert, in time.",
  brg_try='You just told a joke from a danger. Senso does that for every message, around the clock.',
  yes_h='Why would your child agree?',
  yes_p="Because Senso is built so your child can live with it too. Four things you can tell them:",
  yes=[("You don't read their messages", "You only see what's out of the ordinary. Everything else stays private."),
       ('Some chats stay out of it', "You can exclude contacts, a boyfriend or girlfriend for example. An excluded chat isn't analyzed, and never triggers an alert."),
       ('It catches things before they get worse', 'Senso spots a pattern that could turn into exclusion or grooming, and warns you early.'),
       ('Senso alerts. You decide.', "It doesn't decide for you, or for your child. It just makes sure you know in time.")],
  yes_end='A child who knows the rules agrees far more easily.',
  cx=('Group', 'Private'),
  q4="you're a nobody. don't talk to me again", r4='Bullying in a private chat',
  r4p='A direct put-down, one child to another, in a private chat, with no joking tone. No group and no audience needed: you get an alert with guidance for the talk.',
  risks=['Bullying', 'Dangerous strangers', 'Sextortion', 'Violence', 'Distress'],
  rel_h='Not just in groups. One on one, too.',
  rel_p="Senso analyzes every conversation around your child, private and group, because harm doesn't always happen in front of the whole class.",
  rel=[('One child against another', 'A private chat that turns into insults, put-downs or threats.'),
       ('Several kids on one', 'A few kids cursing at or ganging up on the same child, in a group or in private.'),
       ('A close friend gone quiet', "Their best friend hasn't written in a long time. Silence can be a sign too.")],
  pr_li='A close friendship fading or going silent',
  learn='Senso analyzes every conversation around your child, private and group, and learns their world over time, so alerts keep getting more accurate.',
  more='More data', less='Less data',
  faq_h='And the hard questions.', faq_p='The ones parents ask right before deciding. Straight answers.',
  faq=[
   ('Does Senso only work in group chats?',
    'No. Senso analyzes every conversation around your child on WhatsApp: one-on-one chats as well as groups. It picks up one child hurting another in a private chat, several kids ganging up on one, and quiet changes too, like a close friend who has stopped writing.'),
   ('Can my child just disconnect Senso, or delete messages?',
    "They can disconnect it, because the connection is a linked device on their own WhatsApp. But not without you knowing: you get a push notification and an email, and the app shows the connection as disconnected. As for deleting: Senso checks messages as they arrive, so deleting one later doesn't undo what was already checked, and repeated deleting is itself a signal Senso pays attention to. Still, no system sees everything. That's why we recommend connecting together, openly: a child who understands why it's there is less likely to look for a way around it."),
   ("Isn't this spying? How is it different from a monitoring app?",
    "A monitoring app shows the parent everything. Senso is built the other way round: you don't scroll through your child's chats, and you see something only when there is a risk in it. There is no hidden mode. The connection is made from your child's phone, together with them, after you've explained it and they've agreed."),
   ('Can the AI get it wrong?',
    "Yes, and we'd rather say so ourselves. Senso can alert you to something that turns out to be a joke, and it can also miss things. That's why every alert comes with its context, and why you mark whether it was right, so similar alerts in that chat adjust. No alert is not a promise that everything is fine, and Senso doesn't replace your relationship with your child."),
   ('What about the other kids in the chat? Will I see what they write?',
    "Only what's relevant to a risk to your child. Senso doesn't open the group to you, and it isn't built to follow other people's children. When there is an alert, you see only what relates to it, depending on the risk level, so you can understand what happened and act in a way that respects everyone."),
   ("What happens to my child's data? Do you sell it, or train AI on it?",
    "We don't sell personal data, and we don't use children's messages for advertising. The AI provider that analyzes the messages doesn't train its models on them. Senso improves from your feedback on alerts. And you can delete your account and your data at any time."),
  ]),
}


def sub1(s, old, new, what=''):
    n = s.count(old)
    if n != 1:
        raise SystemExit('expected exactly one %r (%s), found %d' % (old[:70], what, n))
    return s.replace(old, new)


def rx1(s, pat, repl, what=''):
    out, n = re.subn(pat, repl, s, flags=re.S)
    if n != 1:
        raise SystemExit('expected exactly one match for %r (%s), found %d' % (pat[:70], what, n))
    return out


NL = '<u class="sn-nl"></u>'
_I = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg>'
IC_YES = (_I % '<path d="M3 3l18 18"/><path d="M10.6 5.2A9.7 9.7 0 0 1 12 5c5 0 8.5 4.5 9.5 7a13 13 0 0 1-2.6 3.7"/><path d="M6.4 6.5A13 13 0 0 0 2.5 12c1 2.5 4.5 7 9.5 7a9.6 9.6 0 0 0 4.3-1"/><path d="M9.9 9.9a3 3 0 0 0 4.2 4.2"/>',
          _I % '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0"/><path d="M17 8.5l4.5 4.5M21.5 8.5L17 13"/>',
          _I % '<path d="M3 17l5.5-5.5 4 4L21 7"/><path d="M15 7h6v6"/>',
          _I % '<path d="M6 9a6 6 0 1 1 12 0c0 5 2 6.5 2 6.5H4S6 14 6 9z"/><path d="M10 19.5a2.2 2.2 0 0 0 4 0"/>')
ABBR = re.compile(r'(?:\b[A-Z]|\be\.g|\bi\.e|\bvs|\betc|\bDr|\bMr|\bMrs)$')
END = r'[.!?]["”״\')]?'


def sentence_lines(inner):
    """One sentence per line: a soft break after every full stop, question mark or exclamation mark."""
    tok = re.split(r'(<[^>]+>)', inner)

    def cut(m):
        return m.group(0) if ABBR.search(m.string[:m.start(1)]) else m.group(1) + NL

    for k in range(0, len(tok), 2):
        t = tok[k]
        if not t:
            continue
        t = re.sub(r'(%s)\s+(?=\S)' % END, cut, t)
        # the sentence ends at the end of this piece of text and more follows after a tag
        if k + 2 < len(tok) and re.search(r'%s\s+$' % END, t) and ''.join(tok[k + 1:]).strip():
            t = t.rstrip() + NL
        # the sentence ended inside an inline tag that has just closed
        if k >= 2 and re.match(r'\s+\S', t) and tok[k - 1].startswith('</') and re.search(r'%s$' % END, tok[k - 2]):
            t = NL + t.lstrip()
        tok[k] = t
    return ''.join(tok)


def bridge(text):
    return ('<div class="sn-w"><p class="sn-brg rv"><span>%s</span><i><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            'stroke-width="2.600" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg></i></p></div>\n</section>' % text)


def scene2(t):
    s, m, g = t['s2'], t['s2']['m'], t['s2']['tg']
    av = '<i style="background:#93C5FD"></i>'
    return (
     '<div class="sn-gap sn-edge off" aria-hidden="true">\n'
     '<div class="gk"><span class="lbl bad"><i></i>%s</span><div class="ai"><span class="sp"></span>%s<span class="bar"><i></i></span></div>'
     '<div class="chat"><div class="km m1">%s<span>%s</span></div><div class="km m2">%s<span>%s</span><em class="tg">%s</em></div>'
     '<div class="km m3 me"><span>%s</span></div><div class="km m4">%s<span>%s</span><em class="tg">%s</em></div>'
     '<div class="km m5">%s<span>%s</span><em class="tg">%s</em></div></div><span class="det">%s</span></div>\n'
     '<div class="gmid"><span class="orb"><img src="/assets/senso-mark.png" alt=""></span></div>\n'
     '<div class="gp"><span class="lbl ok"><i></i>%s</span>\n'
     '<div class="row no"><small>%s</small><div class="kidmsg"><b>%s</b><span>%s</span></div></div>\n'
     '<div class="row yes"><small>%s</small><div class="al"><div class="h"><img src="/assets/senso-mark.png" alt="">SENSO<span>%s</span></div><b>%s</b><p>%s</p></div></div>\n'
     '</div>\n</div>'
    ) % (s['lbl'], '%(ai)s', av, m[0], av, m[1], g[0], m[2], av, m[3], g[1], av, m[4], g[2], s['det'],
         '%(know)s', '%(without)s', s['kid'], s['kidby'], '%(with)s', '%(now)s', s['al'], s['alp'])


def build(lang, mode):
    t = T[lang]
    s = (SRC / 'home-base' / (lang + '.html')).read_text(encoding='utf-8')

    # ---------- header: FAQ in the menu, and a menu on small screens ----------
    nav = re.search(r'<nav class="sn-nav"[^>]*>(.*?)</nav>', s, re.S)
    faq_old = re.search(r'<a href="#faq">(.*?)</a>', nav.group(1)).group(0)
    s = sub1(s, nav.group(0), nav.group(0).replace(faq_old, '<a href="#faq">%s</a>' % t['faq_nav']), 'nav')
    links = nav.group(1).replace(faq_old, '<a href="#faq">%s</a>' % t['faq_nav'])
    login = re.search(r'<a class="sn-btn sec" href="([^"]+)" data-cta="login">(.*?)</a>', s, re.S)
    langs = re.search(r'<details class="sn-lang">.*?<ul>(.*?)</ul></details>', s, re.S).group(1)
    langs = ''.join(re.findall(r'<a [^>]*>[^<]*</a>', langs))
    menu = ('<details class="sn-menu"><summary aria-label="%s">%s%s</summary><div class="pn"><nav aria-label="%s">%s</nav>'
            '<a class="in" href="%s" data-cta="login">%s</a><div class="lg">%s</div></div></details>'
            % (t['menu'], IC_BARS, IC_X, t['menu'], links, login.group(1), re.sub(r'<[^>]+>', '', login.group(2)), langs))
    s = sub1(s, '</div>\n</div></header>', menu + '</div>\n</div></header>', 'header end')
    s = rx1(s, r'(<footer.*?<li><a href="#pricing">[^<]*</a></li>)', r'\1<li><a href="#faq">%s</a></li>' % t['faq_nav'], 'footer faq')

    # ---------- split the page into its sections ----------
    parts = list(re.finditer(r'(?:<span id="control"></span>\s*)?<section\b([^>]*)>.*?</section>', s, re.S))
    head, tail = s[:parts[0].start()], s[parts[-1].end():]
    sec = {}
    for m in parts:
        i = re.search(r'\bid="([^"]+)"', m.group(1))
        key = i.group(1) if i else re.search(r'class="([^"]+)"', m.group(1)).group(1).split()[-1]
        sec[key] = m.group(0)
    if sorted(sec) != sorted(ORDER):
        raise SystemExit('sections differ: %s' % sorted(set(sec) ^ set(ORDER)))
    proof_line = re.search(r'<div class="sn-sticky">.*?<span>(.*?)</span></div>', tail, re.S).group(1)

    # ---------- hero ----------
    h = sec['top']
    h = sub1(h, '<div class="sn-w sn-hg">\n<div>', '<div class="sn-w sn-hg">\n<div class="sn-htx">', 'hero text col')
    h = sub1(h, t['lead'][0], t['lead'][1], 'hero lead')
    # the opening sentence of the lead is the next section's headline; on a phone the hero goes straight to what Senso is
    h = rx1(h, r'(<p class="sn-lead sn-in d3">)(.*?)(Senso .*?</p>)', r'\1<span class="sn-ld1">\2</span>\3', 'hero lead split')
    g1 = re.search(r'<div class="sn-gap sn-edge" aria-hidden="true">.*?</div>\n</div>(?=\n<p class="sn-duocap">)', h, re.S).group(0)
    words = dict(
        ai=re.search(r'<span class="sp"></span>(.*?)<span class="bar">', g1).group(1),
        know=re.search(r'<span class="lbl ok"><i></i>(.*?)</span>', g1).group(1),
        without=re.search(r'<div class="row no"><small>(.*?)</small>', g1).group(1),
        now=re.search(r'SENSO<span>(.*?)</span>', g1).group(1))
    words['with'] = re.search(r'<div class="row yes"><small>(.*?)</small>', g1).group(1)
    tabs = ('<div class="sn-swt" role="group" aria-label="%s"><button type="button" aria-pressed="true">%s%s</button>'
            '<button type="button" aria-pressed="false">%s%s</button></div>'
            % (t['tabs_label'], IC_GROUP, t['tabs'][0], IC_CHAT, t['tabs'][1]))
    h = sub1(h, '<div class="sn-in d3"><div class="sn-gap sn-edge" aria-hidden="true">',
             '<div class="sn-in d3 sn-hdm">' + tabs + '<div class="sn-scs"><div class="sn-gap sn-edge" aria-hidden="true">', 'hero demo')
    h = sub1(h, g1, g1 + '\n' + scene2(t) % words + '\n</div>', 'hero scenes')
    sec['top'] = h

    # ---------- strip ----------
    sec['sn-strip'] = rx1(sec['sn-strip'], r'<div class="meta">.*?</div>',
                          '<div class="meta">%s</div>' % ''.join('<span>%s%s</span>' % (CHECK, x) for x in t['meta']), 'strip meta')

    # ---------- lead the reader: what you already agree with -> what you can't know -> what that costs ----------
    gap = ('<div class="sn-w"><div class="sn-gapq sn-g rv"><h3 class="sn-h">%s</h3><ul>%s</ul><p class="a">%s</p><p class="b">%s</p></div></div>\n</section>'
           % (t['gap_h'], ''.join('<li><i>?</i><span>%s</span></li>' % x for x in t['gap_q']), t['gap_a'], t['gap_b']))
    sec['first'] = rx1(sec['first'], r'</section>$', gap, 'first end')
    sec['danger'] = rx1(sec['danger'], r'</section>$', bridge(t['brg_danger']), 'danger end')

    # ---------- how it works: say what happens at each stop ----------
    caps = iter(t['nodes'])
    sec['how'], n = re.subn(r'(<div class="sn-node">.*?)</div>', lambda m: m.group(1) + '<small>%s</small></div>' % next(caps), sec['how'], flags=re.S)
    if n != 3:
        raise SystemExit('expected 3 pipeline nodes, found %d' % n)

    # ---------- why: the proof line, where the doubt is ----------
    sec['why'] = sub1(sec['why'], '</ul></div>',
                      '</ul><div class="sn-proof"><span class="k"><i></i>%s</span><p>%s</p></div></div>' % (t['proof'], proof_line), 'why list')

    # ---------- try it: a private-chat message, and where each one was sent ----------
    y = sec['try']
    ctx = [0, 0, 1, 1]
    for i in range(4):
        y = rx1(y, r'<label for="snq%d" class="q q%d">(.*?)</label>' % (i, i),
                lambda m, i=i: '<label for="snq%d" class="q q%d"><span>%s</span><i class="cx">%s</i></label>' % (i, i, m.group(1), t['cx'][ctx[i]]), 'try label')
    y = sub1(y, '<input type="radio" name="snq" id="snq3" class="sr">',
             '<input type="radio" name="snq" id="snq3" class="sr"><input type="radio" name="snq" id="snq4" class="sr">', 'try radio')
    y = sub1(y, '</label></div>', '</label><label for="snq4" class="q q4"><span>%s</span><i class="cx">%s</i></label></div>' % (t['q4'], t['cx'][1]), 'try labels end')
    top = re.search(r'<div class="top"><span class="spin"></span>(.*?)</div>', y).group(1)
    r4 = ('<div class="r r4 h"><div class="top"><span class="spin"></span>%s</div><span class="bar"><i></i></span>'
          '<div class="v"><b>%s</b><em class="hi">!</em></div><p>%s</p></div>' % (top, t['r4'], t['r4p']))
    y = sub1(y, '</p></div></div>\n</div>\n</div>\n</section>', '</p></div>' + r4 + '</div>\n</div>\n</div>\n</section>', 'try results end')
    sec['try'] = rx1(y, r'</section>$', bridge(t['brg_try']), 'try end')

    # ---------- what it catches ----------
    f = sec['features']
    five = re.search(r'<div class="sn-5">.*?(?=\n<h3 class="sn-h sn-outh)', f, re.S).group(0)
    titles = iter(t['risks'])
    five2, n = re.subn(r'<h4>[^<]*</h4>', lambda m: '<h4>%s</h4>' % next(titles), five)
    if n != 5:
        raise SystemExit('expected 5 risk cards, found %d' % n)
    rel = ('<div class="sn-rel rv"><div class="hd"><h3 class="sn-h">%s</h3><p>%s</p></div><div class="g">%s</div></div>'
           % (t['rel_h'], t['rel_p'], ''.join('<div class="c sn-g">%s<b>%s</b><span>%s</span></div>' % (v, a, b)
                                              for v, (a, b) in zip((SVG_ONE, SVG_MANY, SVG_QUIET), t['rel']))))
    sec['features'] = sub1(f, five, five2 + '\n' + rel, 'features')

    # ---------- early warning ----------
    p = sec['predict']
    li = re.search(r'<ul class="sn-prl">(<li><i>.*?</i>)', p, re.S).group(1)
    p = rx1(p, r'(<ul class="sn-prl">.*?)</ul>',
            lambda m: m.group(1) + li + t['pr_li'] + '</li></ul><p class="sn-learn"><i>' + IC_LOOP + '</i><span>' + t['learn'] + '</span></p>', 'predict list')
    p = rx1(p, r'<g class="tag">(<rect[^>]*/><text[^>]*>[^<]*</text>)</g>', r'<g class="tag"><g class="tg2">\1</g></g>', 'chart tag')
    sec['predict'] = p

    # ---------- the cost of not knowing ----------
    btn = ('<button type="button" class="sn-morebtn" aria-expanded="false" data-more="%s" data-less="%s"><span>%s</span>%s</button>\n'
           % (t['more'], t['less'], t['more'], IC_DOWN))
    sec['cost'] = sub1(sec['cost'], '<div class="sn-costq">', btn + '<div class="sn-costq">', 'cost')

    # ---------- a call to action at the end of the "how it protects" chapter ----------
    mid = re.search(r'<div class="sn-w sn-mid">.*?</div>', sec['together'], re.S).group(0)
    sec['advisor'] = rx1(sec['advisor'], r'</section>$', mid + '\n</section>', 'advisor end')

    # ---------- connect together: why the child will agree ----------
    yes = ('<div class="sn-w"><div class="sn-yes rv"><div class="hd"><h3 class="sn-h">%s</h3><p>%s</p></div><div class="g">%s</div><p class="end">%s</p></div></div>\n'
           % (t['yes_h'], t['yes_p'],
              ''.join('<div class="c sn-g"><i>%s</i><b>%s</b><span>%s</span></div>' % (ic, a, b) for ic, (a, b) in zip(IC_YES, t['yes'])),
              t['yes_end']))
    sec['together'] = sub1(sec['together'], mid, yes + mid, 'together reasons')

    # ---------- pricing: the plan name alone ----------
    sec['pricing'] = re.sub(r'(<div class="prh"><h3>[^<]*?) ?<small>[^<]*</small>(</h3>)', r'\1\2', sec['pricing'])
    if re.search(r'<div class="prh"><h3>[^<]*<small', sec['pricing']):
        raise SystemExit('plan name still carries a translation')

    # ---------- FAQ: the hard questions ----------
    q = sec['faq']
    icon = re.search(r'<summary>[^<]*(<i>.*?</i>)</summary>', q, re.S).group(1)
    hard = ''.join('<details><summary>%s%s</summary><p>%s</p></details>' % (a, icon, b) for a, b in t['faq'])
    sec['faq'] = sub1(q, '</details></div>',
                      '</details></div>\n<div class="sn-faqh rv"><h3 class="sn-h">%s</h3><p>%s</p></div>\n<div class="sn-faq">%s</div>'
                      % (t['faq_h'], t['faq_p'], hard), 'faq end')

    sec['why'] = rx1(sec['why'], r'</section>$', bridge(t['brg_why']), 'why end')

    # ---------- one sentence per line, so no paragraph reads as a block ----------
    def lines(m):
        return m.group(1) + sentence_lines(m.group(2)) + m.group(3)
    for k in ORDER:
        x = sec[k]
        x = re.sub(r'(<(p|h2|h3)\b(?![^>]*price-notes)[^>]*>)(.*?)(</\2>)', lambda m: m.group(1) + sentence_lines(m.group(3)) + m.group(4), x, flags=re.S)
        x = re.sub(r'(</b><span>)(.*?)(</span>)', lines, x, flags=re.S)
        x = re.sub(r'(<li><i>(?:(?!</li>).)*?</i><span>)(.*?)(</span></li>)', lines, x, flags=re.S)
        x = re.sub(r'(<div class="(?:tone|prpriv)">)(.*?)(</div>)', lines, x, flags=re.S)
        sec[k] = x

    s = head + '\n'.join(sec[k] for k in ORDER) + tail

    # ---------- structured data: the new questions ----------
    ld = re.search(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)
    data = json.loads(ld.group(1))
    for node in data['@graph']:
        if node['@type'] == 'FAQPage':
            node['mainEntity'] += [{'@type': 'Question', 'name': a, 'acceptedAnswer': {'@type': 'Answer', 'text': b}} for a, b in t['faq']]
            break
    else:
        raise SystemExit('no FAQPage in structured data')
    s = s.replace(ld.group(1), json.dumps(data, ensure_ascii=False))

    # ---------- styles and script ----------
    i = s.rindex('</style>')
    s = s[:i] + CSS + s[i:]
    s = sub1(s, '<script src="/cta.js" defer></script>', '<script>' + JS + '</script>\n<script src="/cta.js" defer></script>', 'scripts')

    if mode == 'preview':
        s = rx1(s, r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="noindex, nofollow">', 'robots')
        s = re.sub(r'<link rel="(?:canonical|alternate)"[^>]*>\n', '', s)
        s = re.sub(r'<script async src="https://www\.googletagmanager\.com/gtag/js[^>]*></script>\n', '', s)
        s = s.replace('<script src="/analytics.js"></script>\n', '').replace('<script src="/consent.js" defer></script>\n', '')
        s = re.sub(r'(<link href=")(?:\.\./)?((?:favicon|assets/)[^"]*" rel=)', r'\1/\2', s)
        for l in T:  # language switch stays inside the preview
            s = s.replace('<a href="%s" lang="%s"' % ('/' if l == 'en' else '/%s/' % l, l),
                          '<a href="%s" lang="%s"' % ('/preview/' if l == 'en' else '/preview/%s/' % l, l))
        out = ROOT / 'preview' / ('' if lang == 'en' else lang) / 'index.html'
    else:
        out = ROOT / ('' if lang == 'en' else lang) / 'index.html'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(s, encoding='utf-8')
    print('%s -> %s (%d bytes)' % (lang, out.relative_to(ROOT), len(s.encode('utf-8'))))


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'preview'
    if mode not in ('preview', 'live'):
        raise SystemExit(__doc__)
    for lang in (sys.argv[2:] or list(T)):
        build(lang, mode)
