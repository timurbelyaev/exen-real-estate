/* EXEN Real Estate — демо сайта (Мерсин: районы). Шапка и меню, поиск и фильтры, окна, избранное, каталог, отзывы, галерея. */
(function () {
  'use strict';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var OH = window.OH || { p: [], country: {}, rates: { usd: 1 }, sc: {} };
  var NB = ' ';
  var MOB = window.matchMedia('(max-width:760px)');
  var FINE = window.matchMedia('(hover:hover) and (pointer:fine)');
  function wa(t) { return 'https://wa.me/' + (OH.wa || '') + '?text=' + encodeURIComponent(t); }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function num(n) { return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, NB); }
  function price(p) { return p.cur + num(p.price); }
  function plural(n, a, b, c) { var x = n % 10, y = n % 100; return x === 1 && y !== 11 ? a : (x >= 2 && x <= 4 && (y < 12 || y > 14) ? b : c); }
  function nproj(n) { return n + ' ' + plural(n, 'объект', 'объекта', 'объектов'); }
  function store(k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; } return null; }
  var SVG = {
    heart: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 20s-7.5-4.6-7.5-10A4.3 4.3 0 0 1 12 7.6 4.3 4.3 0 0 1 19.5 10c0 5.4-7.5 10-7.5 10z"/></svg>',
    share: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="6" r="2.5"/><circle cx="18" cy="18" r="2.5"/><path d="M8.2 10.8l7.6-3.6M8.2 13.2l7.6 3.6"/></svg>',
    check: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>',
    x: '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>'
  };

  /* ---------- тосты: тёмные пилюли справа снизу, 3 с ---------- */
  function toast(t, ico) {
    var box = $('.toasts'); if (!box) return;
    var el = document.createElement('div'); el.className = 'tst';
    el.innerHTML = '<i>' + (SVG[ico] || SVG.check) + '</i><span></span>'; el.lastChild.textContent = t;
    box.appendChild(el);
    while (box.children.length > 3) box.removeChild(box.firstChild);
    setTimeout(function () { el.classList.add('out'); setTimeout(function () { if (el.parentNode) el.parentNode.removeChild(el); }, 220); }, 3000);
  }

  /* ---------- слои: меню, шторки, окна, галерея — фокус внутри, Esc, блок прокрутки ---------- */
  var stack = [];
  var FOC = 'a[href], button:not([disabled]), input:not([type="hidden"]), select, textarea, [tabindex]:not([tabindex="-1"])';
  function focusables(el) { return $$(FOC, el).filter(function (x) { return x.offsetParent !== null && !x.closest('[hidden]') && x.tabIndex !== -1; }); }
  function openLayer(el, opener, first) {
    if (!el || el.classList.contains('open')) return;
    stack.push({ el: el, ret: opener || document.activeElement });
    el.classList.add('open'); el.setAttribute('aria-hidden', 'false');
    document.documentElement.classList.add('lock');
    setTimeout(function () { var f = (first && $(first, el)) || focusables(el).filter(function (x) { return !x.closest('.mdl-x') && !x.matches('[data-close]'); })[0] || focusables(el)[0]; if (f) f.focus({ preventScroll: true }); }, 60);
  }
  function closeLayer(el) {
    var i = -1; stack.forEach(function (s, j) { if (s.el === el) i = j; }); if (i < 0) return;
    var s = stack.splice(i, 1)[0];
    el.classList.remove('open'); el.setAttribute('aria-hidden', 'true');
    if (!stack.length) document.documentElement.classList.remove('lock');
    if (el.id === 'mnav') $$('.burger').forEach(function (b) { b.setAttribute('aria-expanded', 'false'); });
    if (s.ret && s.ret.focus && document.contains(s.ret)) s.ret.focus({ preventScroll: true });
  }
  function topLayer() { return stack.length ? stack[stack.length - 1].el : null; }
  // exen-plus.js (quiz, calculator) reuses the same focus-trapped layers and toasts
  window.OHUI = { openLayer: openLayer, closeLayer: closeLayer, toast: toast };
  document.addEventListener('keydown', function (e) {
    var t = topLayer(); if (!t) return;
    if (e.key === 'Escape') { if (closePop(true)) return; e.preventDefault(); closeLayer(t); return; }
    if (e.key === 'Tab') {
      var f = focusables(t); if (!f.length) return;
      var a = f[0], z = f[f.length - 1];
      if (e.shiftKey && document.activeElement === a) { e.preventDefault(); z.focus(); }
      else if (!e.shiftKey && document.activeElement === z) { e.preventDefault(); a.focus(); }
      else if (!t.contains(document.activeElement)) { e.preventDefault(); a.focus(); }
    }
  });
  document.addEventListener('click', function (e) {
    var t = topLayer(); if (!t) return;
    if (e.target === t || (e.target.closest('[data-close]') && t.contains(e.target))) closeLayer(t);
  });
  // шторки на телефоне: свайп вниз за «ручку» или шапку закрывает
  function swipeClose(layer, panel) {
    var y0 = null, dy = 0;
    panel.addEventListener('touchstart', function (e) {
      if (!MOB.matches) return; var t = e.target;
      if (!t.closest('.grip, .fp-h, .ml-top') && panel.scrollTop > 0) return;
      if (!t.closest('.grip, .fp-h, .ml-top')) return;
      y0 = e.touches[0].clientY; dy = 0; panel.style.transition = 'none';
    }, { passive: true });
    panel.addEventListener('touchmove', function (e) { if (y0 === null) return; dy = Math.max(0, e.touches[0].clientY - y0); panel.style.transform = 'translateY(' + dy + 'px)'; }, { passive: true });
    panel.addEventListener('touchend', function () {
      if (y0 === null) return; y0 = null; panel.style.transition = ''; panel.style.transform = '';
      if (dy > 90) closeLayer(layer);
    });
  }
  $$('.fp, .mdl').forEach(function (l) { var p = $('.fp-p, .mdl-p', l); if (p) swipeClose(l, p); });

  /* ---------- шапка: сжатие после 120 px, мега-меню, язык ---------- */
  var hdrMain = $('.hdr:not(.hdr-over):not(.hdr-fix)'), fix = $('.hdr-fix');
  var fixOn = false;
  function onScrollHdr() {
    var y = window.scrollY, on = y > 120;
    if (hdrMain) hdrMain.classList.toggle('sm', on);
    if (fix && on !== fixOn) {
      fixOn = on; fix.classList.toggle('show', on);
      if (on) { fix.removeAttribute('inert'); fix.removeAttribute('aria-hidden'); } else { fix.setAttribute('inert', ''); fix.setAttribute('aria-hidden', 'true'); closeMM(); closeLdd(); }
    }
  }
  window.addEventListener('scroll', onScrollHdr, { passive: true }); onScrollHdr();

  var mmOv = $('.mm-ov'), mmCur = null, mmBtn = null, tOpen = 0, tClose = 0;
  function zoom() { return parseFloat(getComputedStyle(document.documentElement).zoom) || 1; }
  function placeMM() {
    if (!mmCur || !mmBtn) return;
    var h = mmBtn.closest('.hdr'), r = h.getBoundingClientRect(), z = zoom();
    var top = r.bottom / z + (h.classList.contains('hdr-over') ? 2 : 12);
    if (r.bottom < 20) { closeMM(); return; }
    mmCur.style.top = top + 'px';
  }
  function openMM(btn) {
    clearTimeout(tOpen); clearTimeout(tClose);
    var mm = document.getElementById(btn.getAttribute('aria-controls')); if (!mm) return;
    if (mmCur === mm && mmBtn === btn) return;
    closeMM(true);
    mmCur = mm; mmBtn = btn; mm.hidden = false; btn.setAttribute('aria-expanded', 'true');
    btn.closest('.hdr').classList.add('mm-on'); if (mmOv) mmOv.classList.add('on');
    placeMM();
  }
  function closeMM(swap) {
    clearTimeout(tOpen); clearTimeout(tClose);
    if (!mmCur) return false;
    mmCur.hidden = true; mmBtn.setAttribute('aria-expanded', 'false');
    var h = mmBtn.closest('.hdr'); mmCur = null; mmBtn = null;
    if (!swap) { if (mmOv) mmOv.classList.remove('on'); }
    setTimeout(function () { if (!mmCur) { h.classList.remove('mm-on'); if (mmOv) mmOv.classList.remove('on'); } }, swap ? 0 : 200);
    return true;
  }
  $$('.nv').forEach(function (b) {
    b.addEventListener('click', function () { if (mmBtn === b) closeMM(); else openMM(b); });
    b.addEventListener('mouseenter', function () { if (!FINE.matches) return; clearTimeout(tClose); clearTimeout(tOpen); tOpen = setTimeout(function () { openMM(b); }, 150); });
    b.addEventListener('mouseleave', function () { clearTimeout(tOpen); if (mmBtn === b) tClose = setTimeout(closeMM, 150); });
    b.addEventListener('keydown', function (e) { if (e.key === 'ArrowDown') { e.preventDefault(); openMM(b); var f = focusables(mmCur)[0]; if (f) f.focus(); } });
  });
  $$('.mm').forEach(function (mm) {
    mm.addEventListener('mouseenter', function () { clearTimeout(tClose); });
    mm.addEventListener('mouseleave', function () { if (FINE.matches) tClose = setTimeout(closeMM, 150); });
    mm.addEventListener('click', function (e) { if (e.target.closest('a, [data-lead]')) closeMM(); });
  });
  if (mmOv) mmOv.addEventListener('click', function () { closeMM(); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && mmCur && !topLayer()) { var b = mmBtn; closeMM(); b.focus(); } });
  document.addEventListener('mousedown', function (e) { if (mmCur && !mmCur.contains(e.target) && !e.target.closest('.nv')) closeMM(); });
  document.addEventListener('focusin', function (e) { if (mmCur && !mmCur.contains(e.target) && !e.target.closest('.nv')) closeMM(); });
  window.addEventListener('scroll', placeMM, { passive: true });
  window.addEventListener('resize', function () { closeMM(); closeLdd(); });

  var lddOpen = null;
  function closeLdd() { if (!lddOpen) return; $('.ldd-p', lddOpen).hidden = true; $('.ldd-b', lddOpen).setAttribute('aria-expanded', 'false'); lddOpen = null; }
  $$('.ldd').forEach(function (d) {
    var b = $('.ldd-b', d), p = $('.ldd-p', d);
    b.addEventListener('click', function () { if (lddOpen === d) { closeLdd(); return; } closeLdd(); p.hidden = false; b.setAttribute('aria-expanded', 'true'); lddOpen = d; });
  });
  document.addEventListener('mousedown', function (e) { if (lddOpen && !lddOpen.contains(e.target)) closeLdd(); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && lddOpen) { var b = $('.ldd-b', lddOpen); closeLdd(); b.focus(); } });

  /* ---------- мобильное меню ---------- */
  var mnav = $('#mnav');
  if (mnav) {
    $$('.burger').forEach(function (b) { b.addEventListener('click', function () { b.setAttribute('aria-expanded', 'true'); openLayer(mnav, b); }); });
    $$('.ma-b', mnav).forEach(function (b) {
      b.addEventListener('click', function () {
        var on = b.getAttribute('aria-expanded') !== 'true';
        b.setAttribute('aria-expanded', on ? 'true' : 'false'); document.getElementById(b.getAttribute('aria-controls')).hidden = !on;
      });
    });
    mnav.addEventListener('click', function (e) { if (e.target.closest('.mnav-l a, .mnav-c a')) closeLayer(mnav); });
  }

  /* ---------- избранное ---------- */
  var FAV_KEY = 'oh-fav', fav = [];
  try { fav = JSON.parse(store(FAV_KEY) || '[]') || []; } catch (e) { fav = []; }
  function syncFav(root) { $$('.fav', root).forEach(function (b) { b.setAttribute('aria-pressed', fav.indexOf(b.dataset.fav) >= 0 ? 'true' : 'false'); }); }
  document.addEventListener('click', function (e) {
    var b = e.target.closest('.fav'); if (!b) return;
    e.preventDefault(); e.stopPropagation();
    var s = b.dataset.fav, i = fav.indexOf(s);
    if (i >= 0) fav.splice(i, 1); else fav.push(s);
    store(FAV_KEY, JSON.stringify(fav));
    syncFav(document);
    toast(i >= 0 ? 'Убрано из избранного' : 'Добавлено в избранное', 'heart');
  });
  syncFav(document);

  /* ---------- карточки проектов (разметка — как в build.py) ---------- */
  var ICON = { heart: '', arr_ne: '', pin: '', arr: '', doc: '', x: SVG.x };
  (function () {
    var T = $('#icons');
    if (T) { ['heart', 'arr_ne', 'pin', 'arr', 'x'].forEach(function (k) { var x = $('[data-i="' + k + '"]', T.content); if (x) ICON[k] = x.innerHTML; }); return; }
    var c = $('.pcard'); if (c) { ICON.heart = $('.fav', c).innerHTML; ICON.arr_ne = $('.pc-t svg', c).outerHTML; }
    var f = $('.fcard'); if (f) { ICON.arr = $('.fc-more svg', f).outerHTML; ICON.doc = $('.fc-btns .ib', f).innerHTML; }
  })();
  function imgTag(p, sizes) {
    var src = 'img/' + p.img + '.jpg', set = (p.w > p.w800 ? 'img/' + p.img + '-800.jpg ' + p.w800 + 'w, ' : '') + src + ' ' + p.w + 'w';
    return '<img src="' + src + '" srcset="' + set + '" sizes="' + sizes + '" width="' + p.w + '" height="' + p.h + '" alt="' + esc(p.n) + '" loading="lazy" decoding="async">';
  }
  function favBtn(p) { return '<button class="fav" type="button" data-fav="' + p.s + '" aria-pressed="false" aria-label="В избранное: ' + esc(p.n) + '">' + ICON.heart + '</button>'; }
  function where(p) { return OH.country[p.c] + ' · ' + p.city; }
  function card(p, cls) {
    var tags = p.tags.map(function (t) { return '<span class="pill pt">' + esc(t) + '</span>'; }).join('');
    return '<article class="pcard' + (cls ? ' ' + cls : '') + '" data-c="' + p.c + '"><div class="pc-img">' + imgTag(p, '(max-width:760px) 100vw, (max-width:1180px) 50vw, 420px') +
      '<span class="pill pw">' + where(p) + '</span>' + favBtn(p) + '</div><div class="pc-b"><div class="pc-t"><a href="obekt-' + p.s + '.html">' + esc(p.n) + '</a>' + ICON.arr_ne + '</div>' +
      '<span class="pc-p">' + price(p) + '</span><div class="pc-tags">' + tags + '</div></div></article>';
  }
  function fcard(p) {
    var tags = p.tags.map(function (t) { return '<span class="pill pg">' + esc(t) + '</span>'; }).join('');
    var pt = 'Здравствуйте! Интересует объект: ' + p.n + (p.code ? ' (код ' + p.code + ')' : '') + ', ' + p.city + ', ' + OH.country[p.c] + '.';
    return '<article class="fcard" data-c="' + p.c + '">' + imgTag(p, '(max-width:1180px) 50vw, 540px') + '<span class="fc-sh"></span><span class="fc-pills">' + (p.code ? '<span class="pill ps">Код ' + p.code + '</span>' : '') + '<span class="pill pw">' + where(p) + '</span></span>' +
      favBtn(p).replace('class="fav"', 'class="fav fav-lg"') + '<div class="fc-b"><h3><a href="obekt-' + p.s + '.html">' + esc(p.n) + '</a></h3><span class="fc-p">' + price(p) + '</span><div class="pc-tags">' + tags + '</div>' +
      '<div class="fc-btns"><span class="btn btn-white btn-md fc-more">Подробнее об объекте' + ICON.arr + '</span><a class="ib ib-glass" href="' + wa(pt) + '" target="_blank" rel="noopener" aria-label="Написать в WhatsApp: ' + esc(p.n) + '">' + ICON.doc + '</a></div></div></article>';
  }
  function bySlug(s) { return OH.p.filter(function (p) { return p.s === s; })[0]; }

  /* ---------- карусели на телефоне: точки ---------- */
  function items(c) { return Array.prototype.filter.call(c.children, function (k) { return k.offsetParent !== null && !k.classList.contains('big'); }); }
  function setupDots(c, d) {
    function idx() { var l = items(c); if (!l.length) return 0; var x = c.scrollLeft, best = 0, bd = 1e9; l.forEach(function (k, i) { var dd = Math.abs(k.offsetLeft - l[0].offsetLeft - x); if (dd < bd) { bd = dd; best = i; } }); return best; }
    function paint() { var i = idx(); $$('span', d).forEach(function (x, j) { x.classList.toggle('on', j === i); }); }
    c._dots = function () { d.innerHTML = items(c).map(function () { return '<span></span>'; }).join(''); paint(); };
    c._dots(); c.addEventListener('scroll', function () { requestAnimationFrame(paint); }, { passive: true });
    MOB.addEventListener && MOB.addEventListener('change', c._dots);
  }
  $$('.js-car').forEach(function (c) { var d = c.nextElementSibling; if (d && d.classList.contains('dots')) setupDots(c, d); });
  var revsEl = $('.js-revs'), revDots = $('.rev-dots');
  if (revsEl && revDots) setupDots(revsEl, revDots);

  /* ---------- главная: направления ---------- */
  var dirs = $('.js-dirs');
  if (dirs) {
    var dl = $$('.dir', dirs);
    dirs.addEventListener('click', function (e) {
      var d = e.target.closest('.dir'); if (!d || d.classList.contains('on') || e.target.closest('a')) return;
      var i = dl.indexOf(d);
      dl.forEach(function (x, j) { x.classList.toggle('on', j === i); $('.dir-open', x).setAttribute('aria-expanded', j === i ? 'true' : 'false'); });
      dirs.dataset.on = i;
      if (MOB.matches) setTimeout(function () { var t = d.getBoundingClientRect().top; if (t < 80) window.scrollBy({ top: t - 90, behavior: 'smooth' }); }, 60);
    });
  }

  /* ---------- главная: популярные по странам ---------- */
  var popChips = $('.js-popchips'), popGrid = $('.js-popgrid');
  if (popChips && popGrid) popChips.addEventListener('click', function (e) {
    var b = e.target.closest('.chip'); if (!b || b.getAttribute('aria-pressed') === 'true') return;
    $$('.chip', popChips).forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
    var c = b.dataset.c, list = !c ? OH.pop.map(bySlug).slice(0, 5) : OH.p.filter(function (p) { return p.c === c; }).sort(function (a, b) { return a.pop - b.pop; }).slice(0, 5);
    popGrid.innerHTML = fcard(list[0]) + card(list[0], 'm-only') + list.slice(1).map(function (p) { return card(p); }).join('');
    popGrid.classList.remove('swap'); void popGrid.offsetWidth; popGrid.classList.add('swap');
    syncFav(popGrid); popGrid.scrollLeft = 0; if (popGrid._dots) popGrid._dots();
  });

  /* ---------- главная: отзывы ---------- */
  if (revsEl) {
    var rv = $$('.rev', revsEl), rc = 0;
    var paintRev = function () {
      var n = rv.length;
      rv.forEach(function (r, i) { var o = (i - rc + n) % n; r.classList.toggle('big', o === 0); r.style.order = o; });
      revsEl.classList.remove('swap'); void revsEl.offsetWidth; revsEl.classList.add('swap');
    };
    var rp = $('.js-rprev'), rn = $('.js-rnext');
    if (rp) rp.addEventListener('click', function () { rc = (rc - 1 + rv.length) % rv.length; paintRev(); });
    if (rn) rn.addEventListener('click', function () { rc = (rc + 1) % rv.length; paintRev(); });
    rv.forEach(function (r, i) { r.style.order = i; });
    MOB.addEventListener && MOB.addEventListener('change', function () { if (MOB.matches && rc) { rc = 0; paintRev(); } });
  }

  /* ================= поиск и фильтры: общее состояние ================= */
  var RATES = OH.rates || { usd: 1 }, SC = OH.sc || {};
  var CURS = { eur: '€', usd: '$' };
  var TYPE_L = { villa: 'Дом / вилла', apt: 'Квартира / апартаменты' };
  var COND_L = OH.st || {};
  var GOAL_L = { live: 'Для жизни', holiday: 'Для отдыха', invest: 'Для инвестиций', rent: 'Сдавать в аренду' };
  var SORT_L = { asc: 1, desc: 1 };
  function S0() { return { country: '', city: [], bfrom: null, bto: null, cur: 'eur', goal: '', type: '', cond: '', sort: '' }; }
  function intp(v) { v = parseInt(String(v || '').replace(/\D/g, ''), 10); return isFinite(v) && v > 0 ? v : null; }
  function fromURL(q) {
    var s = S0();
    if (OH.country[q.get('country')]) s.country = q.get('country');
    s.city = (q.get('city') || '').split(',').filter(function (c, i, a) { return SC[c] && a.indexOf(c) === i; });
    if (s.country) s.city = s.city.filter(function (c) { return SC[c] === s.country; });
    else if (s.city.length && s.city.every(function (c) { return SC[c] === SC[s.city[0]]; }) && q.get('city').indexOf(',') < 0) s.country = SC[s.city[0]];
    if (RATES[q.get('cur')]) s.cur = q.get('cur');
    s.bfrom = intp(q.get('budget_from')); s.bto = intp(q.get('budget_to') || q.get('budget'));
    if (s.bfrom && s.bto && s.bfrom > s.bto) { var t = s.bfrom; s.bfrom = s.bto; s.bto = t; }
    if (GOAL_L[q.get('goal')]) s.goal = q.get('goal');
    if (TYPE_L[q.get('type')]) s.type = q.get('type');
    if (COND_L[q.get('cond')]) s.cond = q.get('cond');
    if (SORT_L[q.get('sort')]) s.sort = q.get('sort');
    return s;
  }
  function toQuery(s, extra) {
    var p = new URLSearchParams();
    if (s.country) p.set('country', s.country);
    if (s.city.length) p.set('city', s.city.join(','));
    if (s.bfrom) p.set('budget_from', s.bfrom);
    if (s.bto) p.set('budget_to', s.bto);
    if ((s.bfrom || s.bto) && s.cur !== 'eur') p.set('cur', s.cur);
    ['goal', 'type', 'cond', 'sort'].forEach(function (k) { if (s[k]) p.set(k, s[k]); });
    if (extra) Object.keys(extra).forEach(function (k) { if (extra[k]) p.set(k, extra[k]); });
    var q = p.toString().replace(/%2C/g, ','); return q ? '?' + q : '';
  }
  function condOk(p, v) { return !v || p.st === v; }
  function match(p, s) {
    if (s.country && p.c !== s.country) return false;
    if (s.city.length && s.city.indexOf(p.city) < 0) return false;
    if (s.bfrom || s.bto) {
      if (p.usd === null) return false;
      var r = RATES[s.cur] || 1;
      if (s.bfrom && p.usd < s.bfrom * r) return false;
      if (s.bto && p.usd > s.bto * r) return false;
    }
    if (s.type && p.kind !== s.type) return false;
    return condOk(p, s.cond);
  }
  function filtered(s) {
    var l = OH.p.filter(function (p) { return match(p, s); });
    if (s.sort === 'asc' || s.sort === 'desc') l.sort(function (a, b) { if (a.usd === null) return 1; if (b.usd === null) return -1; return s.sort === 'asc' ? a.usd - b.usd : b.usd - a.usd; });
    else l.sort(function (a, b) { return a.pop - b.pop; });
    return l;
  }
  function nice(v) { // «красивое» круглое число для быстрых значений и ползунка
    if (v <= 0) return 0; var e = Math.pow(10, Math.floor(Math.log10(v))), m = v / e;
    var st = [1, 1.5, 2, 2.5, 3, 4, 5, 6, 7, 8, 10], b = st.reduce(function (a, x) { return Math.abs(x - m) < Math.abs(a - m) ? x : a; }, 1);
    return Math.round(b * e);
  }
  function money(v, cur) { return num(v) + NB + CURS[cur]; }
  function budgetText(s, empty) {
    if (s.bfrom && s.bto) return num(s.bfrom) + '–' + money(s.bto, s.cur);
    if (s.bto) return 'до ' + money(s.bto, s.cur);
    if (s.bfrom) return 'от ' + money(s.bfrom, s.cur);
    return empty;
  }
  function bMax(cur) { return nice(3500000 / (RATES[cur] || 1)); }
  function quick(cur) { return [300000, 500000, 1000000, 2000000].map(function (u) { return cur === 'usd' || cur === 'eur' ? u : nice(u / (RATES[cur] || 1)); }); }
  function nAct(s) { return (s.country ? 1 : 0) + s.city.length + ((s.bfrom || s.bto) ? 1 : 0) + (s.type ? 1 : 0) + (s.cond ? 1 : 0); }

  var S = fromURL(new URLSearchParams(location.search));
  var onState = null;      // каталог подписывается и перерисовывает сетку
  var CLOSE_ON = { country: 1, goal: 1, type: 1, cond: 1 };
  function show(k) {
    if (k === 'country') return S.country ? OH.country[S.country] : 'Весь Мерсин';
    if (k === 'city') return S.city.length ? S.city.join(', ') : 'Все локации';
    if (k === 'budget') return budgetText(S, 'Любой');
    if (k === 'goal') return S.goal ? GOAL_L[S.goal] : 'Любая';
    if (k === 'type') return S.type ? TYPE_L[S.type] : 'Любой';
    if (k === 'cond') return S.cond ? COND_L[S.cond] : 'Любой';
    if (k === 'place') return S.city.length ? S.city.join(', ') : (S.country ? OH.country[S.country] : 'Весь Мерсин');
    return '';
  }
  var lastCur = null;
  function paint() {
    $$('[data-k][data-v]').forEach(function (b) {
      var k = b.dataset.k, v = b.dataset.v, on = k === 'city' ? S.city.indexOf(v) >= 0 : String(S[k] || '') === v;
      var role = b.getAttribute('role');
      b.setAttribute(role === 'radio' || role === 'checkbox' ? 'aria-checked' : 'aria-pressed', on ? 'true' : 'false');
      if (k === 'city' && b.dataset.c) b.hidden = !!(S.country && b.dataset.c !== S.country);
    });
    $$('.sp-g[data-c]').forEach(function (g) { g.hidden = !!(S.country && g.dataset.c !== S.country); });
    $$('[data-show]').forEach(function (el) { el.textContent = show(el.dataset.show); });
    var n = filtered(S).length;
    $$('[data-total]').forEach(function (el) { el.textContent = n; });
    $$('[data-total-p]').forEach(function (el) { el.textContent = nproj(n); });
    var na = nAct(S);
    $$('[data-nact]').forEach(function (el) { el.textContent = na ? ' · ' + na : ''; });
    // бюджет: поля, ползунок, быстрые значения
    $$('[data-b]').forEach(function (i) { if (document.activeElement !== i) { var v = i.dataset.b === 'from' ? S.bfrom : S.bto; i.value = v ? num(v) : ''; } });
    var M = bMax(S.cur);
    $$('.rng').forEach(function (r) {
      var lo = $('[data-r="from"]', r), hi = $('[data-r="to"]', r);
      var a = S.bfrom ? Math.min(100, Math.round(S.bfrom / M * 100)) : 0, b = S.bto ? Math.min(100, Math.round(S.bto / M * 100)) : 100;
      if (document.activeElement !== lo) lo.value = a; if (document.activeElement !== hi) hi.value = b;
      var f = $('.rng-t i', r); f.style.left = lo.value + '%'; f.style.width = Math.max(0, hi.value - lo.value) + '%';
    });
    if (lastCur !== S.cur) {
      lastCur = S.cur;
      var q = quick(S.cur);
      $$('[data-qk]').forEach(function (box) {
        box.innerHTML = q.map(function (v) { return '<button class="chip" type="button" data-qto="' + v + '">до ' + num(v) + '</button>'; }).join('') +
          '<button class="chip" type="button" data-qfrom="' + q[3] + '">' + num(q[3]) + '+</button>';
      });
    }
    $$('[data-qto]').forEach(function (b) { b.setAttribute('aria-pressed', !S.bfrom && S.bto === +b.dataset.qto ? 'true' : 'false'); });
    $$('[data-qfrom]').forEach(function (b) { b.setAttribute('aria-pressed', S.bfrom === +b.dataset.qfrom && !S.bto ? 'true' : 'false'); });
    if (onState) onState();
  }
  function changed() { paint(); }
  function setK(k, v) {
    if (k === 'city') {
      var i = S.city.indexOf(v); if (i >= 0) S.city.splice(i, 1); else S.city.push(v);
      if (S.country && SC[v] !== S.country) S.country = '';
    } else if (k === 'country') {
      S.country = v; if (v) S.city = S.city.filter(function (c) { return SC[c] === v; });
    } else if (k === 'cur') {
      if (v === S.cur) return;
      var r = (RATES[S.cur] || 1) / (RATES[v] || 1);
      if (S.bfrom) S.bfrom = nice(S.bfrom * r); if (S.bto) S.bto = nice(S.bto * r);
      S.cur = v;
    } else S[k] = v;
    changed();
  }
  function resetAll() { var cur = S.cur, sort = S.sort; S = S0(); S.cur = cur; S.sort = sort; changed(); }

  // поповеры полей
  var popOpen = null;
  function closePop(ret) {
    if (!popOpen) return false;
    var sf = popOpen; popOpen = null;
    sf.classList.remove('open'); $('.spop', sf).hidden = true;
    var b = $('.sf-b', sf); b.setAttribute('aria-expanded', 'false'); if (ret) b.focus();
    return true;
  }
  function openPop(sf) {
    closePop(); closeMM();
    popOpen = sf; sf.classList.add('open');
    var p = $('.spop', sf), b = $('.sf-b', sf); p.hidden = false; b.setAttribute('aria-expanded', 'true');
    p.style.left = ''; p.style.right = '';
    var r = p.getBoundingClientRect(), vw = document.documentElement.clientWidth;
    if (r.right > vw - 8) { p.style.left = 'auto'; p.style.right = '0'; }
    var f = $('[aria-checked="true"]', p) || $('input, .po, button', p);
    if (f) f.focus({ preventScroll: true });
    var pr = p.getBoundingClientRect();
    if (pr.bottom > window.innerHeight - 8 && zoom() === 1) window.scrollBy({ top: Math.min(pr.bottom - window.innerHeight + 16, pr.top - 120), behavior: 'smooth' });
  }
  $$('.sf').forEach(function (sf) {
    $('.sf-b', sf).addEventListener('click', function () { if (popOpen === sf) closePop(); else openPop(sf); });
    $('.spop', sf).addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); closePop(true); return; }
      if (e.key !== 'ArrowDown' && e.key !== 'ArrowUp') return;
      var l = $$('.po', this).filter(function (x) { return !x.hidden && !x.closest('[hidden]'); }); if (!l.length) return;
      e.preventDefault(); var i = l.indexOf(document.activeElement);
      (l[e.key === 'ArrowDown' ? Math.min(l.length - 1, i + 1) : Math.max(0, i - 1)] || l[0]).focus();
    });
  });
  document.addEventListener('mousedown', function (e) { if (popOpen && !popOpen.contains(e.target)) closePop(); });
  document.addEventListener('focusin', function (e) { if (popOpen && !popOpen.contains(e.target)) closePop(); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && popOpen && !topLayer()) closePop(true); });

  // клики по опциям, чипам, валюте, плиткам стран
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-k][data-v]');
    if (b && !b.closest('.chips[data-name]')) {
      var k = b.dataset.k, v = b.dataset.v;
      if (CLOSE_ON[k] || k === 'sort') { if (k !== 'city' && String(S[k] || '') === v && !b.closest('.spop')) { if (k === 'country' || k === 'sort') return; v = ''; } }
      setK(k, v);
      if (CLOSE_ON[k] && b.closest('.spop')) closePop(true);
      return;
    }
    var q = e.target.closest('[data-qto], [data-qfrom]');
    if (q) { if (q.dataset.qto) { S.bfrom = null; S.bto = +q.dataset.qto; } else { S.bfrom = +q.dataset.qfrom; S.bto = null; } changed(); return; }
    var r = e.target.closest('[data-reset]');
    if (r) { if (r.dataset.reset === 'city') { S.city = []; changed(); } else resetAll(); return; }
    if (e.target.closest('.sp-done')) { closePop(true); return; }
  });
  var bT = 0;
  document.addEventListener('input', function (e) {
    var i = e.target;
    if (i.matches('[data-b]')) {
      var v = intp(i.value), pos = i.value.length - i.selectionStart;
      i.value = v ? num(v) : ''; try { i.setSelectionRange(i.value.length - pos, i.value.length - pos); } catch (er) {}
      if (i.dataset.b === 'from') S.bfrom = v; else S.bto = v;
      clearTimeout(bT); bT = setTimeout(changed, 250);
    } else if (i.matches('[data-r]')) {
      var rr = i.closest('.rng'), lo = $('[data-r="from"]', rr), hi = $('[data-r="to"]', rr), M = bMax(S.cur), step = nice(M / 50) || 1;
      if (+lo.value > +hi.value - 2) { if (i === lo) lo.value = +hi.value - 2; else hi.value = +lo.value + 2; }
      S.bfrom = +lo.value > 0 ? Math.round(lo.value / 100 * M / step) * step || null : null;
      S.bto = +hi.value < 100 ? Math.round(hi.value / 100 * M / step) * step || null : null;
      changed();
    }
  });
  document.addEventListener('change', function (e) { if (e.target.matches('[data-b]')) { clearTimeout(bT); if (S.bfrom && S.bto && S.bfrom > S.bto) { var t = S.bfrom; S.bfrom = S.bto; S.bto = t; } changed(); } });

  // панель «Все фильтры» / шторка поиска
  var fp = $('#fpanel');
  $$('.js-fp-open').forEach(function (b) { b.addEventListener('click', function () { closePop(); openLayer(fp, b); }); });
  // поиск на главной → каталог с параметрами
  var sform = $('.js-search');
  function goCatalog() { location.href = 'nedvizhimost.html' + toQuery(S); }
  if (sform) sform.addEventListener('submit', function (e) { e.preventDefault(); goCatalog(); });
  if (fp) $('.fp-go', fp).addEventListener('click', function () { if (sform) goCatalog(); else { closeLayer(fp); scrollToRes(); } });

  /* ---------- каталог ---------- */
  var grid = $('.js-grid');
  function scrollToRes() { var r = $('.res'); if (!r) return; var top = r.getBoundingClientRect().top + scrollY - 100; scrollTo({ top: top, behavior: 'smooth' }); }
  if (grid) {
    var PER = MOB.matches ? 5 : 8, mapEl = $('.js-map'), q0 = new URLSearchParams(location.search);
    var view = q0.get('view') === 'map' ? 'map' : 'grid', page = 1, shown = 1, prevKey = '';
    var MAPT = $('#maps');
    var renderMap = function (l) {
      var by = {};
      l.forEach(function (p) { (by[p.c] = by[p.c] || []).push(p); });
      mapEl.innerHTML = Object.keys(OH.country).filter(function (c) { return by[c]; }).map(function (c) {
        var cities = by[c].map(function (p) { return p.city; }).filter(function (x, i, a) { return a.indexOf(x) === i; });
        var m = $('[data-m="' + 'island' + '"]', MAPT.content).innerHTML;
        return '<div class="cm">' + m + '<div class="cm-h"><b>' + OH.country[c] + ' · ' + cities.join(', ') + '</b><span class="pill ps">' + nproj(by[c].length) + '</span></div>' +
          '<div class="cm-l">' + by[c].map(function (p) { return '<a href="obekt-' + p.s + '.html"><i>' + ICON.pin.replace(/width="\d+" height="\d+"/, 'width="12" height="12"') + '</i>' + esc(p.n) + ' <small>' + price(p) + '</small></a>'; }).join('') + '</div>' +
          '<span class="map-note">Схема · точные адреса уточнить</span></div>';
      }).join('');
    };
    var achips = function () {
      var box = $('.js-achips'), h = [];
      var chip = function (t, k, v) { return '<button class="achip" type="button" data-rm="' + k + '"' + (v ? ' data-rv="' + esc(v) + '"' : '') + ' aria-label="Убрать фильтр: ' + esc(t) + '">' + esc(t) + '<i>' + ICON.x + '</i></button>'; };
      if (S.country) h.push(chip(OH.country[S.country], 'country'));
      S.city.forEach(function (c) { h.push(chip(c, 'city', c)); });
      if (S.bfrom || S.bto) h.push(chip(budgetText(S, ''), 'budget'));
      if (S.type) h.push(chip(TYPE_L[S.type], 'type'));
      if (S.cond) h.push(chip(COND_L[S.cond], 'cond'));
      box.hidden = !h.length;
      box.innerHTML = h.join('') + (h.length ? '<button class="a-reset" type="button" data-reset="all">Сбросить всё</button>' : '');
    };
    $('.js-achips').addEventListener('click', function (e) {
      var b = e.target.closest('.achip'); if (!b) return;
      var k = b.dataset.rm;
      if (k === 'city') S.city = S.city.filter(function (c) { return c !== b.dataset.rv; });
      else if (k === 'budget') { S.bfrom = S.bto = null; } else S[k] = '';
      changed();
      var nx = $('.js-achips .achip') || $('.js-achips .a-reset') || $('.res'); if (nx && nx.focus) nx.focus({ preventScroll: true });
    });
    var render = function () {
      var l = filtered(S), key = toQuery(S);
      if (key !== prevKey) { if (prevKey) { page = 1; shown = 1; } prevKey = key; }
      var pages = Math.max(1, Math.ceil(l.length / PER)); if (page > pages) page = pages;
      var from = (page - 1) * PER, to = Math.min(l.length, from + shown * PER);
      var list = l.slice(from, to).map(function (p) { return card(p); });
      if (page === 1 && l.length) list.splice(Math.min(MOB.matches ? 3 : 4, list.length), 0, $('#promo').innerHTML);
      grid.innerHTML = l.length ? list.join('') : $('#empty').innerHTML;
      var isMap = view === 'map';
      grid.hidden = isMap && l.length > 0; mapEl.hidden = !isMap || !l.length; if (isMap) renderMap(l);
      var more = $('.js-more'), rest = l.length - to;
      more.hidden = rest <= 0 || isMap;
      if (rest > 0) $('.js-more-t', more).textContent = MOB.matches ? 'Показать ещё' : 'Показать ещё ' + nproj(Math.min(PER, rest));
      $('.js-shown').textContent = !l.length ? '' : 'Показано ' + (from === 0 ? to : (from + 1) + '–' + to) + ' из ' + l.length;
      var pg = $('.js-pages'), h = '';
      if (pages > 1) for (var i = 1; i <= pages; i++) h += '<button type="button" data-p="' + i + '"' + (i >= page && i < page + shown ? ' aria-current="page"' : '') + ' aria-label="Страница ' + i + '">' + i + '</button>';
      pg.innerHTML = h;
      $('.js-pager').hidden = isMap || !l.length || (!h && more.hidden);
      $$('.js-sort').forEach(function (s) { if (s.value !== S.sort) s.value = S.sort; });
      $$('.js-view').forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.v === view ? 'true' : 'false'); });
      $$('.ctab').forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.v === S.country ? 'true' : 'false'); });
      achips(); syncFav(grid);
      history.replaceState(null, '', location.pathname + toQuery(S, { view: view === 'map' ? 'map' : '' }));
    };
    onState = render;
    $$('.js-sort').forEach(function (s) { s.addEventListener('change', function () { S.sort = s.value; changed(); }); });
    $$('.js-view').forEach(function (b) { b.addEventListener('click', function () { view = b.dataset.v; render(); }); });
    $('.js-more').addEventListener('click', function () { shown++; render(); });
    $('.js-pages').addEventListener('click', function (e) { var b = e.target.closest('button'); if (!b) return; page = +b.dataset.p; shown = 1; render(); scrollToRes(); });
    $('.js-show').addEventListener('click', scrollToRes);
    MOB.addEventListener && MOB.addEventListener('change', function () { PER = MOB.matches ? 5 : 8; render(); });
  }
  paint();

  /* ================= заявки: окно, формы, результат ================= */
  var mLead = $('#m-lead'), mRes = $('#m-res'), mPres = $('#m-pres');
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-lead]');
    if (b && mLead) {
      e.preventDefault(); closeMM(); if (mnav && mnav.classList.contains('open')) closeLayer(mnav);
      var g = b.dataset.goal || ({ live: 'live', invest: 'invest', residence: 'residence' })[S.goal] || '';
      $$('.chips[data-name="goal"] .chip', mLead).forEach(function (c, i, all) { c.setAttribute('aria-checked', (g ? c.dataset.v === g : i === 0) ? 'true' : 'false'); });
      openLayer(mLead, b, 'input[name="name"]'); return;
    }
    var pb = e.target.closest('[data-pres]');
    if (pb && mPres) { e.preventDefault(); openLayer(mPres, pb, 'input'); }
  });
  // радио-чипы и каналы в формах
  document.addEventListener('click', function (e) {
    var c = e.target.closest('.chips[data-name] .chip, .chans .chan'); if (!c) return;
    var g = c.parentNode; $$('[role="radio"]', g).forEach(function (x) { x.setAttribute('aria-checked', x === c ? 'true' : 'false'); });
  });
  // телефон: маска «151 234 56 78», код страны из списка; если ввели «+…», подбираем код
  function digits(v) { return String(v || '').replace(/\D/g, ''); }
  function fmtTel(d) { return [d.slice(0, 3), d.slice(3, 6), d.slice(6, 8), d.slice(8, 10), d.slice(10, 15)].filter(Boolean).join(' '); }
  document.addEventListener('input', function (e) {
    var i = e.target; if (!i.matches('.tel input')) return;
    var v = i.value, sel = $('.tel-c', i.closest('.tel'));
    if (/^\s*\+/.test(v) && sel) {
      // only codes the select actually offers, otherwise its value would turn empty
      var d = digits(v), code = ['375', '380', '998', '972', '90', '49', '44', '7'].filter(function (c) { return d.indexOf(c) === 0 && sel.querySelector('option[value="+' + c + '"]'); })[0];
      if (code) { sel.value = '+' + code; i.value = fmtTel(d.slice(code.length)); return; }
      return;
    }
    var end = i.selectionStart === v.length; i.value = fmtTel(digits(v)); if (!end) return;
  });
  function e164(f, nm) { var i = f.elements[nm || 'phone']; if (!i) return ''; var sel = $('.tel-c', f); return (sel ? sel.value : '+') + digits(i.value); }
  var GOAL_T = { live: 'для жизни', holiday: 'для отдыха', invest: 'для инвестиций' };
  var lastSend = null;
  function showRes(kind, o) {
    o = o || {};
    var ok = $('.mr-ok', mRes), er = $('.mr-err', mRes);
    ok.hidden = kind === 'err'; er.hidden = kind !== 'err';
    if (kind !== 'err') {
      var h = $('.mr-h', ok), p = $('.mr-p', ok), a = $('.mr-b a:not(.mr-tg)', ok), tg = $('.mr-tg', ok);
      a.hidden = kind === 'tg'; if (tg) tg.hidden = kind !== 'tg';
      if (kind === 'sent') { h.textContent = 'Заявка отправлена'; p.textContent = 'Менеджер напишет вам в WhatsApp в рабочее время. Если удобнее — напишите нам сами, ответим быстрее.'; a.href = wa('Здравствуйте! Я оставил(а) заявку на сайте EXEN Real Estate.'); a.lastChild.textContent = 'Открыть WhatsApp'; }
      else if (kind === 'tg') { h.textContent = 'Заявка готова'; p.textContent = (o.copied ? 'Мы скопировали текст заявки и открыли Telegram — вставьте его' : 'Мы открыли Telegram — напишите') + ' в чат @' + OH.tg + ', менеджер ответит в рабочее время.'; }
      else { h.textContent = 'Заявка готова'; p.textContent = 'Мы открыли WhatsApp с готовым сообщением — нажмите «Отправить», и менеджер ответит в рабочее время.'; a.href = o.url; a.lastChild.textContent = 'Открыть WhatsApp'; }
    }
    openLayer(mRes, o.from, kind === 'err' ? '.js-retry' : (kind === 'tg' ? '.mr-tg' : '.mr-b a'));
  }
  if (mRes) $('.js-retry', mRes).addEventListener('click', function () { closeLayer(mRes); if (lastSend) lastSend(); });
  function fieldErr(f, el, msg) { el.setAttribute('aria-invalid', 'true'); var er = $('.ferr', f); if (er) er.textContent = msg; el.focus(); }
  $$('.js-lead').forEach(function (f) {
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var kind = f.dataset.kind || 'lead', er = $('.ferr', f), nameI = f.elements.name, telI = f.elements.phone, conI = f.elements.contact;
      [nameI, telI, conI].forEach(function (i) { if (i) i.removeAttribute('aria-invalid'); }); if (er) er.textContent = '';
      var name = nameI ? nameI.value.trim() : '';
      if (nameI && !name) return fieldErr(f, nameI, 'Укажите, как к вам обращаться');
      if (telI && digits(telI.value).length < 6) return fieldErr(f, telI, 'Проверьте номер — не хватает цифр');
      var contact = conI ? conI.value.trim() : '';
      if (conI && !(digits(contact).length >= 7 || /^@?[A-Za-z0-9_]{4,32}$/.test(contact))) return fieldErr(f, conI, 'Укажите телефон с кодом страны или ник в Telegram');
      var phone = telI ? e164(f) : contact;
      var goalC = $('.chips[data-name="goal"] [aria-checked="true"]', f), goal = goalC ? goalC.dataset.v : '';
      var ctrC = $('.chips[data-name="country"] [aria-checked="true"]', f), ctr = ctrC && ctrC.dataset.v !== 'Пока не знаю' ? ctrC.dataset.v : '';
      var chC = $('.chans [aria-checked="true"]', f), chan = chC ? chC.dataset.v : 'whatsapp';
      var hi = 'Здравствуйте!' + (name ? ' Меня зовут ' + name + '.' : '');
      var text;
      if (kind === 'pres') text = hi + ' Хочу записаться на просмотр: ' + f.dataset.obj + '. ' + (telI ? 'Мой WhatsApp: ' : 'Мой контакт: ') + phone + '.';
      else text = hi + ' Хочу бесплатную консультацию по недвижимости в Мерсине' + (ctr ? ' — ' + ctr : '') + (GOAL_T[goal] ? ', ' + GOAL_T[goal] : '') + '. Мой телефон: ' + phone + '.' +
        (chan === 'call' ? ' Удобнее, если вы перезвоните.' : chan === 'telegram' ? ' Удобнее связаться в Telegram.' : '');
      var btn = $('[type="submit"]', f), from = f.closest('.mdl') ? null : btn;
      var send = function () {
        if (OH.demo) { // prototype has no backend: pretend the POST succeeded
          var dm = f.closest('.mdl'); if (dm) closeLayer(dm); f.reset(); toast('Заявка отправлена'); showRes('sent', { from: from }); return;
        }
        if (OH.leadUrl) { // POST /api/lead (+ Turnstile на стороне сервера)
          btn.classList.add('is-load'); btn.disabled = true;
          var utm = {}; new URLSearchParams(location.search).forEach(function (v, k) { if (/^utm_/.test(k)) utm[k] = v; });
          fetch(OH.leadUrl, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ name: name, phone: phone, goal: goal || undefined, channel: chan, project: f.dataset.obj || undefined, page: location.pathname, lang: 'ru', utm: utm }) })
            .then(function (r) { if (!r.ok) throw new Error(r.status); })
            .then(function () { btn.classList.remove('is-load'); btn.disabled = false; var m = f.closest('.mdl'); if (m) closeLayer(m); f.reset(); toast('Заявка отправлена'); showRes('sent', { from: from }); },
                  function () { btn.classList.remove('is-load'); btn.disabled = false; var m = f.closest('.mdl'); if (m) closeLayer(m); showRes('err', { from: from }); });
          return;
        }
        var m = f.closest('.mdl'); if (m) closeLayer(m);
        if (chan === 'telegram') {
          window.open('https://t.me/' + OH.tg, '_blank', 'noopener');
          var fin = function (ok) { showRes('tg', { from: from, copied: ok }); };
          try { if (navigator.clipboard) navigator.clipboard.writeText(text).then(function () { fin(true); }, function () { fin(false); }); else fin(false); } catch (er2) { fin(false); }
        } else { var u = wa(text); window.open(u, '_blank', 'noopener'); showRes('wa', { url: u, from: from }); }
      };
      try { var q0 = JSON.parse(localStorage.getItem('exen-demo-leads') || '[]'); q0.push({ name: name, contact: phone, source: kind === 'pres' ? 'запись на просмотр' : 'консультация', object: f.dataset.obj || '', note: (GOAL_T[goal] ? 'Цель: ' + GOAL_T[goal] : '') + (ctr ? (GOAL_T[goal] ? ', ' : '') + ctr : ''), page: location.pathname, lang: 'ru', at: new Date().toISOString() }); localStorage.setItem('exen-demo-leads', JSON.stringify(q0)); } catch (e0) {}
      lastSend = send; send();
    });
  });
  $$('.js-lead input').forEach(function (i) { i.addEventListener('input', function () { if (i.getAttribute('aria-invalid')) { i.removeAttribute('aria-invalid'); var er = $('.ferr', i.form); if (er) er.textContent = ''; } }); });

  /* ---------- страница проекта: галерея на весь экран, поделиться ---------- */
  var gal = $('.js-gal'), lb = $('#lb');
  if (gal && lb) {
    var imgs = JSON.parse(gal.dataset.imgs), alts = JSON.parse(gal.dataset.alts), cur = 0, lbImg = $('.lb-f img', lb), th = $$('.lb-th button', lb);
    var showI = function (i) {
      cur = (i + imgs.length) % imgs.length;
      var n = lbImg.cloneNode(); n.src = imgs[cur]; n.alt = alts[cur]; lbImg.parentNode.replaceChild(n, lbImg); lbImg = n;
      $('.lb-c', lb).textContent = (cur + 1) + ' / ' + imgs.length;
      th.forEach(function (b, j) { b.setAttribute('aria-current', j === cur ? 'true' : 'false'); });
      if (th[cur]) th[cur].scrollIntoView({ block: 'nearest', inline: 'center' });
    };
    gal.addEventListener('click', function (e) { var b = e.target.closest('button[data-i]'); if (!b) return; showI(+b.dataset.i); openLayer(lb, b, '.nx'); });
    $('.x', lb).addEventListener('click', function () { closeLayer(lb); });
    $('.pv', lb).addEventListener('click', function () { showI(cur - 1); });
    $('.nx', lb).addEventListener('click', function () { showI(cur + 1); });
    th.forEach(function (b) { b.addEventListener('click', function () { showI(+b.dataset.t); }); });
    document.addEventListener('keydown', function (e) { if (topLayer() !== lb) return; if (e.key === 'ArrowLeft') showI(cur - 1); if (e.key === 'ArrowRight') showI(cur + 1); });
    var sx = null;
    lb.addEventListener('touchstart', function (e) { sx = e.touches[0].clientX; }, { passive: true });
    lb.addEventListener('touchend', function (e) { if (sx === null) return; var dx = e.changedTouches[0].clientX - sx; if (Math.abs(dx) > 40) showI(cur + (dx < 0 ? 1 : -1)); sx = null; });
  }
  document.addEventListener('click', function (e) {
    if (!e.target.closest('.js-share')) return;
    var d = { title: document.title, url: location.href.split('#')[0] };
    if (navigator.share && !FINE.matches) { navigator.share(d).catch(function () {}); return; }
    var done = function () { toast('Ссылка скопирована', 'share'); };
    if (navigator.clipboard) navigator.clipboard.writeText(d.url).then(done, done); else done();
  });

  /* ---------- cookies и плавающий WhatsApp ---------- */
  var ck = $('.ck');
  if (ck && !store('oh-ck')) { ck.hidden = false; document.documentElement.classList.add('ck-on'); }
  if (ck) ck.addEventListener('click', function (e) {
    var b = e.target.closest('[data-ck]'); if (!b) return;
    store('oh-ck', b.dataset.ck); window.OH_CONSENT = b.dataset.ck; // аналитику подключать только при 'all'
    ck.hidden = true; document.documentElement.classList.remove('ck-on');
  });
  var fab = $('.fab-wa');
  if (fab) {
    var hideZ = 0, zones = $$('.sec-band, .ftr');
    var paintFab = function () { var on = window.scrollY > window.innerHeight * 0.85 && hideZ === 0; fab.classList.toggle('on', on); fab.tabIndex = on ? 0 : -1; };
    if ('IntersectionObserver' in window) {
      var io = new IntersectionObserver(function (es) { es.forEach(function (x) { x.target._in = x.isIntersecting; }); hideZ = zones.filter(function (z) { return z._in; }).length; paintFab(); }, { rootMargin: '0px 0px -15% 0px' });
      zones.forEach(function (z) { io.observe(z); });
    }
    window.addEventListener('scroll', paintFab, { passive: true }); paintFab();
  }

  /* ---------- выпадающие списки: своё меню вместо системного ---------- */
  (function () {
    var desc = Object.getOwnPropertyDescriptor(HTMLSelectElement.prototype, 'value');
    var CHECK = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>';
    var openDD = null, n = 0;
    function labelOf(sel) { var l = sel.id && document.querySelector('label[for="' + sel.id + '"]'); return l ? l.textContent.trim().replace(/:$/, '') : (sel.getAttribute('aria-label') || ''); }
    function curText(sel) { var o = sel.options[sel.selectedIndex]; return o ? o.textContent : ''; }
    function list(sel) {
      var out = [];
      Array.prototype.forEach.call(sel.children, function (ch) {
        if (ch.tagName === 'OPTGROUP') {
          var os = Array.prototype.filter.call(ch.children, function (o) { return !o.hidden; }); if (!os.length) return;
          out.push({ g: ch.label }); os.forEach(function (o) { out.push({ o: o, sub: true }); });
        } else if (!ch.hidden) out.push({ o: ch });
      });
      return out;
    }
    function refresh(d) { d.btn.setAttribute('aria-label', (d.label ? d.label + ': ' : '') + curText(d.sel)); }
    function close(ret) {
      if (!openDD) return; var d = openDD; openDD = null; d.down = false;
      d.pop.classList.remove('open'); d.btn.setAttribute('aria-expanded', 'false'); d.wrap.classList.remove('dd-open');
      setTimeout(function () { if (!d.pop.classList.contains('open') && d.pop.parentNode) d.pop.parentNode.removeChild(d.pop); }, 180);
      if (ret) d.btn.focus();
    }
    function place(d) {
      var z = zoom();
      var r0 = d.wrap.getBoundingClientRect(), r = { left: r0.left / z, top: r0.top / z, bottom: r0.bottom / z, width: r0.width / z };
      var vh = window.innerHeight / z, vw = document.documentElement.clientWidth / z, pop = d.pop;
      var w = Math.min(Math.max(r.width, d.min || 240), vw - 16); pop.style.width = w + 'px';
      pop.style.left = Math.max(8, Math.min(r.left, vw - w - 8)) + 'px';
      var below = vh - r.bottom - 14, above = r.top - 14, need = Math.min(pop.scrollHeight, 340);
      var up = below < need && above > below;
      pop.style.maxHeight = Math.max(150, Math.min(340, up ? above : below)) + 'px';
      pop.classList.toggle('up', up);
      if (up) { pop.style.top = 'auto'; pop.style.bottom = (vh - r.top + 6) + 'px'; } else { pop.style.bottom = 'auto'; pop.style.top = (r.bottom + 6) + 'px'; }
    }
    function opts(d) { return $$('.dd-o', d.pop); }
    function open(d) {
      close(false);
      var sel = d.sel, pop = d.pop, cur = desc.get.call(sel), act = null, first = null;
      pop.innerHTML = '';
      list(sel).forEach(function (it, i) {
        if (it.g) { var h = document.createElement('div'); h.className = 'dd-g'; h.setAttribute('role', 'presentation'); h.textContent = it.g; pop.appendChild(h); return; }
        var o = it.o, b = document.createElement('div'), parts = o.textContent.split(' · ');
        b.className = 'dd-o' + (it.sub ? ' sub' : ''); b.setAttribute('role', 'option'); b.id = d.id + '-' + i; b.tabIndex = -1; b.dataset.v = o.value;
        b.innerHTML = '<span>' + esc(parts[0]) + '</span>' + (parts.length > 1 ? '<small>' + esc(parts.slice(1).join(' · ')) + '</small>' : '') + CHECK;
        b.setAttribute('aria-selected', o.value === cur ? 'true' : 'false');
        if (o.value === cur) act = b; if (!first) first = b;
        pop.appendChild(b);
      });
      (sel.closest('.mdl, .fp') || document.body).appendChild(pop); openDD = d;
      d.btn.setAttribute('aria-expanded', 'true'); d.wrap.classList.add('dd-open');
      place(d);
      requestAnimationFrame(function () { pop.classList.add('open'); });
      var f = act || first; if (f) { f.focus({ preventScroll: true }); if (f.offsetTop + f.offsetHeight > pop.clientHeight) pop.scrollTop = f.offsetTop - pop.clientHeight / 2; }
    }
    function pick(d, v) {
      if (desc.get.call(d.sel) !== v) { d.sel.value = v; d.sel.dispatchEvent(new Event('change', { bubbles: true })); }
      close(true);
    }
    $$('select').forEach(function (sel) {
      var wrap = sel.closest('.fld, .sort-s, .sortm, .tel') || sel.parentNode, d = { sel: sel, wrap: wrap, id: 'dd' + (++n), label: labelOf(sel), min: sel.classList.contains('tel-c') ? 120 : 240 };
      if (sel.classList.contains('tel-c')) d.wrap = wrap = sel;
      var host = sel.classList.contains('tel-c') ? sel.parentNode : wrap;
      if (getComputedStyle(host).position === 'static') host.style.position = 'relative';
      var btn = document.createElement('button'); btn.type = 'button'; btn.className = 'dd-btn';
      btn.setAttribute('aria-haspopup', 'listbox'); btn.setAttribute('aria-expanded', 'false'); btn.setAttribute('aria-controls', d.id);
      host.appendChild(btn); d.btn = btn;
      var pop = document.createElement('div'); pop.className = 'dd-pop'; pop.id = d.id; pop.setAttribute('role', 'listbox'); if (d.label) pop.setAttribute('aria-label', d.label); d.pop = pop;
      sel.tabIndex = -1; sel.setAttribute('aria-hidden', 'true'); sel.classList.add('dd-on');
      Object.defineProperty(sel, 'value', { configurable: true, get: function () { return desc.get.call(this); }, set: function (v) { desc.set.call(this, v); refresh(d); } });
      sel.addEventListener('change', function () { refresh(d); });
      refresh(d);
      btn.addEventListener('click', function () { if (openDD === d) close(true); else open(d); });
      btn.addEventListener('keydown', function (e) { if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); open(d); } });
      pop.addEventListener('click', function (e) { var o = e.target.closest('.dd-o'); if (o) pick(d, o.dataset.v); });
      pop.addEventListener('keydown', function (e) {
        var l = opts(d), i = l.indexOf(document.activeElement);
        if (e.key === 'ArrowDown') { e.preventDefault(); (l[Math.min(l.length - 1, i + 1)] || l[0]).focus(); }
        else if (e.key === 'ArrowUp') { e.preventDefault(); (l[Math.max(0, i - 1)] || l[0]).focus(); }
        else if (e.key === 'Home') { e.preventDefault(); l[0].focus(); }
        else if (e.key === 'End') { e.preventDefault(); l[l.length - 1].focus(); }
        else if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); if (i >= 0) pick(d, l[i].dataset.v); }
        else if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); close(true); }
        else if (e.key === 'Tab') { close(false); d.btn.focus(); }
      });
    });
    document.addEventListener('mousedown', function (e) { if (openDD && !openDD.pop.contains(e.target) && !openDD.wrap.contains(e.target) && e.target !== openDD.btn) close(false); });
    document.addEventListener('touchstart', function (e) { if (openDD && !openDD.pop.contains(e.target) && !openDD.wrap.contains(e.target) && e.target !== openDD.btn) close(false); }, { passive: true });
    window.addEventListener('scroll', function (e) { if (openDD && e.target !== openDD.pop) place(openDD); }, true);
    window.addEventListener('resize', function () { close(false); });
  })();
})();

