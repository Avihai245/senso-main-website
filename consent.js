/* Google Tag Manager (Meta Pixel) + Microsoft Clarity + cookie notice.
   The tags load for every visitor, whatever they chose in the earlier Accept / Decline banner (owner's decision,
   Dec 2026). Because there is no longer a choice, the banner is a notice: it says what is used, links to the Cookie
   Policy and has one button that closes it. It never asks for a permission that is not being honoured. */
(function () {
  var CLARITY_ID = 'z5jj04w420'; // Clarity project "Senso App", the same one app.sensoai.io reports to
  var GTM_ID = 'GTM-KC76MSHM', SEEN = 'senso_mkt_notice', loaded = false, box = null;
  // [notice text, close button, Cookie Policy link, label of the notice]
  var T = {
    en: ['We use cookies to improve your experience.', 'OK', 'Learn more', 'Cookie notice'],
    he: ['אנחנו משתמשים בעוגיות כדי לשפר את החוויה שלך.', 'אישור', 'מידע נוסף', 'הודעת עוגיות'],
    es: ['Usamos cookies para mejorar tu experiencia.', 'OK', 'Más información', 'Aviso de cookies'],
    fr: ['Nous utilisons des cookies pour améliorer votre expérience.', 'OK', 'En savoir plus', 'Information sur les cookies'],
    de: ['Wir verwenden Cookies, um Ihr Erlebnis zu verbessern.', 'OK', 'Mehr erfahren', 'Cookie-Hinweis'],
    ar: ['نستخدم ملفات تعريف الارتباط لتحسين تجربتك.', 'موافق', 'اعرف المزيد', 'إشعار ملفات تعريف الارتباط']
  };
  var lang = document.documentElement.lang, t = T[lang] || T.en;
  var onSenso = /(^|\.)sensoai\.io$/.test(location.hostname);
  var scope = '; path=/; SameSite=Lax' + (onSenso ? '; domain=.sensoai.io; Secure' : '');

  function has(re) { return re.test(document.cookie); }

  function load() {
    if (loaded) return;
    loaded = true;
    var dl = window.dataLayer = window.dataLayer || [];
    dl.push({ 'gtm.start': Date.now(), event: 'gtm.js' });
    dl.push({ event: 'senso_marketing_consent' }); // the event the tags in GTM fire on
    var s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtm.js?id=' + GTM_ID;
    document.head.appendChild(s);
    // Microsoft Clarity (heatmaps and recordings of the marketing site). Analytics only: its advertising storage stays off.
    // The project masks all text (right for the app, which shows children's conversations). This site is public marketing
    // copy, so its text is readable in recordings; what a visitor types into a form field is always masked by Clarity.
    document.documentElement.setAttribute('data-clarity-unmask', 'true');
    var c = window.clarity = window.clarity || function () { (c.q = c.q || []).push(arguments); };
    c('consentv2', { ad_Storage: 'denied', analytics_Storage: 'granted' });
    var k = document.createElement('script');
    k.async = true;
    k.src = 'https://www.clarity.ms/tag/' + CLARITY_ID;
    document.head.appendChild(k);
  }

  function notice() {
    if (box) return;
    box = document.createElement('div');
    box.setAttribute('role', 'region');
    box.setAttribute('aria-label', t[3]);
    box.setAttribute('data-noi18n', '');
    // small card in the bottom corner; on phones it sits above the sticky sign-up bar
    var phone = window.matchMedia && matchMedia('(max-width: 860px)').matches;
    box.style.cssText = 'position:fixed;z-index:60;' + (phone ? 'left:12px;right:12px;bottom:calc(80px + env(safe-area-inset-bottom))' : 'inset-inline-end:16px;bottom:16px;max-width:380px') + ';background:var(--card);border:1px solid var(--border);border-radius:12px;box-shadow:0 6px 20px -8px rgba(40,20,100,.25);padding:8px;padding-inline-start:14px;display:flex;gap:10px;align-items:center';
    var p = document.createElement('p'), a = document.createElement('a'), b = document.createElement('button');
    p.style.cssText = 'margin:0;flex:1 1 auto;font-size:13px;line-height:1.4';
    p.textContent = t[0] + ' ';
    a.href = 'https://app.sensoai.io/cookies';
    a.textContent = t[2];
    a.style.cssText = 'color:var(--primary);text-decoration:underline;white-space:nowrap';
    p.appendChild(a);
    b.type = 'button';
    b.textContent = t[1];
    b.style.cssText = 'flex:none;font:700 13px var(--font-sans);min-height:34px;padding:0 16px;border-radius:999px;cursor:pointer;border:0;background:var(--primary);color:#fff';
    b.onclick = function () {
      document.cookie = SEEN + '=1; max-age=15552000' + scope;
      box.remove();
      box = null;
    };
    box.appendChild(p);
    box.appendChild(b);
    document.body.appendChild(box);
  }

  // Both wait for the page itself first, so neither slows the first screen (PageSpeed: LCP, blocking time):
  // the tags start with the visitor's first action on the page, or 3 seconds after it has loaded, whichever is first.
  // The notice opens with the first action.
  var ev = ['scroll', 'pointerdown', 'pointermove', 'touchstart', 'keydown', 'wheel'], acted = false;
  var show = !has(/(?:^|; )senso_mkt_notice=1/) && !has(/(?:^|; )senso_mkt_consent=granted/);
  function act() {
    if (acted) return;
    acted = true;
    ev.forEach(function (e) { removeEventListener(e, act, true); });
    load();
    if (show) notice();
  }
  ev.forEach(function (e) { addEventListener(e, act, { capture: true, passive: true }); });
  function later() { setTimeout(load, 3000); }
  if (document.readyState === 'complete') later(); else addEventListener('load', later);
})();
