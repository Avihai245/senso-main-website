/* Google Tag Manager (Meta Pixel) + Microsoft Clarity + cookie notice.
   The tags load for every visitor, whatever they chose in the earlier Accept / Decline banner (owner's decision,
   Dec 2026). Because there is no longer a choice, the banner is a notice: it says what is used, links to the Cookie
   Policy and has one button that closes it. It never asks for a permission that is not being honoured. */
(function () {
  var CLARITY_ID = 'z5jj04w420'; // Clarity project "Senso App", the same one app.sensoai.io reports to
  var GTM_ID = 'GTM-KC76MSHM', SEEN = 'senso_mkt_notice', loaded = false, box = null;
  // [notice text, close button, Cookie Policy link, label of the notice]
  var T = {
    en: ['We use the Meta Pixel, loaded through Google Tag Manager, to measure our ads: visits and button clicks here, and sign-ups and purchases in the Senso web app. We also use Microsoft Clarity to see how the site is used.', 'Got it', 'Cookie Policy', 'Cookie notice'],
    he: ['אנחנו משתמשים בפיקסל של Meta, שנטען דרך Google Tag Manager, כדי למדוד את הפרסום שלנו: ביקורים ולחיצות כאן, והרשמות ורכישות באפליקציית הווב של Senso. אנחנו משתמשים גם ב-Microsoft Clarity כדי להבין איך משתמשים באתר.', 'הבנתי', 'מדיניות העוגיות', 'הודעה על עוגיות'],
    es: ['Usamos el píxel de Meta, cargado con Google Tag Manager, para medir nuestros anuncios: visitas y clics aquí, y registros y compras en la aplicación web de Senso. También usamos Microsoft Clarity para ver cómo se usa el sitio.', 'Entendido', 'Política de cookies', 'Aviso de cookies'],
    fr: ['Nous utilisons le pixel Meta, chargé via Google Tag Manager, pour mesurer nos publicités : visites et clics ici, inscriptions et achats dans l’application web Senso. Nous utilisons aussi Microsoft Clarity pour voir comment le site est utilisé.', 'Compris', 'Politique de cookies', 'Information sur les cookies'],
    de: ['Wir nutzen das Meta-Pixel, geladen über den Google Tag Manager, um unsere Werbung zu messen: Besuche und Klicks hier sowie Registrierungen und Käufe in der Senso-Web-App. Außerdem nutzen wir Microsoft Clarity, um zu sehen, wie die Website genutzt wird.', 'Verstanden', 'Cookie-Richtlinie', 'Cookie-Hinweis'],
    ar: ['نستخدم بكسل Meta، الذي يُحمَّل عبر Google Tag Manager، لقياس إعلاناتنا: الزيارات والنقرات هنا، والتسجيلات والمشتريات في تطبيق Senso على الويب. نستخدم أيضًا Microsoft Clarity لنعرف كيف يُستخدم الموقع.', 'فهمت', 'سياسة ملفات تعريف الارتباط', 'إشعار ملفات تعريف الارتباط']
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
    box.style.cssText = 'position:fixed;inset-inline:0;bottom:0;z-index:60;background:var(--card);border-top:1px solid var(--border);box-shadow:var(--shadow-xl);padding:14px 20px calc(14px + env(safe-area-inset-bottom));display:flex;flex-wrap:wrap;gap:12px 20px;align-items:center;justify-content:center';
    var p = document.createElement('p'), a = document.createElement('a'), b = document.createElement('button');
    p.style.cssText = 'margin:0;flex:1 1 320px;max-width:760px;font-size:15px;line-height:1.5';
    p.textContent = t[0] + ' ';
    a.href = 'https://app.sensoai.io/cookies';
    a.textContent = t[2];
    a.style.cssText = 'color:var(--primary);text-decoration:underline';
    p.appendChild(a);
    b.type = 'button';
    b.textContent = t[1];
    b.style.cssText = 'font:700 15px var(--font-sans);min-height:44px;padding:0 20px;border-radius:999px;cursor:pointer;border:1.5px solid var(--primary);background:var(--primary);color:#fff';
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