/* RU/EN: та же страница с фильтрами (?…) и #якорем */
document.addEventListener('click', function (e) {
  var a = e.target.closest && e.target.closest('a[data-lang]');
  if (!a || e.ctrlKey || e.metaKey || e.shiftKey) return;
  e.preventDefault();
  location.href = a.getAttribute('href') + location.search + location.hash;
});

/* «Команда»: фильтр по офису, контакты по нажатию на телефоне */
(function () {
  var box = document.querySelector('.js-tmf'); if (!box) return;
  var cards = [].slice.call(document.querySelectorAll('.tm[data-off]')), empty = document.querySelector('.tm-empty');
  box.addEventListener('click', function (e) {
    var b = e.target.closest('button[data-off]'); if (!b) return;
    [].forEach.call(box.querySelectorAll('button'), function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
    var o = b.getAttribute('data-off'), n = 0;
    cards.forEach(function (c) { var ok = !o || c.getAttribute('data-off') === o; c.hidden = !ok; if (ok) n++; });
    if (empty) empty.hidden = n > 0;
  });
  cards.forEach(function (c) { c.addEventListener('click', function (e) { if (e.target.closest('a')) return; cards.forEach(function (x) { if (x !== c) x.classList.remove('on'); }); c.classList.toggle('on'); }); });
})();
