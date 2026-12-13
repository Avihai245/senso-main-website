#!/usr/bin/env python3
"""Homepage v2: new page order, private-chat messaging, mobile clarity, hard FAQ.

Reads the untouched homepages from _src/home-base/{lang}.html and writes the
restructured page. Nothing in the base files is edited by hand, so the change
can be re-run, reviewed and rolled back as one step.

    python3 _src/home_v2.py preview        # -> /preview/ and /preview/<lang>/  (noindex), all six languages
    python3 _src/home_v2.py live           # -> /index.html and /<lang>/index.html
    python3 _src/home_v2.py preview he     # one language only
"""
import json
import re
import sys
from pathlib import Path

import perf

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
CSS = (SRC / 'home-v2' / 'v2.css').read_text(encoding='utf-8')
JS = (SRC / 'home-v2' / 'v2.js').read_text(encoding='utf-8')
# Copy edits from the native-language review of each page: {lang: [[old, new], ...]}, applied to the text of the base page.
FIXES = json.loads((SRC / 'home-v2' / 'copy_fixes.json').read_text(encoding='utf-8'))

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

# 7-day free trial (Dec 2026): a line above the headline, the main button and the line under it, and a tag on each plan card.
TRIAL = {
 'en': dict(line='Try Senso free for 7 days', cta='Start your 7-day free trial', note='No charge until day 7. Cancel anytime.', tag='7 days free'),
 'he': dict(line='נסו את Senso חינם ל-7 ימים', cta='התחילו 7 ימים חינם', note='בלי חיוב עד היום השביעי. ביטול בלחיצה, בכל רגע.', tag='7 ימים חינם'),
 'es': dict(line='Pruebe Senso gratis durante 7 días', cta='Empiece su prueba gratis de 7 días', note='Sin cargo hasta el día 7. Cancele cuando quiera.', tag='7 días gratis'),
 'fr': dict(line='Essayez Senso gratuitement pendant 7 jours', cta='Commencer mon essai gratuit de 7 jours', note='Aucun prélèvement avant le 7e jour. Résiliable à tout moment.', tag='7 jours offerts'),
 'de': dict(line='Testen Sie Senso 7 Tage kostenlos', cta='7 Tage kostenlos testen', note='Keine Abbuchung vor dem 7. Tag. Jederzeit kündbar.', tag='7 Tage gratis'),
 'ar': dict(line='جرّبوا Senso مجانًا لمدة 7 أيام', cta='ابدأوا تجربة مجانية لمدة 7 أيام', note='لا خصم قبل اليوم السابع. يمكنكم الإلغاء في أي وقت.', tag='7 أيام مجانًا'),
}
IC_GIFT = ('<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" '
           'stroke-linejoin="round" aria-hidden="true"><rect x="3" y="8" width="18" height="5" rx="1"/><path d="M12 8v13"/>'
           '<path d="M19 13v6a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2v-6"/><path d="M7.5 8a2.5 2.5 0 0 1 0-5C11 3 12 8 12 8s1-5 4.5-5a2.5 2.5 0 0 1 0 5"/></svg>')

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
  gap_h='Three questions. Be honest.',
  gap_q=['Do you know what was said to your child today?', 'If someone threatened them in a private chat, would you know?', 'If a group was started without them, would they tell you?'],
  gap_a="If you answered “not sure” to even one, you're not alone.",
  gap_b="Most parents don't know. Not because they don't care, but because they have no way of knowing.",
  brg_why='Now picture the exact same week, twice.',
  brg_danger="The difference between the two endings isn't luck. It's one alert, in time.",
  brg_try='You just told the difference between a joke and real danger. Senso does that for every message, around the clock.',
  yes_h='Why would your child agree?',
  yes_p="Because Senso is built so your child can live with it too. Four things you can tell them:",
  yes=[("You don't read their messages", "You only see what's out of the ordinary. Everything else stays private."),
       ('Some chats stay out of it', "You can exclude contacts, a boyfriend or girlfriend for example. An excluded chat isn't analyzed, and never triggers an alert."),
       ('It catches things before they get worse', 'Senso spots a pattern that could turn into exclusion or grooming, and warns you early.'),
       ('Senso alerts. You decide.', "It doesn't decide for you, or for your child. It just makes sure you know in time.")],
  yes_end='A child who knows the rules agrees far more easily.',
  cx=('Group', 'Private'),
  q4="you're a nobody. don't talk to me again", r4='Bullying in a private chat',
  r4p='A direct put-down, one child to another, in a private chat, with no joking tone. No group and no audience needed: you get an alert with guidance for the conversation.',
  risks=['Bullying', 'Dangerous strangers', 'Sextortion', 'Violence', 'Distress'],
  rel_h='Not just in groups. One on one, too.',
  rel_p="Senso analyzes every conversation your child is part of, private and group, because harm doesn't always happen in front of the whole class.",
  rel=[('One child against another', 'A private chat that turns into insults, put-downs or threats.'),
       ('Several kids on one', 'A few kids cursing at or ganging up on the same child, in a group or in private.'),
       ('A close friend gone quiet', "Their best friend hasn't written in a long time. Silence can be a sign too.")],
  pr_li='A close friendship fading or going silent',
  learn='Senso analyzes every conversation your child is part of, private and group, and learns their world over time, so alerts keep getting more accurate.',
  more='More data', less='Less data',
  faq_h='And the hard questions.', faq_p='The ones parents ask right before deciding. Straight answers.',
  faq=[
   ('Does Senso only work in group chats?',
    'No. Senso analyzes every conversation your child is part of on WhatsApp: one-on-one chats as well as groups. It picks up one child hurting another in a private chat, several kids ganging up on one, and quiet changes too, like a close friend who has stopped writing.'),
   ('Can my child just disconnect Senso, or delete messages?',
    "They can disconnect it, because the connection is a linked device on their own WhatsApp. But not without you knowing: you get a push notification and an email, and the app shows the connection as disconnected. As for deleting: Senso checks messages as they arrive, so deleting one later doesn't undo what was already checked, and repeated deleting is itself a signal Senso pays attention to. Still, no system sees everything. That's why we recommend connecting together, openly: a child who understands why it's there is less likely to look for a way around it."),
   ("Isn't this spying? How is it different from a monitoring app?",
    "A monitoring app shows the parent everything. Senso is built the other way around: you don't scroll through your child's chats, and you see something only when it involves a risk. There is no hidden mode. The connection is made from your child's phone, together with them, after you've explained it and they've agreed."),
   ('Can the AI get it wrong?',
    "Yes, and we'd rather say so ourselves. Senso can alert you to something that turns out to be a joke, and it can also miss things. That's why every alert comes with its context, and why you mark whether it was right, so similar alerts in that chat adjust. A lack of alerts is not a promise that everything is fine, and Senso doesn't replace your relationship with your child."),
   ('What about the other kids in the chat? Will I see what they write?',
    "Only what's relevant to a risk to your child. Senso doesn't open the group to you, and it isn't built to follow other people's children. When there is an alert, you see only what relates to it, depending on the risk level, so you can understand what happened and act in a way that respects everyone."),
   ("What happens to my child's data? Do you sell it, or train AI on it?",
    "We don't sell personal data, and we don't use children's messages for advertising. The AI provider that analyzes the messages doesn't train its models on them. Senso improves from your feedback on alerts. And you can delete your account and your data at any time."),
  ]),
}


