/* Web sign-up CTAs (homepage and inner pages).
   1. Campaign parameters from the landing URL (utm_*, click ids, ref) are kept for the tab session and added to
      every link into the web app (/signup, /login), so sign-ups keep their attribution in the app's GA4 / GTM.
   2. Clicks on [data-cta] links push a cta_click event to the dataLayer (for GTM).
   3. Mobile sticky bar (#stickyCta): shown once the hero buttons are scrolled past, or after 400px on pages without them. */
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

  function init() { tagAll(); bar(); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
