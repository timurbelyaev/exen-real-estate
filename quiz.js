/* Selection quiz: six questions, a blurred preview of matches, contact step, unlocked picks.
   Renders into every [data-quiz-root] (inline on the home page and inside the dialog).
   There is no backend yet: the request is handed to WhatsApp with a pre-filled message. */
(function () {
  'use strict';
  var DATA = window.EXEN || { cfg: { wa: '' }, lots: [] };
  var LOTS = DATA.lots;
  var NB = ' ';
  var KEY = 'exen-quiz-v2';
  var LEADS = 'exen-leads';

  function $(s, r) { return (r || document).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function num(n) { return String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, NB); }
  function eur(n) { return num(n) + NB + '€'; }
  function plural(n, a, b, c) { var x = n % 10, y = n % 100; return x === 1 && y !== 11 ? a : (x >= 2 && x <= 4 && (y < 12 || y > 14) ? b : c); }
  function digits(v) { return String(v || '').replace(/\D/g, ''); }
  function svg(d, sw) { return '<svg class="icon" viewBox="0 0 24 24" aria-hidden="true"' + (sw ? ' style="stroke-width:' + sw + '"' : '') + '>' + d + '</svg>'; }
  var I = {
    arr: svg('<path d="M5 12h14M13 6l6 6-6 6"/>'),
    back: svg('<path d="M19 12H5M11 6l-6 6 6 6"/>'),
    check: svg('<path d="M5 12.5l4.5 4.5L19 7.5"/>', 2.2),
    lock: svg('<rect x="5" y="10.5" width="14" height="10" rx="2.5"/><path d="M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5"/>'),
    wa: svg('<path d="M4 20l1.3-3.9A8 8 0 1 1 8 19.1L4 20z"/><path d="M9.2 8.8c0 3.3 2.7 6 6 6l.9-1.6-2-.9-.9.8a3.6 3.6 0 0 1-2.3-2.3l.8-.9-.9-2-1.6.9z"/>'),
    tg: svg('<path d="M21 4 3 11.4l6.4 2.3L12 20.5l3.2-4.3L19.6 19 21 4z"/><path d="M9.4 13.7 21 4"/>'),
    call: svg('<path d="M5 4h3l2 5-2.5 1.5a11 11 0 0 0 6 6L15 14l5 2v3a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>'),
    pin: svg('<path d="M12 21s-7-6.1-7-11.5a7 7 0 0 1 14 0C19 14.9 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>')
  };

  var STEPS = [
    { id: 'goal', q: 'Для чего покупаете квартиру?', hint: 'Для жизни, отдыха и аренды мы советуем разные районы.', kind: 'img', opts: [
      { v: 'live', t: 'Переезжаю жить', img: 'o6_1-800.jpg' },
      { v: 'holiday', t: 'Отдыхать летом', img: 'o2_0-800.jpg' },
      { v: 'rent', t: 'Сдавать в аренду', img: 'o11_0-800.jpg' },
      { v: 'vnzh', t: 'Нужен ВНЖ', img: 'o5_0-800.jpg' }] },
    { id: 'budget', q: 'Какой бюджет рассматриваете?', hint: 'Для рассрочки укажите полную цену квартиры, а не первый взнос.', kind: 'list', opts: [
      { v: '0-50000', t: 'До 50 000 €', d: '1+1 в Томюке и Лимонлу' },
      { v: '50000-80000', t: '50 000 – 80 000 €', d: '1+1 и 2+1 в Тедже, новостройки' },
      { v: '80000-150000', t: '80 000 – 150 000 €', d: '2+1 у моря, комплексы с бассейном' },
      { v: '150000-', t: 'Больше 150 000 €', d: 'первая линия, дуплексы, от 200 000 $ можно на ВНЖ' }] },
    { id: 'pay', q: 'Как планируете платить?', kind: 'list', opts: [
      { v: 'cash', t: 'Всей суммой сразу', d: 'подойдут готовые квартиры, можно торговаться' },
      { v: 'inst', t: 'В рассрочку от застройщика', d: 'взнос от 15 000 €, остальное частями до 36 месяцев' },
      { v: 'unsure', t: 'Пока не решил', d: 'покажем оба варианта и сравним итоговую цену' }] },
    { id: 'rooms', q: 'Сколько нужно спален?', hint: 'В Турции пишут «1+1»: одна спальня плюс гостиная с кухней.', kind: 'tiles', opts: [
      { v: '1', t: '1+1', d: '45–55 м²' },
      { v: '2', t: '2+1', d: '60–90 м²' },
      { v: '3', t: '3+1 и больше', d: 'от 110 м²' },
      { v: 'any', t: 'Не важно', d: 'смотрим по бюджету' }] },
    { id: 'want', q: 'Что для вас важно?', hint: 'Можно выбрать несколько или пропустить.', kind: 'multi', opts: [
      { v: 'sea', t: 'До моря пешком, до 300 м' },
      { v: 'ready', t: 'Дом уже сдан, можно въезжать' },
      { v: 'pool', t: 'Бассейн и закрытая территория' },
      { v: 'quiet', t: 'Тихо, без шумной набережной' },
      { v: 'view', t: 'Вид на море из окна' },
      { v: 'city', t: 'Ближе к центру Мерсина' }] },
    { id: 'when', q: 'Когда хотите купить?', kind: 'list', opts: [
      { v: 'month', t: 'В ближайший месяц' },
      { v: 'q', t: 'Через 1–3 месяца' },
      { v: 'half', t: 'Через полгода или позже' },
      { v: 'look', t: 'Пока изучаю рынок' }] }
  ];
  var LABEL = {};
  STEPS.forEach(function (s) { LABEL[s.id] = {}; s.opts.forEach(function (o) { LABEL[s.id][o.v] = o.t; }); });

  function load() { try { var s = JSON.parse(localStorage.getItem(KEY) || 'null'); if (s && s.a) return s; } catch (e) { /* storage blocked */ } return { i: 0, a: {} }; }
  function save(s) { try { localStorage.setItem(KEY, JSON.stringify(s)); } catch (e) { /* storage blocked */ } }

  // Score every listing against the answers; budget dominates, the rest nudges the order.
  function match(a) {
    var b = String(a.budget || '0-').split('-'), lo = +b[0] || 0, hi = b[1] ? +b[1] : Infinity, w = a.want || [];
    var list = LOTS.map(function (p) {
      var s = 0, inB = p.eur >= lo * 0.85 && p.eur <= hi * 1.1;
      if (inB) s += 6; else s -= Math.min(6, Math.abs(p.eur - (p.eur < lo ? lo : hi)) / 15000);
      if (a.rooms && a.rooms !== 'any') { var want = +a.rooms; s += (p.beds === want || (want >= 3 && p.beds >= 3)) ? 3 : -1; }
      if (a.pay === 'inst') s += p.st === 'build' ? 2 : 0;
      if (a.pay === 'cash' && p.st === 'ready') s += 1;
      if (w.indexOf('ready') >= 0) s += p.st === 'ready' ? 2 : -1;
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
    return STEPS.map(function (s) {
      var v = a[s.id]; if (v === undefined || (Array.isArray(v) && !v.length)) return '';
      var t = Array.isArray(v) ? v.map(function (x) { return LABEL[s.id][x]; }).join(', ') : LABEL[s.id][v];
      return '• ' + s.q.replace('?', '') + ': ' + t;
    }).filter(Boolean).join('\n');
  }
  function waHref(text) { return 'https://wa.me/' + DATA.cfg.wa + '?text=' + encodeURIComponent(text); }

  function Quiz(root) {
    this.root = root; this.st = load(); this.busy = false;
    root.addEventListener('click', this.onClick.bind(this));
    root.addEventListener('submit', this.onSubmit.bind(this));
    this.render();
  }
  Quiz.prototype.reload = function () { this.st = load(); this.render(); };
  Quiz.prototype.go = function (i) { this.st.i = i; save(this.st); this.render(true); sync(this); };
  Quiz.prototype.head = function (n, label) {
    var pct = Math.round(n / (STEPS.length + 1) * 100);
    return '<div class="q-head"><span class="q-n">' + label + '</span><span class="q-bar" aria-hidden="true"><i style="width:' + pct + '%"></i></span></div>';
  };
  Quiz.prototype.render = function (focus) {
    var st = this.st, html;
    if (st.i === 'done') html = this.doneView();
    else if (st.i >= STEPS.length) html = this.formView();
    else html = this.stepView(STEPS[st.i], st.i);
    this.root.innerHTML = html;
    if (focus) { var h = $('.q-q', this.root); if (h) { h.setAttribute('tabindex', '-1'); h.focus({ preventScroll: true }); } }
  };
  Quiz.prototype.stepView = function (s, i) {
    var a = this.st.a[s.id], multi = s.kind === 'multi';
    var opts = s.opts.map(function (o) {
      var on = multi ? (a || []).indexOf(o.v) >= 0 : a === o.v;
      var inner = s.kind === 'img'
        ? '<span class="q-ph"><img src="img/' + o.img + '" alt="" loading="lazy" decoding="async" width="800" height="600"></span><span class="q-ot">' + esc(o.t) + '</span>'
        : '<span class="q-ot">' + esc(o.t) + '</span>' + (o.d ? '<span class="q-od">' + esc(o.d) + '</span>' : '');
      return '<button type="button" class="q-o" role="' + (multi ? 'checkbox' : 'radio') + '" aria-checked="' + on + '" data-v="' + o.v + '">' +
        (multi ? '<i class="q-box">' + I.check + '</i>' : '') + inner + '</button>';
    }).join('');
    var next = multi ? '<button type="button" class="btn btn--ink" data-next>' + ((a || []).length ? 'Дальше' : 'Пропустить') + I.arr + '</button>'
      : (a ? '<button type="button" class="btn btn--line" data-next>Дальше' + I.arr + '</button>' : '');
    return this.head(i + 1, 'Вопрос ' + (i + 1) + ' из ' + STEPS.length) +
      '<h3 class="q-q">' + esc(s.q) + '</h3>' + (s.hint ? '<p class="q-hint">' + esc(s.hint) + '</p>' : '') +
      '<div class="q-opts q-' + s.kind + '" role="' + (multi ? 'group' : 'radiogroup') + '" aria-label="' + esc(s.q) + '">' + opts + '</div>' +
      '<div class="q-nav">' + (i > 0 ? '<button type="button" class="q-back" data-back>' + I.back + 'Назад</button>' : '<span class="q-time">Займёт около минуты</span>') + next + '</div>';
  };
  Quiz.prototype.formView = function () {
    var m = match(this.st.a), n = m.exact;
    var title = n ? 'Нашли ' + n + ' ' + plural(n, 'объект', 'объекта', 'объектов') + ' под ваш запрос'
      : 'Точных совпадений на сайте нет, есть близкие варианты';
    var sub = n ? 'Откроем подборку сразу. Менеджер добавит проекты, которых ещё нет на сайте, и посчитает все расходы.'
      : 'На сайте только часть объектов. Менеджер подберёт варианты у застройщиков под ваш бюджет и пришлёт расчёт расходов.';
    var peek = m.top.slice(0, 3).map(function (p) {
      return '<span class="q-pk"><img src="img/' + p.img + '" alt="" loading="lazy" decoding="async" width="800" height="600"><span class="q-pk-l">' + I.pin + esc(p.dn) + '</span><span class="q-pk-p">' + I.lock + '•• ••• €</span></span>';
    }).join('');
    var name = this.st.name || '', phone = this.st.phone || '';
    return this.head(STEPS.length + 1, 'Подборка готова') +
      '<h3 class="q-q">' + esc(title) + '</h3><p class="q-hint">' + esc(sub) + '</p>' +
      '<div class="q-peek" aria-hidden="true">' + peek + '</div>' +
      '<form class="q-form" novalidate><div class="form__row">' +
      '<label class="field"><span>Имя</span><input class="input" name="name" autocomplete="given-name" value="' + esc(name) + '"></label>' +
      '<label class="field"><span>Телефон</span><input class="input num" name="phone" type="tel" inputmode="tel" autocomplete="tel" placeholder="+7 900 000-00-00" value="' + esc(phone) + '"></label></div>' +
      '<fieldset class="field"><legend>Куда прислать подборку</legend><div class="optset">' +
      '<label class="opt"><input type="radio" name="ch" value="WhatsApp" checked><span>' + I.wa + 'WhatsApp</span></label>' +
      '<label class="opt"><input type="radio" name="ch" value="Telegram"><span>' + I.tg + 'Telegram</span></label>' +
      '<label class="opt"><input type="radio" name="ch" value="Звонок"><span>' + I.call + 'Звонок</span></label></div></fieldset>' +
      '<p class="form__err" role="alert"></p>' +
      '<button type="submit" class="btn btn--ink btn--block">Открыть подборку' + I.arr + '</button>' +
      '<p class="form__fine">Номер нужен только для подборки, рассылок не будет. <a href="politika.html">Политика конфиденциальности</a></p>' +
      '<button type="button" class="q-back" data-back>' + I.back + 'Изменить ответы</button></form>';
  };
  Quiz.prototype.message = function (m) {
    var st = this.st;
    return 'Здравствуйте! Прошёл подбор на сайте EXEN.\n' + summary(st.a) +
      '\nПодошли объекты: ' + m.top.map(function (p) { return p.code; }).join(', ') +
      '\nИмя: ' + (st.name || '') + '\nТелефон: ' + (st.phone || '') + '\nКак ответить: ' + (st.chan || 'WhatsApp');
  };
  Quiz.prototype.doneView = function () {
    var m = match(this.st.a);
    var cards = m.top.map(function (p) {
      return '<a class="q-card" href="' + p.href + '"><img src="img/' + p.img + '" alt="" loading="lazy" decoding="async" width="800" height="600">' +
        '<span class="q-cb"><b>' + esc(p.t) + '</b><span>' + esc(p.dn) + ', ' + p.sea + ' м до моря</span><em class="num">' + eur(p.eur) + '</em></span></a>';
    }).join('');
    return '<div class="q-head"><span class="q-n q-ok">' + I.check + 'Подборка открыта</span></div>' +
      '<h3 class="q-q" tabindex="-1">' + esc(this.st.name ? this.st.name + ', вот что подходит' : 'Вот что подходит') + '</h3>' +
      '<div class="q-cards">' + cards + '</div>' +
      '<div class="q-send"><p><b>Последний шаг.</b> Отправьте ответы менеджеру: он пришлёт видео с объектов и расчёт расходов. Текст уже заполнен.</p>' +
      '<a class="btn btn--wa btn--block" href="' + waHref(this.message(m)) + '" data-sent>' + I.wa + 'Отправить подборку в WhatsApp</a></div>' +
      '<div class="q-nav"><button type="button" class="q-back" data-restart>Пройти заново</button><a class="btn btn--line" href="catalog.html">Весь каталог' + I.arr + '</a></div>';
  };
  Quiz.prototype.onClick = function (e) {
    var t = e.target, st = this.st, self = this;
    if (t.closest('[data-back]')) { this.go(st.i === 'done' ? STEPS.length : Math.max(0, (typeof st.i === 'number' ? st.i : STEPS.length) - 1)); return; }
    if (t.closest('[data-restart]')) { this.st = { i: 0, a: {} }; save(this.st); this.render(true); sync(this); return; }
    if (t.closest('[data-next]')) { var s0 = STEPS[st.i]; if (s0.kind === 'multi' && !st.a[s0.id]) st.a[s0.id] = []; this.go(st.i + 1); return; }
    var o = t.closest('.q-o'); if (!o || typeof st.i !== 'number') return;
    var s = STEPS[st.i];
    if (s.kind === 'multi') {
      var arr = st.a[s.id] || [], k = arr.indexOf(o.dataset.v);
      if (k >= 0) arr.splice(k, 1); else arr.push(o.dataset.v);
      st.a[s.id] = arr; save(st);
      o.setAttribute('aria-checked', k < 0 ? 'true' : 'false');
      var nb = $('[data-next]', this.root); if (nb) nb.firstChild.textContent = arr.length ? 'Дальше' : 'Пропустить';
      return;
    }
    st.a[s.id] = o.dataset.v; save(st);
    $$('.q-o', this.root).forEach(function (x) { x.setAttribute('aria-checked', x === o ? 'true' : 'false'); });
    // short pause so the tap registers visually before the next question replaces it
    if (!this.busy) { this.busy = true; setTimeout(function () { self.busy = false; self.go(st.i + 1); }, 220); }
  };
  Quiz.prototype.onSubmit = function (e) {
    e.preventDefault();
    var f = e.target, er = $('.form__err', f), nameI = f.elements.name, telI = f.elements.phone;
    [nameI, telI].forEach(function (i) { i.removeAttribute('aria-invalid'); }); er.textContent = '';
    var name = nameI.value.trim();
    if (!name) { nameI.setAttribute('aria-invalid', 'true'); er.textContent = 'Укажите, как к вам обращаться'; nameI.focus(); return; }
    if (digits(telI.value).length < 7) { telI.setAttribute('aria-invalid', 'true'); er.textContent = 'Проверьте номер: не хватает цифр'; telI.focus(); return; }
    this.st.name = name; this.st.phone = telI.value.trim(); this.st.chan = f.elements.ch.value;
    var m = match(this.st.a);
    try {
      var q = JSON.parse(localStorage.getItem(LEADS) || '[]');
      q.push({ at: new Date().toISOString(), source: 'quiz', name: name, phone: this.st.phone, channel: this.st.chan, answers: this.st.a, objects: m.top.map(function (p) { return p.code; }) });
      localStorage.setItem(LEADS, JSON.stringify(q));
    } catch (e0) { /* storage blocked */ }
    this.go('done');
  };

  var all = $$('[data-quiz-root]').map(function (r) { return new Quiz(r); });
  function sync(src) { all.forEach(function (q) { if (q !== src) q.reload(); }); }

  // Dialog: opened from any [data-quiz] button on the page.
  var dlg = $('#quiz-dialog');
  var inline = $('#quiz');
  var lastFocus = null;
  function openQuiz(e) {
    // On the home page, scroll to the inline quiz on wide screens instead of stacking a dialog over it.
    if (inline && window.matchMedia('(min-width: 980px)').matches && !e.target.closest('.dock')) {
      inline.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' });
      return;
    }
    if (!dlg || typeof dlg.showModal !== 'function') { location.href = 'index.html#quiz'; return; }
    lastFocus = document.activeElement;
    all.forEach(function (q) { q.reload(); });
    dlg.showModal();
    document.documentElement.classList.add('is-locked');
    var h = $('.q-q', dlg); if (h) { h.setAttribute('tabindex', '-1'); h.focus(); }
  }
  function closeQuiz() { if (dlg && dlg.open) dlg.close(); }
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-quiz]'); if (b) { e.preventDefault(); openQuiz(e); return; }
    if (e.target.closest('[data-quiz-close]')) closeQuiz();
    if (dlg && e.target === dlg) closeQuiz();
  });
  if (dlg) dlg.addEventListener('close', function () {
    document.documentElement.classList.remove('is-locked');
    all.forEach(function (q) { q.reload(); });
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  });
  if (location.hash === '#quiz-open') openQuiz({ target: document.body });
})();