T.update({
 'es': dict(
  faq_nav='Preguntas', menu='Menú',
  lead=('Senso es el escudo silencioso de su hijo en WhatsApp: detecta solo',
        'Senso es el escudo silencioso de su hijo en WhatsApp, en chats privados y en grupos: detecta solo'),
  tabs=('Grupo de clase', 'Chat privado'), tabs_label='Dónde ocurre',
  s2=dict(lbl='Lo que está pasando ahora en un chat privado de Daniel',
          m=['Te vi solo en el recreo 😂', 'No vales nada', 'Ya, déjame en paz', 'Si se lo cuentas a alguien, estás muerto', 'Mañana te espero a la salida'],
          tg=['Humillación', 'Amenaza', 'Violencia'], det='Senso detectó acoso y una amenaza',
          kid='Solo estoy cansado, papá', kidby='Daniel le escribe',
          al='Amenaza en un chat privado', alp='Un compañero de clase está amenazando a Daniel. Así puede hablarlo esta noche.'),
  meta=['Chats privados y grupos', 'También mensajes de voz', 'Las 24 horas'],
  nodes=['Todos los chats, privados y de grupo', 'Entiende el contexto, no palabras clave', 'Una alerta solo cuando hay riesgo'],
  proof='Ya ha ocurrido',
  gap_h='Tres preguntas. Con sinceridad.',
  gap_q=['¿Sabe qué le han escrito hoy a su hijo?', 'Si alguien lo amenazara por privado, ¿se enteraría usted?', 'Si crearan un grupo sin él, ¿se lo contaría?'],
  gap_a='Si a alguna ha respondido «no lo tengo claro», no le pasa solo a usted.',
  gap_b='La mayoría de los padres no lo sabe. No porque no les importe, sino porque no tienen forma de saberlo.',
  brg_why='Ahora imagine exactamente la misma semana, dos veces.',
  brg_danger='La diferencia entre los dos finales no es la suerte. Es una alerta, a tiempo.',
  brg_try='Acaba de distinguir una broma de un peligro. Senso lo hace con cada mensaje, las 24 horas.',
  yes_h='¿Por qué aceptaría su hijo?',
  yes_p='Porque Senso está pensado para que su hijo también se sienta cómodo. Cuatro cosas que puede decirle:',
  yes=[('Usted no lee sus mensajes', 'Solo ve lo que se sale de lo normal. Todo lo demás sigue siendo privado.'),
       ('Hay chats que quedan fuera', 'Puede excluir contactos, por ejemplo a la pareja de su hijo. Un chat excluido no se analiza y nunca genera alertas.'),
       ('Detecta los problemas antes de que vayan a más', 'Senso reconoce una tendencia que puede acabar en exclusión o en grooming, y le avisa pronto.'),
       ('Senso avisa. Usted decide.', 'No decide por usted ni por su hijo. Solo se asegura de que usted lo sepa a tiempo.')],
  yes_end='Un hijo que conoce las reglas acepta con mucha más facilidad.',
  cx=('Grupo', 'Privado'),
  q4='no eres nadie. no me vuelvas a hablar', r4='Acoso en un chat privado',
  r4p='Una humillación directa, de un niño a otro, en un chat privado y sin tono de broma. No hace falta grupo ni público: recibe una alerta con orientación para la conversación.',
  risks=['Acoso escolar', 'Desconocidos peligrosos', 'Sextorsión', 'Violencia', 'Angustia'],
  rel_h='No solo en grupos. También en privado.',
  rel_p='Senso analiza todas las conversaciones de su hijo, privadas y de grupo, porque el daño no siempre ocurre delante de toda la clase.',
  rel=[('Un niño contra otro', 'Un chat privado que deriva en insultos, humillaciones o amenazas.'),
       ('Varios contra uno', 'Varios niños que insultan u hostigan al mismo niño, en un grupo o por privado.'),
       ('Un amigo íntimo que desaparece', 'Su mejor amigo lleva mucho tiempo sin escribirle. El silencio también puede ser una señal.')],
  pr_li='Una amistad cercana que se enfría o se apaga',
  learn='Senso analiza todas las conversaciones de su hijo, privadas y de grupo, y va conociendo su entorno con el tiempo. Así las alertas son cada vez más precisas.',
  more='Más datos', less='Menos datos',
  faq_h='Y las preguntas difíciles.', faq_p='Las que surgen justo antes de decidir. Respuestas claras.',
  faq=[
   ('¿Senso solo funciona en grupos?',
    'No. Senso analiza todas las conversaciones de su hijo en WhatsApp: los chats privados, de tú a tú, y también los grupos. Detecta a un niño que hace daño a otro en un chat privado, a varios que se meten con uno solo, y también los cambios silenciosos, como un amigo íntimo que ha dejado de escribir.'),
   ('¿Puede mi hijo desconectar Senso sin más, o borrar mensajes?',
    'Puede desconectarlo, porque la conexión es un dispositivo vinculado en su propio WhatsApp. Pero no sin que usted lo sepa: recibe una notificación push y un correo, y la aplicación muestra la conexión como desconectada. En cuanto a borrar: Senso revisa los mensajes a medida que llegan, así que borrarlos después no deshace lo que ya se revisó, y borrar una y otra vez es en sí una señal a la que Senso presta atención. Aun así, ningún sistema lo ve todo. Por eso recomendamos conectarlo juntos y con transparencia: un hijo que entiende por qué está ahí busca menos la forma de esquivarlo.'),
   ('¿Esto no es espiar? ¿En qué se diferencia de una aplicación de vigilancia?',
    'Una aplicación de vigilancia se lo muestra todo a los padres. Senso funciona justo al revés: usted no recorre los chats de su hijo y solo ve algo cuando hay un riesgo. No existe un modo oculto. La conexión se hace desde el teléfono de su hijo, junto a él, después de explicárselo y de que haya aceptado.'),
   ('¿Puede equivocarse la IA?',
    'Sí, y preferimos decirlo nosotros. Senso puede avisarle de algo que resulte ser una broma, y también puede pasar algo por alto. Por eso cada alerta llega con su contexto, y usted indica si era correcta, para que las alertas parecidas de ese chat se ajusten. Que no haya alertas no garantiza que todo vaya bien, y Senso no sustituye la relación con su hijo.'),
   ('¿Y los demás niños del chat? ¿Veré lo que escriben?',
    'Solo lo que tiene que ver con un riesgo para su hijo. Senso no le abre el grupo ni está pensado para seguir a los hijos de otras personas. Cuando hay una alerta, usted ve únicamente lo relacionado con ella, según el nivel de riesgo, para entender qué ha pasado y actuar con respeto hacia todos.'),
   ('¿Qué pasa con los datos de mi hijo? ¿Los venden o entrenan IA con ellos?',
    'No vendemos datos personales ni usamos los mensajes de los niños para publicidad. El proveedor de IA que analiza los mensajes no entrena sus modelos con ellos. Senso mejora con sus valoraciones de las alertas. Y puede eliminar su cuenta y sus datos en cualquier momento.'),
  ]),
 'fr': dict(
  faq_nav='FAQ', menu='Menu',
  lead=('Senso est le bouclier discret de votre enfant sur WhatsApp : il repère',
        'Senso est le bouclier discret de votre enfant sur WhatsApp, dans les discussions privées comme dans les groupes : il repère'),
  tabs=('Groupe de classe', 'Discussion privée'), tabs_label='Où cela se passe',
  s2=dict(lbl='Ce qui se passe en ce moment dans une discussion privée de Daniel',
          m=["Je t'ai vu tout seul à la récré 😂", "T'es qu'un nul", 'Arrête, laisse-moi tranquille', "Si t'en parles à quelqu'un, t'es mort", "Demain je t'attends à la sortie"],
          tg=['Humiliation', 'Menace', 'Violence'], det='Senso a détecté du harcèlement et une menace',
          kid='Juste fatigué, papa', kidby='Daniel, qui vous écrit',
          al='Menace dans une discussion privée', alp='Un camarade de classe menace Daniel. Voici comment en parler ce soir.'),
  meta=['Discussions privées et groupes', 'Les messages vocaux aussi', 'Jour et nuit'],
  nodes=['Toutes les discussions, privées et de groupe', 'Comprend le contexte, pas des mots-clés', 'Une alerte seulement en cas de risque'],
  proof='Déjà arrivé',
  gap_h='Trois questions. En toute franchise.',
  gap_q=["Savez-vous ce qu'on a écrit à votre enfant aujourd'hui ?", "Si quelqu'un le menaçait en privé, le sauriez-vous ?", 'Si un groupe se créait sans lui, vous le dirait-il ?'],
  gap_a="Si vous avez répondu « je ne sais pas » ne serait-ce qu'une fois, vous n'êtes pas un cas isolé.",
  gap_b="La plupart des parents ne le savent pas. Non par indifférence, mais parce qu'ils n'ont aucun moyen de le savoir.",
  brg_why='Imaginez maintenant exactement la même semaine, deux fois.',
  brg_danger='La différence entre les deux fins ne tient pas à la chance. Elle tient à une alerte, reçue à temps.',
  brg_try="Vous venez de distinguer une blague d'un danger. Senso le fait pour chaque message, jour et nuit.",
  yes_h='Pourquoi votre enfant accepterait-il ?',
  yes_p="Parce que Senso est conçu pour que votre enfant s'y sente à l'aise, lui aussi. Quatre choses que vous pouvez lui dire :",
  yes=[('Vous ne lisez pas ses messages', "Vous ne voyez que ce qui sort de l'ordinaire. Tout le reste demeure privé."),
       ('Certaines discussions restent en dehors', "Vous pouvez exclure des contacts, son petit ami ou sa petite amie par exemple. Une discussion exclue n'est pas analysée et ne déclenche jamais d'alerte."),
       ("Les problèmes sont repérés avant de s'aggraver", 'Senso repère une tendance qui pourrait mener à une exclusion ou à du pédopiégeage, et vous prévient tôt.'),
       ('Senso alerte. Vous décidez.', 'Il ne décide ni à votre place, ni à celle de votre enfant. Il veille seulement à ce que vous sachiez à temps.')],
  yes_end='Un enfant qui connaît les règles accepte bien plus facilement.',
  cx=('Groupe', 'Privé'),
  q4="t'es rien. me parle plus jamais", r4='Harcèlement dans une discussion privée',
  r4p="Une humiliation directe, d'un enfant à un autre, dans une discussion privée, sans le ton de la plaisanterie. Pas besoin de groupe ni de public : vous recevez une alerte avec des conseils pour en parler.",
  risks=['Harcèlement scolaire', 'Inconnus dangereux', 'Sextorsion', 'Violence', 'Détresse'],
  rel_h='Pas seulement dans les groupes. En tête-à-tête aussi.',
  rel_p='Senso analyse toutes les conversations autour de votre enfant, privées et de groupe, car le mal ne se fait pas toujours devant toute la classe.',
  rel=[('Un enfant contre un autre', 'Une discussion privée qui tourne aux insultes, aux humiliations ou aux menaces.'),
       ('Plusieurs contre un seul', "Plusieurs enfants qui insultent le même enfant ou s'acharnent sur lui, dans un groupe ou en privé."),
       ('Un ami proche qui disparaît', 'Son meilleur ami ne lui écrit plus depuis longtemps. Le silence aussi peut être un signe.')],
  pr_li="Un ami proche qui s'éloigne ou se tait",
  learn='Senso analyse toutes les conversations autour de votre enfant, privées et de groupe, et apprend à connaître son entourage au fil du temps. Les alertes gagnent ainsi en précision.',
  more='Plus de chiffres', less='Moins de chiffres',
  faq_h='Et les questions difficiles.', faq_p="Celles que l'on se pose juste avant de se décider. Des réponses franches.",
  faq=[
   ('Senso ne fonctionne-t-il que dans les groupes ?',
    "Non. Senso analyse toutes les conversations autour de votre enfant sur WhatsApp : les discussions privées, en tête-à-tête, comme les groupes. Il repère un enfant qui en blesse un autre dans une discussion privée, plusieurs enfants qui s'acharnent sur un seul, et aussi les changements silencieux, comme un ami proche qui a cessé d'écrire."),
   ('Mon enfant peut-il simplement déconnecter Senso, ou supprimer des messages ?',
    "Il peut le déconnecter, car Senso figure parmi les appareils connectés de son propre WhatsApp. Mais pas à votre insu : vous recevez une notification push et un e-mail, et l'application affiche la connexion comme déconnectée. Quant à la suppression : Senso vérifie les messages dès leur arrivée. En supprimer un plus tard n'annule donc pas ce qui a déjà été vérifié, et des suppressions répétées sont en elles-mêmes un signal auquel Senso prête attention. Cela dit, aucun système ne voit tout. C'est pourquoi nous recommandons de connecter Senso ensemble, en toute transparence : un enfant qui comprend pourquoi il est là cherche moins à le contourner."),
   ("N'est-ce pas de l'espionnage ? Quelle différence avec une application de surveillance ?",
    "Une application de surveillance montre tout aux parents. Senso est conçu à l'inverse : vous ne parcourez pas les discussions de votre enfant, et vous ne voyez quelque chose que lorsqu'il y a un risque. Il n'existe pas de mode caché. La connexion se fait depuis le téléphone de votre enfant, avec lui, une fois que vous lui avez expliqué et qu'il a accepté."),
   ("L'IA peut-elle se tromper ?",
    "Oui, et nous préférons le dire nous-mêmes. Senso peut vous alerter pour quelque chose qui se révèle être une blague, et il peut aussi passer à côté de quelque chose. C'est pourquoi chaque alerte arrive avec son contexte, et vous indiquez si elle était justifiée, afin que les alertes semblables de cette discussion s'ajustent. L'absence d'alerte ne garantit pas que tout va bien, et Senso ne remplace pas votre relation avec votre enfant."),
   ("Et les autres enfants de la discussion ? Verrai-je ce qu'ils écrivent ?",
    "Uniquement ce qui concerne un risque pour votre enfant. Senso ne vous ouvre pas le groupe, et il n'est pas fait pour suivre les enfants des autres. En cas d'alerte, vous ne voyez que ce qui s'y rapporte, selon le niveau de risque, pour comprendre ce qui s'est passé et agir dans le respect de chacun."),
   ('Que deviennent les données de mon enfant ? Sont-elles vendues, ou servent-elles à entraîner une IA ?',
    "Nous ne vendons pas de données personnelles et nous n'utilisons pas les messages des enfants à des fins publicitaires. Le fournisseur d'IA qui analyse les messages n'entraîne pas ses modèles avec eux. Senso s'améliore grâce à vos retours sur les alertes. Et vous pouvez supprimer votre compte et vos données à tout moment."),
  ]),
 'de': dict(
  faq_nav='FAQ', menu='Menü',
  lead=('Senso ist der stille Schutzschild Ihres Kindes auf WhatsApp: Es erkennt',
        'Senso ist der stille Schutzschild Ihres Kindes auf WhatsApp, in privaten Chats und in Gruppen: Es erkennt'),
  tabs=('Klassengruppe', 'Privater Chat'), tabs_label='Wo es passiert',
  s2=dict(lbl='Was gerade in Daniels privatem Chat passiert',
          m=['Hab dich in der Pause allein gesehen 😂', 'Du bist so ein Loser', 'Hör auf, lass mich in Ruhe', 'Wenn du das jemandem sagst, bist du dran', 'Morgen nach der Schule warte ich auf dich'],
          tg=['Demütigung', 'Drohung', 'Gewalt'], det='Senso hat Mobbing und eine Drohung erkannt',
          kid='Bin nur müde, Papa', kidby='Daniel schreibt Ihnen',
          al='Drohung im privaten Chat', alp='Ein Mitschüler bedroht Daniel. So sprechen Sie es heute Abend an.'),
  meta=['Private Chats und Gruppen', 'Auch Sprachnachrichten', 'Rund um die Uhr'],
  nodes=['Alle Chats, privat und in Gruppen', 'Versteht Kontext, nicht Schlagwörter', 'Warnung nur bei einem Risiko'],
  proof='Bereits passiert',
  gap_h='Drei Fragen. Ganz ehrlich.',
  gap_q=['Wissen Sie, was Ihrem Kind heute geschrieben wurde?', 'Wenn jemand Ihr Kind im privaten Chat bedrohen würde: Wüssten Sie davon?', 'Wenn eine Gruppe ohne Ihr Kind gegründet würde: Würde es Ihnen davon erzählen?'],
  gap_a='Wenn Sie auch nur einmal „nicht sicher“ geantwortet haben, sind Sie damit nicht allein.',
  gap_b='Die meisten Eltern wissen es nicht. Nicht aus Gleichgültigkeit, sondern weil sie es gar nicht wissen können.',
  brg_why='Stellen Sie sich nun genau dieselbe Woche vor, zweimal.',
  brg_danger='Der Unterschied zwischen den beiden Enden ist kein Glück. Es ist eine einzige Warnung, rechtzeitig.',
  brg_try='Sie haben gerade Spaß von Gefahr unterschieden. Senso tut das bei jeder Nachricht, rund um die Uhr.',
  yes_h='Warum sollte Ihr Kind zustimmen?',
  yes_p='Weil Senso so gebaut ist, dass auch Ihr Kind gut damit leben kann. Vier Dinge, die Sie ihm sagen können:',
  yes=[('Sie lesen seine Nachrichten nicht', 'Sie sehen nur, was aus dem Rahmen fällt. Alles andere bleibt privat.'),
       ('Manche Chats bleiben außen vor', 'Sie können Kontakte ausschließen, zum Beispiel den Freund oder die Freundin. Ein ausgeschlossener Chat wird nicht analysiert und löst nie eine Warnung aus.'),
       ('Probleme fallen auf, bevor sie größer werden', 'Senso erkennt eine Entwicklung, die in Ausgrenzung oder Cybergrooming münden könnte, und warnt Sie früh.'),
       ('Senso warnt. Sie entscheiden.', 'Es entscheidet weder für Sie noch für Ihr Kind. Es sorgt nur dafür, dass Sie rechtzeitig Bescheid wissen.')],
  yes_end='Ein Kind, das die Regeln kennt, stimmt viel leichter zu.',
  cx=('Gruppe', 'Privat'),
  q4='du bist ein niemand. schreib mir nie wieder', r4='Mobbing im privaten Chat',
  r4p='Eine direkte Demütigung von Kind zu Kind im privaten Chat, ohne scherzhaften Ton. Auch ohne Gruppe und ohne Publikum erhalten Sie eine Warnung mit Hinweisen für das Gespräch.',
  risks=['Mobbing', 'Gefährliche Fremde', 'Sextortion', 'Gewalt', 'Seelische Not'],
  rel_h='Nicht nur in Gruppen. Auch unter vier Augen.',
  rel_p='Senso analysiert alle Gespräche rund um Ihr Kind, private und in Gruppen, denn Verletzungen passieren nicht immer vor der ganzen Klasse.',
  rel=[('Ein Kind gegen ein anderes', 'Ein privater Chat, der in Beschimpfungen, Demütigungen oder Drohungen umschlägt.'),
       ('Mehrere gegen eines', 'Mehrere Kinder, die dasselbe Kind beschimpfen oder fertigmachen, in einer Gruppe oder privat.'),
       ('Ein enger Freund, der verstummt', 'Der beste Freund schreibt schon lange nicht mehr. Auch Schweigen kann ein Zeichen sein.')],
  pr_li='Ein enger Kontakt, der sich zurückzieht oder verstummt',
  learn='Senso analysiert alle Gespräche rund um Ihr Kind, private und in Gruppen, und lernt sein Umfeld mit der Zeit kennen. So werden die Warnungen immer genauer.',
  more='Mehr Zahlen', less='Weniger Zahlen',
  faq_h='Und die schwierigen Fragen.', faq_p='Die Fragen, die man sich kurz vor der Entscheidung stellt. Ehrliche Antworten.',
  faq=[
   ('Funktioniert Senso nur in Gruppen?',
    'Nein. Senso analysiert alle Gespräche rund um Ihr Kind auf WhatsApp: private Chats unter vier Augen ebenso wie Gruppen. Es erkennt, wenn ein Kind ein anderes im privaten Chat verletzt, wenn mehrere Kinder auf eines losgehen, und auch stille Veränderungen, etwa einen engen Freund, der nicht mehr schreibt.'),
   ('Kann mein Kind Senso einfach trennen oder Nachrichten löschen?',
    'Trennen kann es Senso, denn die Verbindung ist ein verknüpftes Gerät in seinem eigenen WhatsApp. Aber nicht, ohne dass Sie es erfahren: Sie erhalten eine Push-Mitteilung und eine E-Mail, und die App zeigt die Verbindung als getrennt an. Zum Löschen: Senso prüft Nachrichten, sobald sie eintreffen. Späteres Löschen macht also nicht rückgängig, was bereits geprüft wurde, und wiederholtes Löschen ist selbst ein Signal, auf das Senso achtet. Trotzdem sieht kein System alles. Deshalb empfehlen wir, Senso gemeinsam und offen zu verbinden: Ein Kind, das versteht, warum es da ist, sucht seltener nach einem Weg daran vorbei.'),
   ('Ist das nicht Spionage? Worin unterscheidet sich Senso von einer Überwachungs-App?',
    'Eine Überwachungs-App zeigt den Eltern alles. Senso ist genau andersherum gebaut: Sie scrollen nicht durch die Chats Ihres Kindes und sehen nur dann etwas, wenn darin ein Risiko steckt. Einen versteckten Modus gibt es nicht. Die Verbindung wird über das Handy Ihres Kindes hergestellt, gemeinsam mit ihm, nachdem Sie es erklärt haben und Ihr Kind zugestimmt hat.'),
   ('Kann sich die KI irren?',
    'Ja, und das sagen wir lieber selbst. Senso kann vor etwas warnen, das sich als Scherz herausstellt, und es kann auch etwas übersehen. Deshalb kommt jede Warnung mit ihrem Kontext, und Sie geben an, ob sie berechtigt war, damit ähnliche Warnungen in diesem Chat angepasst werden. Bleibt eine Warnung aus, ist das kein Versprechen, dass alles in Ordnung ist, und Senso ersetzt nicht Ihre Beziehung zu Ihrem Kind.'),
   ('Was ist mit den anderen Kindern im Chat? Sehe ich, was sie schreiben?',
    'Nur das, was für ein Risiko für Ihr Kind relevant ist. Senso gibt Ihnen keinen Einblick in die ganze Gruppe und ist nicht dafür gemacht, die Kinder anderer zu beobachten. Bei einer Warnung sehen Sie nur, was damit zusammenhängt, je nach Risikostufe, damit Sie verstehen, was passiert ist, und mit Respekt gegenüber allen handeln können.'),
   ('Was passiert mit den Daten meines Kindes? Werden sie verkauft oder wird eine KI damit trainiert?',
    'Wir verkaufen keine personenbezogenen Daten und nutzen die Nachrichten von Kindern nicht für Werbung. Der KI-Anbieter, der die Nachrichten analysiert, trainiert seine Modelle nicht damit. Senso wird durch Ihr Feedback zu den Warnungen besser. Und Sie können Ihr Konto und Ihre Daten jederzeit löschen.'),
  ]),
 'ar': dict(
  faq_nav='الأسئلة الشائعة', menu='القائمة',
  lead=('Senso هو الدرع الهادئ لطفلك على واتساب: يرصد',
        'Senso هو الدرع الهادئ لطفلك على واتساب، في المحادثات الخاصة وفي المجموعات: يرصد'),
  tabs=('مجموعة الصف', 'محادثة خاصة'), tabs_label='أين يحدث ذلك',
  s2=dict(lbl='ما يحدث الآن في محادثة خاصة لدانيال',
          m=['رأيتك وحدك في الاستراحة 😂', 'أنت لا تساوي شيئًا', 'كفى، اتركني وشأني', 'لو قلت لأحد ستندم', 'غدًا بعد المدرسة سأكون بانتظارك'],
          tg=['إهانة', 'تهديد', 'عنف'], det='Senso رصد تنمّرًا وتهديدًا',
          kid='مجرد تعب يا أبي', kidby='دانيال، يراسلك',
          al='تهديد في محادثة خاصة', alp='زميل في الصف يهدّد دانيال. هكذا تفتح الموضوع معه الليلة.'),
  meta=['المحادثات الخاصة والمجموعات', 'والرسائل الصوتية أيضًا', 'على مدار الساعة'],
  nodes=['كل المحادثات، الخاصة والجماعية', 'يفهم السياق، لا الكلمات المفتاحية', 'تنبيه فقط عند وجود خطر'],
  proof='حدث بالفعل',
  gap_h='ثلاثة أسئلة. بصراحة.',
  gap_q=['هل تعرف ما الذي كُتب لطفلك اليوم؟', 'لو هدّده أحد في محادثة خاصة، هل كنت ستعرف؟', 'لو أُنشئت مجموعة من دونه، هل كان سيخبرك؟'],
  gap_a='إن أجبت بـ«لست متأكدًا» ولو عن سؤال واحد، فلست وحدك.',
  gap_b='معظم الآباء والأمهات لا يعرفون. ليس لأنهم لا يهتمون، بل لأنهم لا يملكون وسيلة ليعرفوا.',
  brg_why='والآن تخيّل الأسبوع نفسه تمامًا، مرتين.',
  brg_danger='الفرق بين النهايتين ليس حظًّا. إنه تنبيه واحد، في الوقت المناسب.',
  brg_try='لقد ميّزت للتوّ بين المزاح والخطر. Senso يفعل ذلك مع كل رسالة، على مدار الساعة.',
  yes_h='لماذا سيوافق طفلك؟',
  yes_p='لأن Senso مصمَّم ليكون طفلك مرتاحًا معه أيضًا. أربعة أمور يمكنك أن تقولها له:',
  yes=[('أنت لا تقرأ رسائله', 'ترى فقط ما يخرج عن المألوف. وكل ما عداه يبقى خاصًّا.'),
       ('بعض المحادثات تبقى خارج المتابعة', 'يمكنك استثناء جهات اتصال بعينها، كصديق مقرّب أو أحد الأقارب مثلًا. المحادثة المستثناة لا تُحلَّل، ولا يصلك عنها أي تنبيه.'),
       ('يرصد المشكلات قبل أن تتفاقم', 'Senso يرصد اتجاهًا قد يتحوّل إلى إقصاء أو استدراج، وينبّهك مبكرًا.'),
       ('Senso ينبّه. وأنت تقرّر.', 'لا يقرّر عنك ولا عن طفلك. يحرص فقط على أن تعرف في الوقت المناسب.')],
  yes_end='الطفل الذي يعرف القواعد يوافق بسهولة أكبر بكثير.',
  cx=('مجموعة', 'خاص'),
  q4='أنت لا شيء. لا تكلّمني مرة أخرى', r4='تنمّر في محادثة خاصة',
  r4p='إهانة مباشرة من طفل لطفل في محادثة خاصة، بلا نبرة مزاح. حتى بلا مجموعة وبلا جمهور، يصلك تنبيه مع إرشاد للحديث معه.',
  risks=['تنمّر', 'غرباء خطرون', 'ابتزاز جنسي', 'عنف', 'ضيق نفسي'],
  rel_h='ليس في المجموعات فقط. بل بين اثنين أيضًا.',
  rel_p='Senso يحلّل كل محادثات طفلك، الخاصة والجماعية، لأن الأذى لا يقع دائمًا أمام الصف كله.',
  rel=[('طفل في مواجهة طفل', 'محادثة خاصة تتحوّل إلى شتائم أو إهانات أو تهديدات.'),
       ('عدّة أطفال ضد طفل واحد', 'عدّة أطفال يشتمون الطفل نفسه أو يتكتّلون عليه، في مجموعة أو في الخاص.'),
       ('صديق مقرّب اختفى', 'أعزّ أصدقائه لم يكتب له منذ وقت طويل. الصمت أيضًا قد يكون علامة.')],
  pr_li='علاقة مقرّبة تفتر أو تصمت',
  learn='Senso يحلّل كل محادثات طفلك، الخاصة والجماعية، ويتعرّف على محيطه مع الوقت. وهكذا تصبح التنبيهات أدقّ.',
  more='مزيد من الأرقام', less='أرقام أقل',
  faq_h='والأسئلة الصعبة.', faq_p='تلك التي تُطرح قبيل اتخاذ القرار. إجابات صريحة.',
  faq=[
   ('هل يعمل Senso في المجموعات فقط؟',
    'لا. Senso يحلّل كل محادثات طفلك على واتساب: المحادثات الخاصة بين اثنين، والمجموعات كذلك. يرصد طفلًا يؤذي طفلًا آخر في محادثة خاصة، وعدّة أطفال يتكتّلون على طفل واحد، وكذلك التغيّرات الهادئة، كصديق مقرّب توقّف عن الكتابة.'),
   ('هل يستطيع طفلي ببساطة أن يفصل Senso أو يحذف الرسائل؟',
    'يستطيع فصله، لأن الربط هو جهاز مرتبط في حساب واتساب الخاص به. لكن ليس من دون علمك: يصلك إشعار فوري ورسالة بريد إلكتروني، ويظهر الربط في التطبيق على أنه مفصول. أما الحذف، فإن Senso يفحص الرسائل فور وصولها، لذا فحذف رسالة لاحقًا لا يلغي ما تمّ فحصه، والحذف المتكرر هو بحدّ ذاته إشارة ينتبه لها Senso. ومع ذلك، لا يوجد نظام يرى كل شيء. لهذا نوصي بأن يتمّ الربط معًا وبشفافية: الطفل الذي يفهم سبب وجوده أقلّ بحثًا عن طريقة للالتفاف عليه.'),
   ('أليس هذا تجسّسًا؟ وبمَ يختلف عن تطبيقات المراقبة؟',
    'تطبيق المراقبة يعرض على الوالدين كل شيء. أما Senso فمبنيّ على العكس: أنت لا تتصفّح محادثات طفلك، ولا ترى شيئًا إلا حين يكون فيه خطر. لا يوجد وضع خفيّ. الربط يتمّ من هاتف طفلك، ومعه، بعد أن تشرح له ويوافق.'),
   ('هل يمكن أن يخطئ الذكاء الاصطناعي؟',
    'نعم، ونفضّل أن نقولها نحن. قد ينبّهك Senso إلى أمر يتبيّن أنه مزحة، وقد يفوته شيء أيضًا. لذلك يصلك كل تنبيه مع سياقه، وتحدّد أنت إن كان صحيحًا، فتُضبط التنبيهات المشابهة في تلك المحادثة. غياب التنبيه ليس وعدًا بأن كل شيء على ما يرام، كما أن Senso لا يغني عن علاقتك بطفلك.'),
   ('وماذا عن الأطفال الآخرين في المحادثة؟ هل سأرى ما يكتبونه؟',
    'فقط ما يتعلّق بخطر على طفلك. Senso لا يفتح لك المجموعة، وليس مصمَّمًا لمتابعة أطفال الآخرين. عند وجود تنبيه، ترى فقط ما يرتبط به، بحسب مستوى الخطر، لتفهم ما حدث وتتصرّف باحترام تجاه الجميع.'),
   ('ماذا يحدث لبيانات طفلي؟ هل تبيعونها أو تدرّبون عليها الذكاء الاصطناعي؟',
    'لا نبيع البيانات الشخصية، ولا نستخدم رسائل الأطفال في الإعلانات. مزوّد الذكاء الاصطناعي الذي يحلّل الرسائل لا يدرّب نماذجه عليها. Senso يتحسّن من ملاحظاتك على التنبيهات. ويمكنك حذف حسابك وبياناتك في أي وقت.'),
  ]),
})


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
LANG = 'en'
_I = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg>'
IC_YES = (_I % '<path d="M3 3l18 18"/><path d="M10.6 5.2A9.7 9.7 0 0 1 12 5c5 0 8.5 4.5 9.5 7a13 13 0 0 1-2.6 3.7"/><path d="M6.4 6.5A13 13 0 0 0 2.5 12c1 2.5 4.5 7 9.5 7a9.6 9.6 0 0 0 4.3-1"/><path d="M9.9 9.9a3 3 0 0 0 4.2 4.2"/>',
          _I % '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0"/><path d="M17 8.5l4.5 4.5M21.5 8.5L17 13"/>',
          _I % '<path d="M3 17l5.5-5.5 4 4L21 7"/><path d="M15 7h6v6"/>',
          _I % '<path d="M6 9a6 6 0 1 1 12 0c0 5 2 6.5 2 6.5H4S6 14 6 9z"/><path d="M10 19.5a2.2 2.2 0 0 0 4 0"/>')
