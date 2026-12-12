/* Web sign-up CTAs (homepage and inner pages).
   1. Campaign parameters from the landing URL (utm_*, click ids, ref) are kept for the tab session and added to
      every link into the web app (/signup, /login), so sign-ups keep their attribution in the app's GA4 / GTM.
   2. Clicks on [data-cta] links push a cta_click event to the dataLayer (for GTM).
   3. Mobile sticky bar (#stickyCta): shown once the hero buttons are scrolled past, or after 400px on pages without them.
   4. Sign-in popup over the page for every "Create account" / "Log in" link (see below). */
(function () {
  var KEY = 'senso.site.attr', P = /^(utm_[a-z_]+|gclid|gbraid|wbraid|fbclid|ttclid|msclkid|li_fat_id|ref)$/;
  var attr = {}, fresh = {}, has = false;
  try { attr = JSON.parse(sessionStorage.getItem(KEY) || '{}') || {}; } catch (e) { attr = {}; }
  try { new URLSearchParams(location.search).forEach(function (v, k) { if (P.test(k) && v) { fresh[k] = v; has = true; } }); } catch (e) {}
  if (has) { attr = fresh; try { sessionStorage.setItem(KEY, JSON.stringify(attr)); } catch (e) {} }

  function tag(a) {
    try {
      var u = new URL(a.href);
      for (var k in attr) if (!u.searchParams.has(k)) u.searchParams.set(k, attr[k]);
      a.href = u.toString();
    } catch (e) {}
  }
  function tagAll() { document.querySelectorAll('a[href^="https://app.sensoai.io/signup"],a[href^="https://app.sensoai.io/login"]').forEach(tag); }

  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[data-cta]');
    if (!a) return;
    var dl = window.dataLayer = window.dataLayer || [];
    dl.push({ event: 'cta_click', cta_id: a.getAttribute('data-cta'), cta_url: a.href, page_language: document.documentElement.lang });
  });

  function bar() {
    var b = document.getElementById('stickyCta');
    if (!b) return;
    function set(on) {
      if (b.classList.contains('show') === on) return;
      b.classList.toggle('show', on);
      b.setAttribute('aria-hidden', on ? 'false' : 'true');
      b.querySelectorAll('a').forEach(function (x) { if (on) x.removeAttribute('tabindex'); else x.setAttribute('tabindex', '-1'); });
    }
    var hero = document.querySelector('.hero-ctas');
    if (hero && 'IntersectionObserver' in window) {
      new IntersectionObserver(function (es) { es.forEach(function (en) { set(!en.isIntersecting && en.boundingClientRect.top < 0); }); }).observe(hero);
    } else {
      var f = function () { set(window.scrollY > 400); };
      addEventListener('scroll', f, { passive: true }); f();
    }
  }

  /* 4. Sign-in popup. "Create account" and "Log in" open a small window over the page instead of leaving it. Its three
        buttons are ordinary links into the web app, where the sign-in itself still happens (?start= says which one was
        chosen, so the app starts it at once). Ctrl/Cmd-click and middle-click keep opening the app in a new tab. */
  var POP = {
    en: ['Open your account in 30 seconds', 'No password and no forms. Pick one way in and go straight to choosing a plan.', 'Welcome back', 'Sign in the same way you signed up.', 'Continue with Google', 'Continue with Apple', 'Continue with e-mail', 'or', 'Account', 'Plan', 'Details', 'Connect', 'Close', 'We e-mail you a 6-digit code. No password to remember.', 'Sign-up steps', 'No password and no forms. Enter your e-mail, get a code, and go straight to choosing a plan.'],
    he: ['פותחים חשבון ב-30 שניות', 'בלי סיסמה ובלי טפסים. בוחרים דרך אחת, וממשיכים ישר לבחירת התוכנית.', 'טוב שחזרתם', 'נכנסים באותה דרך שבה נרשמתם.', 'המשך עם Google', 'המשך עם Apple', 'המשך עם מייל', 'או', 'חשבון', 'תוכנית', 'פרטים', 'חיבור', 'סגירה', 'נשלח אליכם קוד בן 6 ספרות. בלי סיסמה לזכור.', 'שלבי ההרשמה', 'בלי סיסמה ובלי טפסים. כותבים מייל, מקבלים קוד, וממשיכים ישר לבחירת התוכנית.'],
    es: ['Abra su cuenta en 30 segundos', 'Sin contraseña ni formularios. Elija una forma de entrar y pase directamente a elegir el plan.', 'Qué bueno verle de nuevo', 'Entre de la misma forma en que se registró.', 'Continuar con Google', 'Continuar con Apple', 'Continuar con correo', 'o', 'Cuenta', 'Plan', 'Datos', 'Conexión', 'Cerrar', 'Le enviamos un código de 6 dígitos. Sin contraseña que recordar.', 'Pasos del registro', 'Sin contraseña ni formularios. Escriba su correo, reciba un código y pase directamente a elegir el plan.'],
    fr: ['Ouvrez votre compte en 30 secondes', 'Sans mot de passe ni formulaire. Choisissez une façon d’entrer et passez directement au choix du forfait.', 'Bon retour', 'Connectez-vous de la même façon qu’à l’inscription.', 'Continuer avec Google', 'Continuer avec Apple', 'Continuer avec l’e-mail', 'ou', 'Compte', 'Forfait', 'Détails', 'Connexion', 'Fermer', 'Nous vous envoyons un code à 6 chiffres. Aucun mot de passe à retenir.', 'Étapes de l’inscription', 'Sans mot de passe ni formulaire. Saisissez votre e-mail, recevez un code et passez directement au choix du forfait.'],
    de: ['Konto in 30 Sekunden eröffnen', 'Ohne Passwort und ohne Formulare. Wählen Sie einen Weg und gehen Sie direkt zur Tarifauswahl.', 'Schön, dass Sie wieder da sind', 'Melden Sie sich so an, wie Sie sich registriert haben.', 'Weiter mit Google', 'Weiter mit Apple', 'Weiter mit E-Mail', 'oder', 'Konto', 'Tarif', 'Angaben', 'Verbinden', 'Schließen', 'Wir senden Ihnen einen 6-stelligen Code. Kein Passwort nötig.', 'Schritte der Registrierung', 'Ohne Passwort und ohne Formulare. E-Mail eingeben, Code erhalten und direkt zur Tarifauswahl.'],
    ar: ['افتح حسابك في 30 ثانية', 'بلا كلمة مرور وبلا نماذج. اختر طريقة واحدة وانتقل مباشرة إلى اختيار الباقة.', 'أهلًا بعودتك', 'سجّل الدخول بالطريقة نفسها التي سجّلت بها.', 'المتابعة مع Google', 'المتابعة مع Apple', 'المتابعة بالبريد الإلكتروني', 'أو', 'الحساب', 'الباقة', 'البيانات', 'الربط', 'إغلاق', 'نرسل إليك رمزًا من 6 أرقام. لا كلمة مرور لتتذكرها.', 'خطوات التسجيل', 'بلا كلمة مرور وبلا نماذج. اكتب بريدك الإلكتروني، استلم رمزًا، وانتقل مباشرة إلى اختيار الباقة.']
  };
  var G_SVG = '<svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><path fill="#4285F4" d="M22.5 12.3c0-.8-.1-1.5-.2-2.3H12v4.3h5.9a5 5 0 0 1-2.2 3.3v2.7h3.6c2.1-1.9 3.2-4.8 3.2-8z"/><path fill="#34A853" d="M12 23c3 0 5.5-1 7.3-2.7l-3.6-2.7c-1 .7-2.2 1.1-3.7 1.1-2.9 0-5.3-1.9-6.2-4.5H2.1v2.8A11 11 0 0 0 12 23z"/><path fill="#FBBC05" d="M5.8 14.2a6.6 6.6 0 0 1 0-4.3V7.1H2.1a11 11 0 0 0 0 9.9z"/><path fill="#EA4335" d="M12 5.4c1.6 0 3.1.6 4.2 1.7l3.2-3.2A11 11 0 0 0 2.1 7.1l3.7 2.8C6.7 7.3 9.1 5.4 12 5.4z"/></svg>';
  var A_SVG = '<svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true" fill="#fff"><path d="M16.4 12.6c0-2.6 2.1-3.8 2.2-3.9a4.8 4.8 0 0 0-3.8-2c-1.6-.2-3.1.9-3.9.9-.8 0-2-.9-3.4-.9a5 5 0 0 0-4.2 2.6c-1.8 3.1-.5 7.7 1.3 10.2.9 1.2 1.9 2.6 3.2 2.5 1.3 0 1.8-.8 3.3-.8 1.6 0 2 .8 3.4.8 1.4 0 2.3-1.3 3.1-2.5 1-1.4 1.4-2.8 1.4-2.9 0 0-2.6-1-2.6-4zM13.9 5c.7-.8 1.2-2 1-3.2-1 .1-2.3.7-3 1.5-.7.7-1.3 1.9-1.1 3.1 1.2.1 2.4-.6 3.1-1.4z"/></svg>';
  var M_SVG = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="3"/><path d="M4 7l8 6 8-6"/></svg>';
  var pop = null, popBack = null;

  function closePop() {
    if (!pop) return;
    pop.remove(); pop = null;
    document.documentElement.style.overflow = '';
    removeEventListener('keydown', popKey, true);
    if (popBack && popBack.focus) popBack.focus();
  }
  function popKey(e) {
    if (e.key === 'Escape') { closePop(); return; }
    if (e.key !== 'Tab' || !pop) return;
    var f = pop.querySelectorAll('a[href],button'), first = f[0], last = f[f.length - 1];
    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
  }
  function openPop(a) {
    var lang = document.documentElement.lang, t = POP[lang] || POP.en, rtl = lang === 'he' || lang === 'ar';
    var u = new URL(a.href), signup = /^\/signup/.test(u.pathname), cta = a.getAttribute('data-cta') || '';
    // Inside the Facebook / Instagram / WhatsApp in-app browser Google refuses to sign anyone in (403 disallowed_useragent), so
    // Google is not offered there and the e-mail code comes first.
    var noGoogle = /\bFBAN\/|\bFBAV\/|FB_IAB|FB4A|FBIOS|\bInstagram\b|\bWA4A\/|\bWAiOS\//i.test(navigator.userAgent);
    function link(how) { var v = new URL(u.toString()); v.searchParams.set('start', how); return v.toString().replace(/"/g, '%22'); }
    var font = getComputedStyle(document.body).fontFamily;
    var steps = '';
    if (signup) {
      for (var i = 0; i < 4; i++) steps += '<li style="flex:1;display:flex;flex-direction:column;gap:6px;margin:0;padding:0"><span style="height:4px;border-radius:9px;background:' + (i ? '#E6E1F7' : '#6D3FD9') + '"></span><span style="font-size:12px;font-weight:' + (i ? 600 : 800) + ';color:' + (i ? '#6B6589' : '#3B2AA8') + '">' + t[8 + i] + '</span></li>';
      steps = '<ol aria-label="' + t[14] + '" style="display:flex;gap:6px;list-style:none;margin:0;padding:0">' + steps + '</ol>';
    }
    var btn = 'display:flex;align-items:center;justify-content:center;gap:10px;border-radius:999px;text-decoration:none;box-sizing:border-box;width:100%;';
    popBack = a;
    pop = document.createElement('div');
    pop.setAttribute('data-noi18n', '');
    pop.dir = rtl ? 'rtl' : 'ltr';
    pop.style.cssText = 'position:fixed;inset:0;z-index:1000;display:flex;align-items:center;justify-content:center;background:rgba(24,16,64,.55);-webkit-backdrop-filter:blur(3px);backdrop-filter:blur(3px);font-family:' + font;
    pop.innerHTML = '<style>.sn-pop{width:min(460px,100vw - 32px);border-radius:28px;padding:22px 26px 24px}.sn-pop a:focus-visible,.sn-pop button:focus-visible{outline:3px solid #B9A6F5;outline-offset:2px}@media (max-width:640px){.sn-pop-w{align-items:flex-end!important}.sn-pop{width:100%;border-radius:28px 28px 0 0;padding:18px 20px calc(22px + env(safe-area-inset-bottom))}}@media (prefers-reduced-motion:no-preference){.sn-pop{animation:snPop .22s ease-out}}@keyframes snPop{from{opacity:0;transform:translateY(18px)}}</style>' +
      '<div class="sn-pop" role="dialog" aria-modal="true" aria-labelledby="snPopT" style="box-sizing:border-box;background:#fff;color:#1E1840;box-shadow:0 40px 90px -20px rgba(20,12,60,.55);display:flex;flex-direction:column;gap:14px;max-height:100dvh;overflow:auto">' +
      '<div style="display:flex;justify-content:space-between;align-items:center"><img src="/assets/senso-mark.png" alt="Senso" height="30" style="height:30px;width:auto"><button type="button" data-x aria-label="' + t[12] + '" style="width:40px;height:40px;border-radius:50%;border:0;background:#F3F0FC;cursor:pointer;display:flex;align-items:center;justify-content:center"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#5B5478" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button></div>' +
      steps +
      '<div><h2 id="snPopT" style="margin:0 0 6px;font-size:26px;line-height:1.15;font-weight:800;letter-spacing:-.02em;color:#1E1840">' + t[signup ? 0 : 2] + '</h2><p style="margin:0;font-size:15.5px;line-height:1.5;color:#5B5478">' + (signup && noGoogle ? t[15] : t[signup ? 1 : 3]) + '</p></div>' +
      (noGoogle
        ? '<a data-how="email" href="' + link('email') + '" style="' + btn + 'height:56px;background:linear-gradient(95deg,#3B2AA8,#6D3FD9 60%,#B13BC9);color:#fff;font-weight:800;font-size:17px;box-shadow:0 12px 24px -12px rgba(59,42,168,.7)">' + M_SVG + t[6] + '</a>' +
          '<div style="display:flex;align-items:center;gap:10px;color:#6B6589;font-size:13px"><span style="flex:1;height:1px;background:#E6E1F7"></span>' + t[7] + '<span style="flex:1;height:1px;background:#E6E1F7"></span></div>' +
          '<a data-how="apple" href="' + link('apple') + '" style="' + btn + 'height:52px;background:#111;color:#fff;font-weight:700;font-size:16px">' + A_SVG + t[5] + '</a>'
        : '<a data-how="google" href="' + link('google') + '" style="' + btn + 'height:56px;background:linear-gradient(95deg,#3B2AA8,#6D3FD9 60%,#B13BC9);color:#fff;font-weight:800;font-size:17px;box-shadow:0 12px 24px -12px rgba(59,42,168,.7)"><span style="width:30px;height:30px;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center">' + G_SVG + '</span>' + t[4] + '</a>' +
          '<a data-how="apple" href="' + link('apple') + '" style="' + btn + 'height:52px;background:#111;color:#fff;font-weight:700;font-size:16px">' + A_SVG + t[5] + '</a>' +
          '<div style="display:flex;align-items:center;gap:10px;color:#6B6589;font-size:13px"><span style="flex:1;height:1px;background:#E6E1F7"></span>' + t[7] + '<span style="flex:1;height:1px;background:#E6E1F7"></span></div>' +
          '<a data-how="email" href="' + link('email') + '" style="' + btn + 'height:52px;border:1.5px solid #D6CFF2;background:#F3F0FC;color:#3B2AA8;font-weight:800;font-size:16px">' + M_SVG + t[6] + '</a>') +
      '<p style="margin:0;text-align:center;font-size:13px;line-height:1.5;color:#6B6589">' + t[13] + '</p></div>';
    pop.className = 'sn-pop-w';
    pop.addEventListener('click', function (e) {
      if (e.target === pop || (e.target.closest && e.target.closest('[data-x]'))) { closePop(); return; }
      var h = e.target.closest && e.target.closest('a[data-how]');
      if (h) (window.dataLayer = window.dataLayer || []).push({ event: 'signin_popup_choice', method: h.getAttribute('data-how'), intent: signup ? 'signup' : 'login', cta_id: cta, page_language: lang });
    });
    document.body.appendChild(pop);
    document.documentElement.style.overflow = 'hidden';
    addEventListener('keydown', popKey, true);
    pop.querySelector('a[data-how]').focus();
    (window.dataLayer = window.dataLayer || []).push({ event: 'signin_popup_open', intent: signup ? 'signup' : 'login', cta_id: cta, page_language: lang });
  }
  document.addEventListener('click', function (e) {
    if (e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    var a = e.target.closest && e.target.closest('a[href^="https://app.sensoai.io/signup"],a[href^="https://app.sensoai.io/login"]');
    if (!a || (pop && pop.contains(a)) || a.target === '_blank') return;
    e.preventDefault();
    tag(a);
    openPop(a);
  });

  function init() { tagAll(); bar(); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
