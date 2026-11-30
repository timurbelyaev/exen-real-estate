/* Selection quiz: five questions with a live match counter, then the matching listings and a pre-filled WhatsApp message.
   Renders into every [data-quiz-root] (inline on the home page and inside the dialog).
   There is no backend yet: the request is handed to WhatsApp with a pre-filled message. */
(function () {
  'use strict';
  var DATA = window.EXEN || { cfg: { wa: '' }, lots: [] };
  var LOTS = DATA.lots;
  var NB = ' ';
  var KEY = 'exen-quiz-v3';

  function $(s, r) { return (r || document).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function num(n) { return String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, NB); }
  function eur(n) { return num(n) + NB + '€'; }
  function plural(n, a, b, c) { var x = n % 10, y = n % 100; return x === 1 && y !== 11 ? a : (x >= 2 && x <= 4 && (y < 12 || y > 14) ? b : c); }
  function svg(d, sw) { return '<svg class="icon" viewBox="0 0 24 24" aria-hidden="true"' + (sw ? ' style="stroke-width:' + sw + '"' : '') + '>' + d + '</svg>'; }
  var I = {
    arr: svg('<path d="M5 12h14M13 6l6 6-6 6"/>'),
    back: svg('<path d="M19 12H5M11 6l-6 6 6 6"/>'),
    check: svg('<path d="M5 12.5l4.5 4.5L19 7.5"/>', 2.2),
    wa: svg('<path d="M4 20l1.3-3.9A8 8 0 1 1 8 19.1L4 20z"/><path d="M9.2 8.8c0 3.3 2.7 6 6 6l.9-1.6-2-.9-.9.8a3.6 3.6 0 0 1-2.3-2.3l.8-.9-.9-2-1.6.9z"/>'),
    tg: svg('<path d="M21 4 3 11.4l6.4 2.3L12 20.5l3.2-4.3L19.6 19 21 4z"/><path d="M9.4 13.7 21 4"/>'),
    call: svg('<path d="M5 4h3l2 5-2.5 1.5a11 11 0 0 0 6 6L15 14l5 2v3a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>')
  };

  var STEPS = [
    { id: 'goal', q: 'Для чего покупаете квартиру?', opts: [
      { v: 'live', t: 'Переезжаю жить', d: 'круглый год, важны газ, школы, магазины' },
      { v: 'holiday', t: 'Отдыхать летом', d: 'поближе к морю, бассейн на территории' },
      { v: 'rent', t: 'Сдавать в аренду', d: 'покажем, где лучше спрос' },
      { v: 'vnzh', t: 'Нужен ВНЖ', d: 'квартира от 200 000 $ по оценке' }] },
    { id: 'budget', q: 'Какой бюджет рассматриваете?', hint: 'Полная цена квартиры, не первый взнос.', opts: [
      { v: '0-50000', t: 'До 50 000 €', d: '1+1 в Томюке и Лимонлу' },
      { v: '50000-80000', t: '50 000 – 80 000 €', d: '1+1 и 2+1 в Тедже, новостройки' },
      { v: '80000-150000', t: '80 000 – 150 000 €', d: '2+1 у моря, комплексы с бассейном' },
      { v: '150000-', t: 'Больше 150 000 €', d: 'первая линия, дуплексы, от 200 000 $ можно на ВНЖ' }] },
    { id: 'pay', q: 'Как планируете платить?', opts: [
      { v: 'cash', t: 'Всей суммой сразу', d: 'подойдут готовые квартиры, можно торговаться' },
      { v: 'inst', t: 'В рассрочку от застройщика', d: 'взнос от 15 000 €, остальное частями до 36 месяцев' },
      { v: 'unsure', t: 'Пока не решил', d: 'покажем оба варианта и сравним итоговую цену' }] },
    { id: 'rooms', q: 'Сколько нужно спален?', hint: '«1+1» значит одна спальня и гостиная с кухней.', opts: [
      { v: '1', t: '1+1', d: '45–55 м²' },
      { v: '2', t: '2+1', d: '60–90 м²' },
      { v: '3', t: '3+1 и больше', d: 'от 110 м²' },
      { v: 'any', t: 'Не важно', d: 'смотрим по бюджету' }] },
    { id: 'want', q: 'Что для вас важно?', multi: true, opts: [
      { v: 'sea', t: 'До моря пешком, до 300 м' },
      { v: 'ready', t: 'Дом уже сдан, можно въезжать' },
      { v: 'pool', t: 'Бассейн и закрытая территория' },
      { v: 'quiet', t: 'Тихо, без шумной набережной' },
      { v: 'view', t: 'Вид на море из окна' },
      { v: 'city', t: 'Ближе к центру Мерсина' }] }
  ];
  // Timing does not change the picks, so it is an optional detail on the send step, not a question.
  var WHEN = { id: 'when', q: 'Когда хотите купить?', opts: [
    { v: 'month', t: 'В ближайший месяц' },
    { v: 'q', t: 'Через 1–3 месяца' },
    { v: 'half', t: 'Через полгода и позже' },
    { v: 'look', t: 'Пока изучаю рынок' }] };
  var ALL_Q = STEPS.concat([WHEN]);
  var LABEL = {};
  ALL_Q.forEach(function (s) { LABEL[s.id] = {}; s.opts.forEach(function (o) { LABEL[s.id][o.v] = o.t; }); });

  function load() { try { var s = JSON.parse(localStorage.getItem(KEY) || 'null'); if (s && s.a) return s; } catch (e) { /* storage blocked */ } return { i: 0, a: {} }; }
  function save(s) { try { localStorage.setItem(KEY, JSON.stringify(s)); } catch (e) { /* storage blocked */ } }
  function unfinished(s) { return typeof s.i === 'number' && s.i > 0 && s.i < STEPS.length; }
  function budget(a) { var b = String(a.budget || '0-').split('-'); return { lo: +b[0] || 0, hi: b[1] ? +b[1] : Infinity }; }
  function inBudget(p, b) { return p.eur >= b.lo * 0.85 && p.eur <= b.hi * 1.1; }

  // Hard conditions behind the live counter: a listing either can satisfy the answers so far or it cannot.
  function fits(p, a) {
    if (a.budget && !inBudget(p, budget(a))) return false;
    if (a.rooms && a.rooms !== 'any') { var r = +a.rooms; if (!(p.beds === r || (r >= 3 && p.beds >= 3))) return false; }
    if (a.pay === 'inst' && p.st !== 'build') return false;
    if ((a.want || []).indexOf('ready') >= 0 && p.st !== 'ready') return false;
    if (a.goal === 'vnzh' && p.usd < 200000) return false;
    return true;
  }
  function fitCount(a) { return LOTS.filter(function (p) { return fits(p, a); }).length; }

  // Score every listing against the answers; budget dominates, the rest nudges the order.
  function match(a) {
    var b = budget(a), w = a.want || [];
    var list = LOTS.map(function (p) {
      var s = 0, inB = inBudget(p, b);
      if (inB) s += 6; else s -= Math.min(6, Math.abs(p.eur - (p.eur < b.lo ? b.lo : b.hi)) / 15000);
      if (a.rooms && a.rooms !== 'any') { var want = +a.rooms; s += (p.beds === want || (want >= 3 && p.beds >= 3)) ? 3 : -1; }
      if (a.pay === 'inst') s += p.st === 'build' ? 4 : -2;
      if (a.pay === 'cash') s += p.st === 'ready' ? 1 : -2;
      if (w.indexOf('ready') >= 0) s += p.st === 'ready' ? 2 : -4;
      if (w.indexOf('sea') >= 0 && p.sea <= 300) s += 2;
      if (w.indexOf('view') >= 0 && /вид/i.test(p.t)) s += 1;
      if (w.indexOf('quiet') >= 0 && /^(limonlu|ayash|tomuk)$/.test(p.d)) s += 1;
      if (w.indexOf('city') >= 0 && /^(davultepe|tece)$/.test(p.d)) s += 1;
      if (a.goal === 'vnzh') s += p.usd >= 200000 ? 3 : -2;
      if (a.goal === 'rent' && p.beds === 1) s += 1;
      if (a.goal === 'holiday' && p.sea <= 200) s += 1;
      return { p: p, s: s, inB: inB };
    }).sort(function (x, y) { return y.s - x.s || x.p.eur - y.p.eur; });
    var exact = list.filter(function (x) { return x.inB && x.s > 4; });
    return { exact: exact.length, top: list.slice(0, Math.max(3, Math.min(4, exact.length))).map(function (x) { return x.p; }) };
  }

  function summary(a) {
    return ALL_Q.map(function (s) {
      var v = a[s.id]; if (v === undefined || v === null || (Array.isArray(v) && !v.length)) return '';
      var t = Array.isArray(v) ? v.map(function (x) { return LABEL[s.id][x]; }).join(', ') : LABEL[s.id][v];
      return '• ' + s.q.replace('?', '') + ': ' + t;
    }).filter(Boolean).join('\n');
  }
  function waHref(text) { return 'https://wa.me/' + DATA.cfg.wa + '?text=' + encodeURIComponent(text); }

  function Quiz(root) {
    this.root = root; this.busy = false;
    root.addEventListener('click', this.onClick.bind(this));
    this.reload();
  }
  Quiz.prototype.reload = function () { this.st = load(); this.resume = unfinished(this.st); this.render(); };
  Quiz.prototype.go = function (i) { this.st.i = i; this.resume = false; save(this.st); this.render(true); sync(this); };
  Quiz.prototype.head = function (n, label) {
    var pct = Math.round((n - 1) / STEPS.length * 100);
    return '<div class="q-head"><span class="q-n">' + label + '</span><span class="q-bar" aria-hidden="true"><i style="width:' + pct + '%"></i></span></div>';
  };
  Quiz.prototype.countLine = function () {
    var n = fitCount(this.st.a);
    if (!n) return 'Точных совпадений нет, покажем ближайшие';
    return (n === 1 ? 'Подходит' : 'Подходят') + ' <b class="num">' + n + ' из ' + LOTS.length + '</b>';
  };
  Quiz.prototype.updateCount = function () { var c = $('.q-count', this.root); if (c) c.innerHTML = this.countLine(); };
  Quiz.prototype.render = function (focus) {
    var st = this.st, html;
    if (st.i === 'done' || st.i >= STEPS.length) html = this.doneView();
    else html = this.stepView(STEPS[st.i], st.i);
    this.root.innerHTML = html;
    if (focus) { var h = $('.q-q', this.root); if (h) { h.setAttribute('tabindex', '-1'); h.focus({ preventScroll: true }); } }
  };
  Quiz.prototype.stepView = function (s, i) {
    var a = this.st.a[s.id], multi = !!s.multi;
    var opts = s.opts.map(function (o) {
      var on = multi ? (a || []).indexOf(o.v) >= 0 : a === o.v;
      return '<button type="button" class="q-o" role="' + (multi ? 'checkbox' : 'radio') + '" aria-checked="' + on + '" data-v="' + o.v + '">' +
        (multi ? '<i class="q-box">' + I.check + '</i>' : '<i class="q-dot"></i>') +
        '<span class="q-txt"><span class="q-ot">' + esc(o.t) + '</span>' + (o.d ? '<span class="q-od">' + esc(o.d) + '</span>' : '') + '</span></button>';
    }).join('');
    var next = multi ? '<button type="button" class="btn btn--ink" data-next>' + ((a || []).length ? 'Дальше' : 'Дальше без выбора') + I.arr + '</button>'
      : (a ? '<button type="button" class="btn btn--line" data-next>Дальше' + I.arr + '</button>' : '');
    var resume = this.resume ? '<div class="q-resume"><span>Вы остановились на вопросе ' + (i + 1) + '</span>' +
      '<span class="q-resume__acts"><button type="button" class="q-link" data-resume>Продолжить</button><span aria-hidden="true">·</span>' +
      '<button type="button" class="q-link" data-restart>Начать заново</button></span></div>' : '';
    return resume + this.head(i + 1, 'Вопрос ' + (i + 1) + ' из ' + STEPS.length) +
      '<h3 class="q-q">' + esc(s.q) + '</h3>' +
      '<p class="q-how">' + (multi ? 'Можно выбрать несколько' : 'Выберите один вариант') + (s.hint ? '. ' + esc(s.hint) : '') + '</p>' +
      '<div class="q-opts" role="' + (multi ? 'group' : 'radiogroup') + '" aria-label="' + esc(s.q) + '">' + opts + '</div>' +
      '<div class="q-nav">' + (i > 0 ? '<button type="button" class="q-back" data-back>' + I.back + 'Назад</button>' : '<span class="q-time">' + STEPS.length + ' вопросов, около минуты</span>') + next + '</div>' +
      '<p class="q-count" aria-live="polite">' + this.countLine() + '</p>';
  };
  // The answers reach the manager through WhatsApp, which already carries the visitor's number,
  // so the picks are shown right away instead of being locked behind a contact form.
  Quiz.prototype.message = function (m) {
    return 'Здравствуйте! Прошёл подбор на сайте EXEN.\n' + summary(this.st.a) +
      '\nПодошли объекты: ' + m.top.map(function (p) { return p.code + ' (' + eur(p.eur) + ')'; }).join(', ') +
      '\nПришлите, пожалуйста, видео и расчёт расходов.';
  };
  Quiz.prototype.note = function (m) {
    var a = this.st.a, hi = String(a.budget || '').split('-')[1];
    if (a.goal === 'vnzh' && hi && +hi < 180000) return 'Для ВНЖ квартира должна стоить от 200 000 $. В вашем бюджете таких нет, показываем ближайшие.';
    if (!m.exact) return 'Точных совпадений нет, показываем самые близкие. Менеджер пришлёт и проекты, которых нет на сайте.';
    return '';
  };
  Quiz.prototype.doneView = function () {
    var a = this.st.a, m = match(a), n = m.top.length, note = this.note(m);
    var cards = m.top.map(function (p) {
      return '<a class="q-card" href="' + p.href + '"><img src="img/' + p.img + '" alt="" loading="lazy" decoding="async" width="800" height="600">' +
        '<span class="q-cb"><b>' + esc(p.t) + '</b><span>' + esc(p.dn) + ', ' + p.sea + NB + 'м до моря</span><em class="num">' + eur(p.eur) + '</em></span></a>';
    }).join('');
    var when = WHEN.opts.map(function (o) {
      return '<button type="button" class="chip" data-when="' + o.v + '" aria-pressed="' + (a.when === o.v) + '">' + esc(o.t) + '</button>';
    }).join('');
    return '<div class="q-head"><span class="q-n q-ok">' + I.check + 'Подборка готова</span></div>' +
      '<h3 class="q-q" tabindex="-1">' + (m.exact ? 'Подходят ' + n + ' ' + plural(n, 'квартира', 'квартиры', 'квартир') : 'Ближайшие варианты: ' + n) + '</h3>' +
      (note ? '<p class="q-hint">' + esc(note) + '</p>' : '') +
      '<div class="q-cards">' + cards + '</div>' +
      '<div class="q-send"><p>Отправьте подборку менеджеру: пришлёт видео с объектов и расчёт расходов. Текст сообщения уже готов.</p>' +
      '<div class="q-when" role="group" aria-label="' + WHEN.q + '"><span class="q-when__h">' + WHEN.q + ' <small>необязательно</small></span>' +
      '<div class="q-chips">' + when + '</div></div>' +
      '<a class="btn btn--wa btn--block" href="' + waHref(this.message(m)) + '" target="_blank" rel="noopener" data-sent>' + I.wa + 'Отправить в WhatsApp</a>' +
      '<a class="btn btn--line btn--block" href="tel:+' + DATA.cfg.wa + '">' + I.call + 'Позвонить</a></div>' +
      '<div class="q-nav"><button type="button" class="q-back" data-back>' + I.back + 'Изменить ответы</button><a class="btn btn--line" href="catalog.html">Весь каталог' + I.arr + '</a></div>';
  };
  Quiz.prototype.onClick = function (e) {
    var t = e.target, st = this.st, self = this;
    if (t.closest('[data-resume]')) { this.resume = false; this.render(true); return; }
    if (t.closest('[data-back]')) { this.go(typeof st.i === 'number' && st.i < STEPS.length ? Math.max(0, st.i - 1) : STEPS.length - 1); return; }
    if (t.closest('[data-restart]')) { this.st = { i: 0, a: {} }; this.resume = false; save(this.st); this.render(true); sync(this); return; }
    if (t.closest('[data-next]')) { var s0 = STEPS[st.i]; if (s0.multi && !st.a[s0.id]) st.a[s0.id] = []; this.go(st.i + 1); return; }
    var w = t.closest('[data-when]');
    if (w) {
      st.a.when = st.a.when === w.dataset.when ? null : w.dataset.when; save(st);
      $$('[data-when]', this.root).forEach(function (x) { x.setAttribute('aria-pressed', String(x.dataset.when === st.a.when)); });
      $('[data-sent]', this.root).href = waHref(this.message(match(st.a)));
      return;
    }
    var o = t.closest('.q-o'); if (!o || typeof st.i !== 'number') return;
    var s = STEPS[st.i];
    this.resume = false;
    if (s.multi) {
      var arr = st.a[s.id] || [], k = arr.indexOf(o.dataset.v);
      if (k >= 0) arr.splice(k, 1); else arr.push(o.dataset.v);
      st.a[s.id] = arr; save(st);
      o.setAttribute('aria-checked', k < 0 ? 'true' : 'false');
      var nb = $('[data-next]', this.root); if (nb) nb.firstChild.textContent = arr.length ? 'Дальше' : 'Дальше без выбора';
      this.updateCount();
      return;
    }
    st.a[s.id] = o.dataset.v; save(st);
    $$('.q-o', this.root).forEach(function (x) { x.setAttribute('aria-checked', x === o ? 'true' : 'false'); });
    this.updateCount();
    // short pause so the tap and the new count register before the next question replaces them
    if (!this.busy) { this.busy = true; setTimeout(function () { self.busy = false; self.go(st.i + 1); }, 250); }
  };
  var all = $$('[data-quiz-root]').map(function (r) { return new Quiz(r); });
  function sync(src) { all.forEach(function (q) { if (q !== src) q.reload(); }); }

  // Dialog: opened from any [data-quiz] button on the page.
  var dlg = $('#quiz-dialog');
  var inline = $('#quiz');
  var lastFocus = null;
  var fromHistory = false;
  function openQuiz(e) {
    // On the home page, scroll to the inline quiz on wide screens instead of stacking a dialog over it,
    // unless the button asks for the dialog (the hero button, far above the inline quiz).
    var src = e.target.closest ? e.target.closest('[data-quiz]') : null;
    var wantsDialog = src && src.getAttribute('data-quiz') === 'dialog';
    if (inline && !wantsDialog && window.matchMedia('(min-width: 980px)').matches && !e.target.closest('.dock')) {
      inline.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' });
      return;
    }
    if (!dlg || typeof dlg.showModal !== 'function') { location.href = 'index.html#quiz'; return; }
    lastFocus = document.activeElement;
    all.forEach(function (q) { q.reload(); });
    dlg.showModal();
    try { history.pushState({ exenQuiz: 1 }, ''); } catch (e1) { /* sandboxed */ }
    document.documentElement.classList.add('is-locked');
    var h = $('.q-q', dlg); if (h) { h.setAttribute('tabindex', '-1'); h.focus(); }
  }
  function closeQuiz() { if (dlg && dlg.open) dlg.close(); }
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-quiz]'); if (b) { e.preventDefault(); openQuiz(e); return; }
    if (e.target.closest('[data-quiz-close]')) closeQuiz();
    if (dlg && e.target === dlg) closeQuiz();
  });
  window.addEventListener('popstate', function () { if (dlg && dlg.open) { fromHistory = true; dlg.close(); } });
  if (dlg) dlg.addEventListener('close', function () {
    if (!fromHistory && history.state && history.state.exenQuiz) history.back();
    fromHistory = false;
    document.documentElement.classList.remove('is-locked');
    all.forEach(function (q) { q.reload(); });
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  });
  if (location.hash === '#quiz-open') openQuiz({ target: document.body });
})();
