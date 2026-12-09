/* Marketing consent + Google Tag Manager (Meta Pixel). Nothing from Google or Meta tags loads before "Accept". */
(function () {
  var GTM_ID = 'GTM-KC76MSHM', COOKIE = 'senso_mkt_consent', loaded = false, box = null;
  var T = {
    en: ['With your permission, we use the Meta Pixel, loaded through Google Tag Manager, to measure our ads: visits and button clicks here, and sign-ups and purchases in the Senso web app. You can decline and the site works the same.', 'Accept', 'Decline', 'Cookie Policy', 'Cookie settings'],
    he: ['בהסכמתכם נשתמש בפיקסל של Meta, שנטען דרך Google Tag Manager, כדי למדוד את הפרסום שלנו: ביקורים ולחיצות כאן, והרשמות ורכישות באפליקציית הווב של Senso. אפשר לסרב והאתר ימשיך לפעול כרגיל.', 'אישור', 'סירוב', 'מדיניות העוגיות', 'הגדרות עוגיות'],
    es: ['Con su permiso, usamos el píxel de Meta, cargado con Google Tag Manager, para medir nuestros anuncios: visitas y clics aquí, y registros y compras en la aplicación web de Senso. Puede rechazarlo y el sitio funcionará igual.', 'Aceptar', 'Rechazar', 'Política de cookies', 'Configurar cookies'],
    fr: ['Avec votre accord, nous utilisons le pixel Meta, chargé via Google Tag Manager, pour mesurer nos publicités : visites et clics ici, inscriptions et achats dans l’application web Senso. Vous pouvez refuser, le site fonctionnera de la même façon.', 'Accepter', 'Refuser', 'Politique de cookies', 'Gérer les cookies'],
    de: ['Mit Ihrer Einwilligung nutzen wir das Meta-Pixel, geladen über den Google Tag Manager, um unsere Werbung zu messen: Besuche und Klicks hier sowie Registrierungen und Käufe in der Senso-Web-App. Sie können ablehnen, die Website funktioniert genauso.', 'Akzeptieren', 'Ablehnen', 'Cookie-Richtlinie', 'Cookie-Einstellungen'],
    ar: ['بموافقتك نستخدم بكسل Meta، الذي يُحمَّل عبر Google Tag Manager، لقياس إعلاناتنا: الزيارات والنقرات هنا، والتسجيلات والمشتريات في تطبيق Senso على الويب. يمكنك الرفض وسيعمل الموقع كالمعتاد.', 'موافقة', 'رفض', 'سياسة ملفات تعريف الارتباط', 'إعدادات ملفات تعريف الارتباط']
  };
  var lang = document.documentElement.lang, t = T[lang] || T.en;
  var onSenso = /(^|\.)sensoai\.io$/.test(location.hostname);
  // Shared with app.sensoai.io, so a choice made here is respected there.
  var scope = '; path=/; SameSite=Lax' + (onSenso ? '; domain=.sensoai.io; Secure' : '');

  function read() { var m = document.cookie.match(/(?:^|; )senso_mkt_consent=(granted|denied)/); return m ? m[1] : null; }
  function save(v) { document.cookie = COOKIE + '=' + v + '; max-age=15552000' + scope; }

  function load() {
    if (loaded) return;
    loaded = true;
    var dl = window.dataLayer = window.dataLayer || [];
    dl.push({ 'gtm.start': Date.now(), event: 'gtm.js' });
    dl.push({ event: 'senso_marketing_consent' });
    var s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtm.js?id=' + GTM_ID;
    document.head.appendChild(s);
  }

  function choose(v) {
    save(v);
    if (box) { box.remove(); box = null; }
    if (v === 'granted') { load(); return; }
    ['_fbp', '_fbc'].forEach(function (n) { document.cookie = n + '=; max-age=0' + scope; });
    if (loaded) location.reload(); // a running pixel stops only with the page
  }

  function button(text, v, primary) {
    var b = document.createElement('button');
    b.type = 'button';
    b.textContent = text;
    b.style.cssText = 'font:700 15px var(--font-sans);min-height:44px;padding:0 20px;border-radius:999px;cursor:pointer;border:1.5px solid var(--primary);' +
      (primary ? 'background:var(--primary);color:#fff' : 'background:#fff;color:var(--primary)');
    b.onclick = function () { choose(v); };
    return b;
  }

  function ask() {
    if (box) return;
    box = document.createElement('div');
    box.setAttribute('role', 'region');
    box.setAttribute('aria-label', t[4]);
    box.setAttribute('data-noi18n', '');
    box.style.cssText = 'position:fixed;inset-inline:0;bottom:0;z-index:60;background:var(--card);border-top:1px solid var(--border);box-shadow:var(--shadow-xl);padding:14px 20px calc(14px + env(safe-area-inset-bottom));display:flex;flex-wrap:wrap;gap:12px 20px;align-items:center;justify-content:center';
    var p = document.createElement('p'), a = document.createElement('a'), d = document.createElement('div');
    p.style.cssText = 'margin:0;flex:1 1 320px;max-width:760px;font-size:15px;line-height:1.5';
    p.textContent = t[0] + ' ';
    a.href = 'https://app.sensoai.io/cookies';
    a.textContent = t[3];
    a.style.cssText = 'color:var(--primary);text-decoration:underline';
    p.appendChild(a);
    d.style.cssText = 'display:flex;gap:10px';
    d.appendChild(button(t[2], 'denied', false));
    d.appendChild(button(t[1], 'granted', true));
    box.appendChild(p);
    box.appendChild(d);
    document.body.appendChild(box);
  }

  // "Cookie settings" in the footer, to change the choice later.
  var foot = document.querySelector('.f-bottom');
  if (foot) {
    var f = document.createElement('button');
    f.type = 'button';
    f.textContent = t[4];
    f.style.cssText = 'background:none;border:0;padding:0;font:inherit;color:inherit;text-decoration:underline;cursor:pointer';
    f.onclick = ask;
    foot.appendChild(f);
  }
  // The banner opens with the visitor's first action on the page (scroll, tap, key press, pointer move), not while the
  // page is still loading: shown earlier, it was the largest thing painted late and counted as a slow page (LCP).
  // Nothing from Google or Meta loads before a choice either way.
  function askOnFirstAction() {
    var ev = ['scroll', 'pointerdown', 'pointermove', 'touchstart', 'keydown', 'wheel'], done = false;
    function go() {
      if (done) return;
      done = true;
      ev.forEach(function (e) { removeEventListener(e, go, true); });
      ask();
    }
    ev.forEach(function (e) { addEventListener(e, go, { capture: true, passive: true }); });
  }

  var choice = read();
  if (choice === 'granted') load();
  else if (choice === null) askOnFirstAction();
})();
