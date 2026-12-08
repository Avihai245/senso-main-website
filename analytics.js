/* Google Analytics 4 for sensoai.io. Same property and settings as app.sensoai.io (G-7BECKVTMK3),
   so the site and the app report together; filter by hostname to tell them apart.
   Analytics only: ads storage, ad personalization and Google signals stay off. */
window.dataLayer = window.dataLayer || [];
function gtag(){dataLayer.push(arguments);}
gtag('consent', 'default', {ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied', analytics_storage: 'granted'});
gtag('js', new Date());
gtag('config', 'G-7BECKVTMK3', {allow_google_signals: false, allow_ad_personalization_signals: false});
document.addEventListener('click', function (e) {
  var a = e.target.closest && e.target.closest('a[href]');
  if (!a) return;
  var h = a.href;
  if (/apps\.apple\.com/.test(h)) gtag('event', 'store_click', {store: 'app_store', link_url: h});
  else if (/play\.google\.com/.test(h)) gtag('event', 'store_click', {store: 'google_play', link_url: h});
  else if (/^https:\/\/app\.sensoai\.io\/signup(?:[?#]|$)/.test(h)) gtag('event', 'sign_up_click', {link_url: h, cta_id: a.getAttribute('data-cta') || ''});
  else if (/^https:\/\/app\.sensoai\.io\/(?:login)?(?:[?#]|$)/.test(h)) gtag('event', 'login_click', {link_url: h, cta_id: a.getAttribute('data-cta') || ''});
}, true);
