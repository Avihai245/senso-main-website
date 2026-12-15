/* Senso landing page (/lp): the scroll story. Language-neutral; every word comes from window.LPT (written into each page
   by _src/lp.py). Runs after gsap, ScrollTrigger and Lenis, which are bundled in front of this file by the build. */
(function () {
window.LPREADY = 1;
const T = window.LPT || {};
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const rtl = document.documentElement.dir === 'rtl';
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const mob = () => innerWidth <= 860;
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const dl = window.dataLayer = window.dataLayer || [];
const lang = document.documentElement.lang;
const seen = {};
const mark = step => { if (seen[step]) return; seen[step] = 1; dl.push({ event: 'lp_progress', lp_step: step, page_language: lang }); };

/* ---------- shared: show a screen, reveal n messages, keep the newest in view ---------- */
const show = (scope, attr, key) => $$('.s', scope).forEach(s => s.classList.toggle('on', s.getAttribute(attr) == key));
const reveal = (feed, n) => {
  const items = $$('.mm', feed); let changed = false;
  items.forEach((m, i) => { const on = i < n; if (m.classList.contains('on') !== on) { m.classList.toggle('on', on); changed = true; } });
  if (changed) { const view = feed.parentElement; const over = feed.scrollHeight - view.clientHeight; feed.style.transform = `translateY(${-Math.max(0, over)}px)`; }
};

/* one-line captions on a phone: shrink the type only when a language's words do not fit the width */
const fit = el => { el.style.fontSize = ''; if (!mob()) return; const w = el.parentElement.clientWidth - 8; const need = Math.max(el.scrollWidth, el.getBoundingClientRect().width); if (need > w) el.style.fontSize = (parseFloat(getComputedStyle(el).fontSize) * w / need) + 'px'; };

/* ---------- ACT 1: Noa's day ---------- */
const noa = $('#noa'), when = $('#when'), what = $('#what'), sbt = $('#sbt'), sb = $('#sb');
const notes = $$('#noa .nt'), gfeed = $('#gfeed'), dfeed = $('#dfeed'), mfeed = $('#mfeed'), gbar = $('#gbar'), mtype = $('#mtype');
const GN = $$('.mm', gfeed).length;
const cap = T.beats || [];
const beats = [['lock', 1.1, '07:42', cap[0]], ['group', 3.4, '10:15', cap[1]], ['dm', 1.1, '15:32', cap[2]], ['mom', 2.4, '21:10', cap[3]]];
const tot = beats.reduce((a, b) => a + b[1], 0);
const draft = [...(T.draft || '')], fine = [...(T.fine || '')];
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
let lastBeat = '';
const zph = $('#noa .big .ph'), ZM = () => mob() ? 1.55 : 1.85;
let lift = 0; /* on phones, lift the zoomed chat so the typing bar sits well above the browser's bottom bar */
const act1 = p => {
  let acc = 0, b = beats[0], t = 0;
  for (const x of beats) { const w = x[1] / tot; if (p <= acc + w || x === beats[beats.length - 1]) { b = x; t = clamp((p - acc) / w); break; } acc += w; }
  if (b[0] !== lastBeat) { if (b[0] === 'mom') { zph.style.transform = ''; const r = zph.getBoundingClientRect(); lift = mob() ? Math.max(0, r.bottom + r.height * .06 * (ZM() - 1) - innerHeight * .72) : 0; } lastBeat = b[0]; when.textContent = b[2]; sbt.textContent = b[2]; what.textContent = b[3]; fit(what); sb.classList.toggle('dk', b[0] !== 'lock'); show(noa, 'data-s', b[0]); }
  notes.forEach((n, i) => n.classList.toggle('on', b[0] !== 'lock' || t > (i + 1) * .22));
  if (b[0] === 'group') {
    reveal(gfeed, Math.floor(t * (GN + 1.2)));
    const locked = t > .93;
    if (gbar.classList.contains('locked') !== locked) { gbar.classList.toggle('locked', locked); gbar.innerHTML = locked ? esc(T.locked || '') : '<div class="in"></div><span class="send"></span>'; }
  }
  if (b[0] === 'dm') { reveal(dfeed, Math.floor(t * 4)); $('#dsub').textContent = t > .8 ? T.online : T.typing; }
  if (b[0] !== 'mom' && zph.style.transform) zph.style.transform = '';
  if (b[0] === 'mom') {
    const tt = t; let txt = [];
    if (tt < .12) txt = [];
    else if (tt < .45) txt = draft.slice(0, Math.ceil((tt - .12) / .33 * draft.length));
    else if (tt < .55) txt = draft;
    else if (tt < .75) txt = draft.slice(0, Math.ceil((1 - (tt - .55) / .2) * draft.length));
    else if (tt < .86) txt = fine.slice(0, Math.ceil((tt - .75) / .11 * fine.length));
    const ez = x => x < .5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2, zin = ez(clamp((tt - .05) / .11)), zout = ez(clamp((tt - .8) / .09)), zk = zin * (1 - zout);
    zph.style.transform = zk > .001 ? `translateY(${-lift * zk}px) scale(${1 + (ZM() - 1) * zk})` : '';
    const isSent = tt >= .9; reveal(mfeed, isSent ? 2 : 1);
    mtype.innerHTML = isSent ? '' : (txt.length ? esc(txt.join('')) + '<i class="cur"></i>' : '');
    const typing = tt > .12 && tt < .88; $('#msub').textContent = typing ? T.typing : T.online; $('#msub').classList.toggle('typing', typing);
  }
};

/* ---------- ACT 3: the same day, with Senso ---------- */
const rp = $('#replay'), rsbt = $('#rsbt'), rfeed = $('#rfeed'), tlis = $$('#replay .tl li'), caps = $$('#replay .c');
const rbeats = [[0, .9, '07:42'], [1, 1.2, '10:16'], [2, 1.1, '10:20'], [3, 2.2, '21:10'], [4, 1.1, '21:12']];
const rtot = rbeats.reduce((a, b) => a + b[1], 0); let lastR = -1;
const act3 = p => {
  let acc = 0, b = rbeats[0], t = 0;
  for (const x of rbeats) { const w = x[1] / rtot; if (p <= acc + w || x === rbeats[rbeats.length - 1]) { b = x; t = clamp((p - acc) / w); break; } acc += w; }
  if (b[0] !== lastR) { lastR = b[0]; show(rp, 'data-r', Math.min(3, b[0])); rsbt.textContent = b[2]; $('.sb', rp).classList.toggle('dk', b[0] === 3); tlis.forEach((l, i) => l.classList.toggle('on', i <= b[0])); caps.forEach((c, i) => c.classList.toggle('on', i === Math.min(3, b[0]))); const cs = $('.c.on .sh', rp); if (cs) fit(cs); }
  if (b[0] >= 3) reveal(rfeed, b[0] === 4 ? 4 : Math.min(4, Math.floor(t * 5) + 1));
  $('#rend').classList.toggle('on', b[0] === 4);
};

const done = () => document.documentElement.classList.remove('pre');
const staticPage = () => {
  noa.classList.add('static'); rp.classList.add('static');
  act1(1); act3(.6); $('#intro').style.position = 'static';
  $('#predict').classList.add('static');
  $$('#predict .pscn').forEach(s => { $('.pnum', s).textContent = s.dataset.v + '%'; $('.pbar i', s).style.width = s.dataset.v + '%'; $('.plab', s).textContent = (T.plab || [])[2] || ''; s.classList.add('hot'); });
  const o = $('#outro'); if (o) o.remove(); const bb = $('#bigbub'); if (bb) bb.remove();
  $$('#why .w').forEach(w => w.style.opacity = 1);
  done();
};

if (reduce || !window.gsap || !window.ScrollTrigger) { staticPage(); return; }

document.documentElement.classList.add('js');
gsap.registerPlugin(ScrollTrigger);
ScrollTrigger.config({ ignoreMobileResize: true });
let lenis = null;
if (window.Lenis) {
  lenis = new Lenis({ lerp: .085, wheelMultiplier: .9 });
  lenis.on('scroll', ScrollTrigger.update); gsap.ticker.add(t => lenis.raf(t * 1000)); gsap.ticker.lagSmoothing(0);
  $$('a[href^="#"]').forEach(a => a.addEventListener('click', e => { const t = $(a.getAttribute('href')); if (t) { e.preventDefault(); lenis.scrollTo(t, { duration: 1.5 }); } }));
  /* the sign-in popup of /cta.js locks the page: stop the smooth scroll while it is open */
  new MutationObserver(() => { if (document.querySelector('.sn-pop-w')) lenis.stop(); else lenis.start(); }).observe(document.body, { childList: true });
}

/* act 1: intro -> into her phone -> her day -> what reached you -> the turn */
const big = $('#noa .big'), sides = $$('#noa .side'), ol = $$('#outro .l');
gsap.set(big, { y: () => innerHeight * (mob() ? .62 : .72), scale: .74 }); gsap.set(sides, { autoAlpha: 0 });
done();
const I0 = .07, D0 = .09, D1 = .80;
const a1 = gsap.timeline({
  defaults: { ease: 'none' }, scrollTrigger: {
    trigger: '#noa .stage', start: 'top top', end: () => '+=' + (mob() ? 1050 : 1150) + '%', pin: true, scrub: .6, anticipatePin: 1, invalidateOnRefresh: true,
    onUpdate: s => { act1(clamp((s.progress - D0) / (D1 - D0))); if (s.progress > .2) mark('day_started'); if (s.progress > D1) mark('day_end'); }
  }
});
a1.to('#intro', { y: -140, autoAlpha: 0, duration: I0 * .8, ease: 'power2.in' }, 0)
  .to(big, { y: 0, scale: 1, duration: I0, ease: 'power2.inOut' }, 0)
  .to(sides, { autoAlpha: 1, duration: .02 }, I0)
  .to(sides, { autoAlpha: 0, duration: .02 }, D1 + .01)
  .to(big, { scale: .62, autoAlpha: .07, y: () => mob() ? innerHeight * .12 : innerHeight * .08, duration: .04, ease: 'power2.inOut' }, D1 + .01)
  .to('#outro', { '--scrim': 1, duration: .02 }, D1 + .02)
  .fromTo(ol[0], { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: .01 }, D1 + .03).to(ol[0], { opacity: 0, y: -20, duration: .01 }, D1 + .068)
  .fromTo('#bigbub', { opacity: 0, scale: .4, yPercent: 30 }, { opacity: 1, scale: 1, yPercent: 0, duration: .03, ease: 'back.out(1.6)' }, D1 + .072)
  .fromTo(ol[1], { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: .01 }, D1 + .085).to(ol[1], { opacity: 0, y: -20, duration: .01 }, D1 + .118)
  .fromTo(ol[2], { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: .01 }, D1 + .124).to(ol[2], { opacity: 0, y: -20, duration: .01 }, D1 + .152)
  .to('#bigbub', { opacity: 0, scale: .6, y: -40, duration: .02 }, D1 + .15)
  .to(big, { autoAlpha: 0, duration: .02 }, D1 + .15)
  .fromTo(ol[3], { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: .01 }, D1 + .162)
  .to({}, { duration: .02 }, .98);

/* the rest is built one section per task, so no single task holds the page up (Total Blocking Time) */
const steps = [
() => {
/* the reason, word by word */
const fill = el => {
  el.innerHTML = el.textContent.split(/(\s+)/).map(t => t.trim() ? `<span class="w">${esc(t)}</span>` : t).join('');
  gsap.to($$('.w', el), { opacity: 1, stagger: .1, ease: 'none', scrollTrigger: { trigger: el, start: 'top 78%', end: 'bottom 45%', scrub: true } });
};
fill($('#why .lead'));

},
() => {
/* act 3: the same day with Senso */
gsap.timeline({ scrollTrigger: { trigger: '#replay .stage', start: 'top top', end: () => '+=' + (mob() ? 600 : 680) + '%', pin: true, scrub: .6, anticipatePin: 1, invalidateOnRefresh: true, onUpdate: s => { act3(s.progress); if (s.progress > .25) mark('alert_seen'); if (s.progress > .85) mark('replay_end'); } } }).to({}, { duration: 1 });

},
() => {
/* context: the scan line reads in the page's direction */
const side = rtl ? 'right' : 'left';
const c = gsap.timeline({ defaults: { ease: 'none' }, scrollTrigger: { trigger: '#context .stage', start: 'top top', end: () => '+=' + (mob() ? 170 : 200) + '%', pin: true, scrub: 1, anticipatePin: 1 } });
$$('#context .bub').forEach((b, i) => {
  const s = $('.scan', b), t = i * .32;
  c.fromTo(s, { opacity: 0, [side]: '0%' }, { opacity: 1, [side]: '0%', duration: .02 }, .08 + t).to(s, { [side]: '100%', duration: .18 }, .1 + t).to(s, { opacity: 0, duration: .02 }, .28 + t)
    .to($('.ctx', b), { opacity: 1, duration: .06 }, .2 + t).to($('.verd', b), { opacity: 1, y: 0, duration: .08, ease: 'power3.out' }, .28 + t);
});
c.to({}, { duration: .2 }, .8);

},
() => {
/* predict: connect the dots across chats */
const P = gsap.timeline({ defaults: { ease: 'none' }, scrollTrigger: { trigger: '#predict .stage', start: 'top top', end: () => '+=' + (mob() ? 440 : 480) + '%', pin: true, scrub: .8, anticipatePin: 1, invalidateOnRefresh: true, onUpdate: s => { if (s.progress > .4) mark('predict_alert'); } } });
const pscn = $$('#predict .pscn'), plab = T.plab || ['', '', ''];
pscn.forEach((s, k) => {
  const o = k * .5, ms = $$('.pmsg', s), m = { v: 0 }, num = $('.pnum', s), bar = $('.pbar i', s), lab = $('.plab', s);
  if (k) { gsap.set(s, { autoAlpha: 0 }); P.to(pscn[0], { autoAlpha: 0, y: -30, duration: .03 }, o - .03).fromTo(s, { autoAlpha: 0, y: 30 }, { autoAlpha: 1, y: 0, duration: .03, immediateRender: false }, o); }
  ms.forEach((x, i) => P.fromTo(x, { autoAlpha: 0, y: 24 }, { autoAlpha: 1, y: 0, duration: .03 }, o + .04 + i * .065));
  P.fromTo($('.pline', s), { scaleY: 0 }, { scaleY: 1, duration: .26 }, o + .05);
  P.to(m, { v: +s.dataset.v, duration: .26, onUpdate: () => { const v = Math.round(m.v); num.textContent = v + '%'; bar.style.width = v + '%'; lab.textContent = v < 30 ? plab[0] : v < 62 ? plab[1] : plab[2]; s.classList.toggle('hot', v >= 62); } }, o + .05);
  P.fromTo($('.palert', s), { autoAlpha: 0, y: 20, scale: .96 }, { autoAlpha: 1, y: 0, scale: 1, duration: .04, ease: 'back.out(1.5)' }, o + .33);
});
const pst = $('#predict .stage'), pbd = $('#predict .pboard'), povf = () => Math.max(0, pbd.offsetTop + pbd.offsetHeight + 14 - pst.clientHeight);
P.to(['#predict .phd', '#predict .pboard'], { y: () => -povf(), duration: .16, ease: 'power1.inOut' }, .12);
if (mob()) P.to('#predict .phd', { autoAlpha: 0, duration: .1 }, .18);
P.to({}, { duration: .08 }, .92);

},
() => {
/* detector stack */
const cards = $$('.card');
cards.forEach((cd, i) => { const nx = cards[i + 1]; if (!nx) return; gsap.to(cd, { scale: .92, autoAlpha: .5, ease: 'none', scrollTrigger: { trigger: nx, start: 'top 85%', end: 'top 20%', scrub: true } }); });

const rise = (sel, trig, st = .08) => gsap.from(sel, { y: 40, autoAlpha: 0, duration: 1, ease: 'power4.out', stagger: st, scrollTrigger: { trigger: trig || sel, start: 'top 85%', once: true } });
rise('#detector .intro>*', '#detector .intro', .1);
rise('#together .tg>div:first-child>*', '#together'); rise('.talk>div', '.talk', .35);
gsap.utils.toArray('.fig').forEach(f => rise(f.children, f));
rise('.already');
if (!mob()) rise('.plan', '.pl', .1);
rise('#close .mk,#close h2,#close>.wrap>p,#close .ctas,#close .stores', '#close', .1);

ScrollTrigger.create({ start: 30, end: 'max', toggleClass: { targets: '#nav', className: 'solid' } });
$$('section.light').forEach(s => ScrollTrigger.create({ trigger: s, start: 'top 64px', end: 'bottom 64px', onToggle: st => document.body.classList.toggle('onlight', st.isActive) }));
ScrollTrigger.create({ trigger: '#context', start: 'top 80%', endTrigger: '#close', end: 'top 70%', onToggle: s => { const b = $('#mcta'); b.classList.toggle('on', s.isActive); b.setAttribute('aria-hidden', s.isActive ? 'false' : 'true'); const a = $('a', b); if (s.isActive) a.removeAttribute('tabindex'); else a.setAttribute('tabindex', '-1'); } });
ScrollTrigger.create({ trigger: '#predict', start: 'top 60%', end: 'bottom 40%', onToggle: s => $('#mcta').classList.toggle('hide', s.isActive) });
ScrollTrigger.create({ trigger: '#plans', start: 'top 70%', once: true, onEnter: () => mark('plans_seen') });
ScrollTrigger.create({ trigger: '#close', start: 'top 70%', once: true, onEnter: () => mark('page_end') });
}];
const next = () => { const f = steps.shift(); if (f) { f(); setTimeout(next, 0); } else { ScrollTrigger.refresh(); } };
setTimeout(next, 0);
})();