ABBR = re.compile(r'(?:\b[A-Z]|\be\.g|\bi\.e|\bvs|\betc|\bDr|\bMr|\bMrs|\bNr|\bbzw|\bca|\busw|\bz\.\s?B|\bp\.\s?ej|\bej|\bSr|\bSra|\bMme|\bn|\bex)$')
END = r'[.!?؟]["”“»״\')]?'


def sentence_lines(inner):
    """One sentence per line: a soft break after every full stop, question mark or exclamation mark."""
    tok = re.split(r'(<[^>]+>)', inner)

    def cut(m):
        before = m.string[:m.start(1)]
        # German writes ordinals and dates as "3. Mai": a full stop after a digit is not a sentence end there
        if ABBR.search(before) or (LANG == 'de' and before[-1:].isdigit() and m.group(1).startswith('.')):
            return m.group(0)
        return m.group(1) + NL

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
    global LANG
    LANG = lang
    t = T[lang]
    s = (SRC / 'home-base' / (lang + '.html')).read_text(encoding='utf-8')

    # ---------- copy edits from the native review: text only, never markup, styles or scripts ----------
    fixes = FIXES.get(lang, [])
    if fixes:
        tok = re.split(r'(<script\b.*?</script>|<style\b.*?</style>|<[^>]+>)', s, flags=re.S)
        hits = [0] * len(fixes)
        for k, piece in enumerate(tok):
            text = k % 2 == 0
            ld = piece.startswith('<script type="application/ld+json">')
            meta = re.match(r'<meta (?:name|property)="(?:description|og:[a-z:]+|twitter:[a-z:]+)"', piece)
            if not (text or ld or meta):
                continue
            for n, fx in enumerate(fixes):
                old, new = fx[0], fx[1]
                if len(fx) > 2:  # 'whole': only a text node that is exactly this word (a chip, a figure)
                    if text and piece.strip() == old:
                        piece = piece.replace(old, new)
                        hits[n] += 1
                    continue
                if ld or meta:  # same wording inside quoted values: keep them valid
                    old, new = old.replace('"', '\\"' if ld else '&quot;'), new.replace('"', '\\"' if ld else '&quot;')
                if old in piece:
                    piece = piece.replace(old, new)
                    hits[n] += 1
            tok[k] = piece
        missing = [fixes[n][0] for n, h in enumerate(hits) if not h]
        if missing:
            raise SystemExit('%s: copy edits that match nothing: %r' % (lang, missing))
        s = ''.join(tok)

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
    tr = TRIAL[lang]
    h = sub1(h, '<h1 id="sn-h1"', '<div class="sn-trial sn-in d2">%s<span>%s</span></div>\n<h1 id="sn-h1"' % (IC_GIFT, tr['line']), 'hero trial line')
    h = rx1(h, r'(<div class="sn-ctas sn-in d4"><a class="sn-btn pri" [^>]*>)[^<]*(</a>)', lambda m: m.group(1) + tr['cta'] + m.group(2), 'hero trial cta')
    h = rx1(h, r'<div class="sn-note sn-in d4">[^<]*</div>', '<div class="sn-note sn-tnote sn-in d4">%s</div>' % tr['note'], 'hero trial note')
    sec['top'] = h

    # ---------- strip ----------
    sec['sn-strip'] = rx1(sec['sn-strip'], r'<div class="meta">.*?</div>',
                          '<div class="meta">%s</div>' % ''.join('<span>%s%s</span>' % (CHECK, x) for x in t['meta']), 'strip meta')

    # ---------- lead the reader: what you already agree with -> what you can't know -> what that costs ----------
    gap = ('<div class="sn-w"><div class="sn-gapq sn-g rv"><h3 class="sn-h">%s</h3><ul>%s</ul><p class="a">%s</p><p class="b">%s</p></div></div>\n</section>'
           % (t['gap_h'], ''.join('<li><i>%s</i><span>%s</span></li>' % ('؟' if lang == 'ar' else '?', x) for x in t['gap_q']), t['gap_a'], t['gap_b']))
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
    sec['pricing'], n = re.subn(r'(<p class="for">(?:(?!</p>).)*</p>\n?)(<div class="(?:prp|pp)")', lambda m: m.group(1) + '<span class="prtrial">%s</span>\n' % TRIAL[lang]['tag'] + m.group(2), sec['pricing'], flags=re.S)
    if n not in (3, 6):  # 3 per-child cards, plus 3 family cards since pricing v2
        raise SystemExit('expected 3 or 6 plan cards for the trial tag, found %d' % n)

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

    # ---------- French typography: a non-breaking space before ? ! : ; and inside guillemets ----------
    if lang == 'fr':
        tok = re.split(r'(<script\b.*?</script>|<style\b.*?</style>|<[^>]+>)', s, flags=re.S)
        for k in range(0, len(tok), 2):
            tok[k] = re.sub(r' ([?!:;»])', '\u00a0\\1', tok[k]).replace('« ', '«\u00a0')
        s = ''.join(tok)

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
    s = perf.optimize(s, lang)  # delivery only: fonts, analytics loading, logo, heading order
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(s, encoding='utf-8')
    print('%s -> %s (%d bytes)' % (lang, out.relative_to(ROOT), len(s.encode('utf-8'))))


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'preview'
    if mode not in ('preview', 'live'):
        raise SystemExit(__doc__)
    for lang in (sys.argv[2:] or list(T)):
        build(lang, mode)
