/* EXEN prototype additions: selection quiz (inline + modal), installment calculator, catalog promo, mobile dock.
   Loaded after data.js and before oh.js: the modal markup must exist when oh.js binds its layers. */
(function () {
  'use strict';
  var OH = window.OH || { p: [], country: {} };
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var NB = ' ';
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function num(n) { return String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, NB); }
  function eur(n) { return num(n) + NB + '€'; }
  function plural(n, a, b, c) { var x = n % 10, y = n % 100; return x === 1 && y !== 11 ? a : (x >= 2 && x <= 4 && (y < 12 || y > 14) ? b : c); }
  function digits(v) { return String(v || '').replace(/\D/g, ''); }
  function track(ev, data) { try { (window.dataLayer = window.dataLayer || []).push(Object.assign({ event: ev }, data || {})); } catch (e) { /* analytics is optional */ } }

  function svg(d, w, sw) { return '<svg width="' + (w || 18) + '" height="' + (w || 18) + '" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="' + (sw || 1.7) + '" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + d + '</svg>'; }
  var I = {
    arr: svg('<path d="M5 12h14M13 6l6 6-6 6"/>', 17),
    back: svg('<path d="M19 12H5M11 6l-6 6 6 6"/>', 17),
    check: svg('<path d="M5 12.5l4.5 4.5L19 7.5"/>', 16, 2.4),
    x: svg('<path d="M6 6l12 12M18 6L6 18"/>', 20, 1.8),
    lock: svg('<rect x="5" y="10.5" width="14" height="10" rx="2.5"/><path d="M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5"/>', 15),
    tg: svg('<path d="M20.5 4.5L3.5 11l5.5 2 2 6 3-4 4.5 3.5z"/><path d="M9 13l8-5.5"/>', 17),
    wa: svg('<path d="M12 3.2a8.8 8.8 0 0 0-7.6 13.2L3.2 20.8l4.5-1.2A8.8 8.8 0 1 0 12 3.2z"/>', 17),
    call: svg('<path d="M6.5 4h3l1.5 4-2 1.3a10.5 10.5 0 0 0 5.7 5.7L16 13l4 1.5v3a2 2 0 0 1-2.2 2A15.5 15.5 0 0 1 4.5 6.2 2 2 0 0 1 6.5 4z"/>', 17),
    pin: svg('<path d="M12 21s-7-6.1-7-11.5a7 7 0 0 1 14 0C19 14.9 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>', 14)
  };

  /* ================= quiz ================= */
  var STEPS = [
    { id: 'goal', q: 'Для чего покупаете квартиру?', hint: 'Для жизни, отдыха и сдачи в аренду мы советуем разные районы.', kind: 'img', opts: [
      { v: 'live', t: 'Переезжаю жить', img: 'o6_1' },
      { v: 'holiday', t: 'Отдыхать летом', img: 'o2_0' },
      { v: 'rent', t: 'Сдавать в аренду', img: 'o11_0' },
      { v: 'vnzh', t: 'Нужен ВНЖ', img: 'o5_0' }] },
    { id: 'budget', q: 'Какой бюджет рассматриваете?', hint: 'В рассрочку укажите полную цену квартиры, а не первый взнос.', kind: 'list', opts: [
      { v: '0-50000', t: 'До 50 000 €', d: 'студии и 1+1 в Томюке и Лимонлу' },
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
      { v: 'ru', t: 'Русскоязычные соседи рядом' },
      { v: 'quiet', t: 'Тихо, без шумной набережной' },
      { v: 'view', t: 'Вид на море из окна' }] },
    { id: 'when', q: 'Когда хотите купить?', kind: 'list', opts: [
      { v: 'month', t: 'В ближайший месяц' },
      { v: 'q', t: 'Через 1–3 месяца' },
      { v: 'half', t: 'Через полгода или позже' },
      { v: 'look', t: 'Пока изучаю рынок' }] }
  ];
  var LABEL = {};
  STEPS.forEach(function (s) { LABEL[s.id] = {}; s.opts.forEach(function (o) { LABEL[s.id][o.v] = o.t; }); });
  var KEY = 'exen-quiz-v1';
  function load() { try { var s = JSON.parse(localStorage.getItem(KEY) || 'null'); if (s && s.a) return s; } catch (e) { /* private mode */ } return { i: 0, a: {} }; }
  function save(s) { try { localStorage.setItem(KEY, JSON.stringify(s)); } catch (e) { /* private mode */ } }

  function rooms(p) { var m = /(\d)\s*спал/.exec(p.tags.join(' ')); return m ? +m[1] : 0; }
  function seaM(p) { var m = /(\d+)\s*м до моря/.exec(p.city || ''); return m ? +m[1] : 9999; }
  function match(a) {
    var b = String(a.budget || '0-').split('-'), lo = +b[0] || 0, hi = b[1] ? +b[1] : Infinity, w = a.want || [];
    var list = (OH.p || []).map(function (p) {
      var s = 0, inB = p.price >= lo * 0.85 && p.price <= hi * 1.1;
      if (inB) s += 6; else s -= Math.min(6, Math.abs(p.price - (p.price < lo ? lo : hi)) / 15000);
      var r = rooms(p);
      if (a.rooms && a.rooms !== 'any') { var want = +a.rooms; s += (r === want || (want >= 3 && r >= 3)) ? 3 : -1; }
      if (a.pay === 'inst' && p.st !== 'resale') s += 2;
      if (w.indexOf('ready') >= 0) s += p.st === 'resale' ? 2 : -1;
      if (w.indexOf('sea') >= 0 && seaM(p) <= 300) s += 2;
      if (w.indexOf('view') >= 0 && /вид/i.test(p.n)) s += 1;
      if (w.indexOf('ru') >= 0 && p.c === 'paf') s += 1;
      if (w.indexOf('quiet') >= 0 && /^(lim|nic|lar)$/.test(p.c)) s += 1;
      if (a.goal === 'vnzh') s += p.usd >= 200000 ? 3 : -2;
      if (a.goal === 'rent' && r === 1) s += 1;
      return { p: p, s: s, inB: inB };
    }).sort(function (x, y) { return y.s - x.s || x.p.price - y.p.price; });
    var exact = list.filter(function (x) { return x.inB && x.s > 4; });
    return { exact: exact.length, top: list.slice(0, Math.max(3, Math.min(4, exact.length))).map(function (x) { return x.p; }) };
  }
  function img(p, cls) { return '<img class="' + (cls || '') + '" src="img/' + p.img + '-800.jpg" alt="' + esc(p.n) + '" loading="lazy" decoding="async" width="800" height="600">'; }

  function Quiz(root) {
    this.root = root; this.st = load(); this.busy = false;
    root.addEventListener('click', this.onClick.bind(this));
    root.addEventListener('submit', this.onSubmit.bind(this));
    this.render();
  }
  Quiz.prototype.reload = function () { this.st = load(); this.render(); };
  Quiz.prototype.go = function (i) { this.st.i = i; save(this.st); this.render(true); track('quiz_step', { step: typeof i === 'number' ? i + 1 : i }); };
  Quiz.prototype.head = function (n, label) {
    var pct = Math.round(n / (STEPS.length + 1) * 100);
    return '<div class="qz-head"><span class="qz-n">' + label + '</span><span class="qz-bar" aria-hidden="true"><i style="width:' + pct + '%"></i></span>' +
      '<span class="qz-gift">' + I.lock + 'Подборка + расчёт расходов</span></div>';
  };
  Quiz.prototype.render = function (focus) {
    var st = this.st, html;
    if (st.i === 'done') html = this.doneView();
    else if (st.i >= STEPS.length) html = this.formView();
    else html = this.stepView(STEPS[st.i], st.i);
    this.root.innerHTML = html;
    if (focus) { var h = $('.qz-q', this.root); if (h) { h.setAttribute('tabindex', '-1'); h.focus({ preventScroll: true }); } }
  };
  Quiz.prototype.stepView = function (s, i) {
    var a = this.st.a[s.id], multi = s.kind === 'multi';
    var opts = s.opts.map(function (o) {
      var on = multi ? (a || []).indexOf(o.v) >= 0 : a === o.v;
      var inner = s.kind === 'img'
        ? '<span class="qz-ph"><img src="img/' + o.img + '-800.jpg" alt="" loading="lazy" decoding="async" width="800" height="600"></span><span class="qz-ot">' + esc(o.t) + '</span>'
        : '<span class="qz-ot">' + esc(o.t) + '</span>' + (o.d ? '<span class="qz-od">' + esc(o.d) + '</span>' : '');
      return '<button type="button" class="qz-o" role="' + (multi ? 'checkbox' : 'radio') + '" aria-checked="' + on + '" data-v="' + o.v + '">' +
        (multi ? '<i class="qz-box">' + I.check + '</i>' : '') + inner + '</button>';
    }).join('');
    var next = multi ? '<button type="button" class="btn btn-sand btn-md qz-next" data-next>' + ((a || []).length ? 'Дальше' : 'Пропустить') + '<span class="bi">' + I.arr + '</span></button>'
      : (a ? '<button type="button" class="btn btn-line btn-md qz-next" data-next>Дальше' + I.arr + '</button>' : '');
    return this.head(i + 1, 'Вопрос ' + (i + 1) + ' из ' + STEPS.length) +
      '<h3 class="qz-q">' + esc(s.q) + '</h3>' + (s.hint ? '<p class="qz-hint">' + esc(s.hint) + '</p>' : '') +
      '<div class="qz-opts qz-' + s.kind + '" role="' + (multi ? 'group' : 'radiogroup') + '" aria-label="' + esc(s.q) + '">' + opts + '</div>' +
      '<div class="qz-nav">' + (i > 0 ? '<button type="button" class="qz-back" data-back>' + I.back + 'Назад</button>' : '<span class="qz-time">Займёт около минуты</span>') + next + '</div>';
  };
  Quiz.prototype.formView = function () {
    var m = match(this.st.a), n = m.exact;
    var title = n ? 'Нашли ' + n + ' ' + plural(n, 'объект', 'объекта', 'объектов') + ' под ваш запрос'
      : 'Точных совпадений на сайте нет, есть близкие варианты';
    var sub = n ? 'Откроем подборку сразу после отправки. Менеджер добавит варианты от застройщиков, которых ещё нет на сайте, и посчитает все расходы на покупку.'
      : 'На сайте только часть объектов. Менеджер подберёт варианты у застройщиков под ваш бюджет и пришлёт расчёт всех расходов.';
    var peek = m.top.slice(0, 3).map(function (p) {
      return '<span class="qz-pk">' + img(p) + '<span class="qz-pk-l">' + I.pin + esc(OH.country[p.c] || '') + '</span><span class="qz-pk-p">' + I.lock + '•• ••• €</span></span>';
    }).join('');
    return this.head(STEPS.length + 1, 'Подборка готова') +
      '<h3 class="qz-q">' + esc(title) + '</h3><p class="qz-hint">' + esc(sub) + '</p>' +
      '<div class="qz-peek" aria-hidden="true">' + peek + '</div>' +
      '<form class="qz-form" novalidate><div class="qz-row"><label class="inp"><span>Имя</span><input name="name" autocomplete="name" placeholder="Как к вам обращаться"></label>' +
      '<div class="inp"><span>Телефон</span><span class="tel"><select class="tel-c" aria-label="Код страны"><option value="+7">+7</option><option value="+90">+90</option><option value="+375">+375</option><option value="+380">+380</option><option value="+998">+998</option><option value="+49">+49</option></select>' +
      '<input name="phone" type="tel" inputmode="tel" autocomplete="tel-national" placeholder="900 123 45 67" aria-label="Телефон"></span></div></div>' +
      '<p class="qz-fq">Куда прислать подборку</p><div class="chans" role="radiogroup" aria-label="Куда прислать подборку">' +
      '<button type="button" class="chan" role="radio" aria-checked="true" data-v="telegram">' + I.tg + 'Telegram</button>' +
      '<button type="button" class="chan" role="radio" aria-checked="false" data-v="whatsapp">' + I.wa + 'WhatsApp</button>' +
      '<button type="button" class="chan" role="radio" aria-checked="false" data-v="call">' + I.call + 'Звонок</button></div>' +
      '<p class="ferr" role="alert"></p>' +
      '<button type="submit" class="btn btn-sand btn-lg qz-go">Открыть подборку<span class="bi">' + I.arr + '</span></button>' +
      '<p class="qz-note">Пришлём в течение 15 минут, с 9:00 до 20:00 по Турции. Номер нужен только для подборки, рассылок не будет. <a href="politika.html">Политика конфиденциальности</a></p>' +
      '<button type="button" class="qz-back" data-back>' + I.back + 'Изменить ответы</button></form>';
  };
  Quiz.prototype.doneView = function () {
    var a = this.st.a, m = match(a), ch = this.st.chan || 'telegram';
    var where = ch === 'whatsapp' ? 'в WhatsApp' : ch === 'call' ? 'и перезвонит' : 'в Telegram';
    var cards = m.top.map(function (p) {
      return '<a class="qz-card" href="obekt-' + p.s + '.html">' + img(p) + '<span class="qz-cb"><b>' + esc(p.n) + '</b><span>' + esc((OH.country[p.c] || '') + ' · ' + p.city) + '</span><em>' + eur(p.price) + '</em></span></a>';
    }).join('');
    return '<div class="qz-head"><span class="qz-n qz-ok">' + I.check + 'Заявка принята</span></div>' +
      '<h3 class="qz-q">' + esc(this.st.name ? this.st.name + ', ваша подборка' : 'Ваша подборка') + '</h3>' +
      '<div class="qz-mgr"><span class="qz-av" aria-hidden="true">Р</span><span><b>Рашид, руководитель агентства</b><span>Напишет ' + where + ' в течение 15 минут в рабочее время. Пришлёт видео с объектов и расчёт: цена, налог на tapu, оформление.</span></span></div>' +
      '<div class="qz-cards">' + cards + '</div>' +
      '<div class="qz-nav"><button type="button" class="qz-back" data-restart>Пройти заново</button><a class="btn btn-line btn-md" href="nedvizhimost.html">Весь каталог' + I.arr + '</a></div>';
  };
  Quiz.prototype.onClick = function (e) {
    var t = e.target, st = this.st, self = this;
    if (t.closest('[data-back]')) { this.go(st.i === 'done' ? STEPS.length : Math.max(0, (typeof st.i === 'number' ? st.i : STEPS.length) - 1)); return; }
    if (t.closest('[data-restart]')) { this.st = { i: 0, a: {} }; save(this.st); this.render(true); return; }
    if (t.closest('[data-next]')) { var s0 = STEPS[st.i]; if (s0.kind === 'multi' && !st.a[s0.id]) st.a[s0.id] = []; this.go(st.i + 1); return; }
    var o = t.closest('.qz-o'); if (!o || typeof st.i !== 'number') return;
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
    $$('.qz-o', this.root).forEach(function (x) { x.setAttribute('aria-checked', x === o ? 'true' : 'false'); });
    // short pause so the tap registers visually before the next question replaces it
    if (!this.busy) { this.busy = true; setTimeout(function () { self.busy = false; self.go(st.i + 1); }, 220); }
  };
  Quiz.prototype.summary = function () {
    var a = this.st.a;
    return STEPS.map(function (s) {
      var v = a[s.id]; if (v === undefined || (Array.isArray(v) && !v.length)) return '';
      var t = Array.isArray(v) ? v.map(function (x) { return LABEL[s.id][x]; }).join(', ') : LABEL[s.id][v];
      return s.q.replace('?', '') + ': ' + t;
    }).filter(Boolean).join('; ');
  };
  Quiz.prototype.onSubmit = function (e) {
    e.preventDefault();
    var f = e.target, self = this, er = $('.ferr', f), nameI = f.elements.name, telI = f.elements.phone;
    [nameI, telI].forEach(function (i) { i.removeAttribute('aria-invalid'); }); er.textContent = '';
    var name = nameI.value.trim();
    if (!name) { nameI.setAttribute('aria-invalid', 'true'); er.textContent = 'Укажите, как к вам обращаться'; nameI.focus(); return; }
    if (digits(telI.value).length < 7) { telI.setAttribute('aria-invalid', 'true'); er.textContent = 'Проверьте номер: не хватает цифр'; telI.focus(); return; }
    var phone = $('.tel-c', f).value + digits(telI.value);
    var chC = $('.chans [aria-checked="true"]', f), chan = chC ? chC.dataset.v : 'telegram';
    var picks = match(this.st.a).top.map(function (p) { return p.code; });
    var lead = { name: name, phone: phone, channel: chan, source: 'quiz', answers: this.st.a, note: this.summary(), objects: picks, page: location.pathname, lang: 'ru' };
    var btn = $('.qz-go', f); btn.classList.add('is-load'); btn.disabled = true;
    try { var q0 = JSON.parse(localStorage.getItem('exen-demo-leads') || '[]'); q0.push(Object.assign({ at: new Date().toISOString() }, lead)); localStorage.setItem('exen-demo-leads', JSON.stringify(q0)); } catch (e0) { /* private mode */ }
    var finish = function () {
      self.st.name = name; self.st.chan = chan; self.go('done');
      track('quiz_lead', { channel: chan });
      if (window.OHUI) window.OHUI.toast('Заявка отправлена');
    };
    var fail = function () {
      btn.classList.remove('is-load'); btn.disabled = false;
      er.innerHTML = 'Не получилось отправить. Попробуйте ещё раз или <a href="https://wa.me/' + OH.wa + '?text=' + encodeURIComponent('Здравствуйте! Прошёл подбор на сайте. ' + self.summary()) + '" target="_blank" rel="noopener">напишите нам в WhatsApp</a>.';
    };
    if (OH.demo || !OH.leadUrl) { setTimeout(finish, 700); return; }
    var utm = {}; new URLSearchParams(location.search).forEach(function (v, k) { if (/^utm_/.test(k)) utm[k] = v; }); lead.utm = utm;
    fetch(OH.leadUrl, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(lead) })
      .then(function (r) { if (!r.ok) throw new Error(r.status); finish(); }, fail).catch(fail);
  };

  /* modal for every [data-quiz] button on any page */
  var modal = document.createElement('div');
  modal.className = 'mdl mdl-qz'; modal.id = 'm-quiz'; modal.setAttribute('aria-hidden', 'true');
  modal.innerHTML = '<div class="mdl-p qz-p" role="dialog" aria-modal="true" aria-label="Подбор квартиры"><span class="grip" aria-hidden="true"></span>' +
    '<button type="button" class="ib mdl-x" data-close aria-label="Закрыть">' + I.x + '</button><div class="qz" data-quiz-root></div></div>';
  document.body.appendChild(modal);

  /* mobile dock: on a listing page it books a viewing of that listing, elsewhere it opens the quiz */
  var isObj = !!$('.ob-cta-m');
  var dock = document.createElement('button');
  dock.type = 'button'; dock.className = 'qz-dock'; dock.setAttribute(isObj ? 'data-pres' : 'data-quiz', ''); dock.setAttribute('tabindex', '-1');
  dock.innerHTML = (isObj ? 'Записаться на просмотр' : 'Подобрать квартиру за минуту') + I.arr;
  document.body.appendChild(dock);

  document.addEventListener('DOMContentLoaded', function () {
    var inline = $$('.qz-sec [data-quiz-root]').map(function (r) { return new Quiz(r); });
    var mq = new Quiz($('[data-quiz-root]', modal));
    document.addEventListener('click', function (e) {
      var b = e.target.closest('[data-quiz]'); if (!b || !window.OHUI) return;
      e.preventDefault();
      if (b.dataset.pay || b.dataset.budget) { var s = load(); if (b.dataset.pay) s.a.pay = b.dataset.pay; if (b.dataset.budget) s.a.budget = b.dataset.budget; if (typeof s.i !== 'number' || s.i < 1) s.i = s.a.goal ? 3 : 0; save(s); }
      var mn = $('#mnav'); if (mn && mn.classList.contains('open')) window.OHUI.closeLayer(mn);
      mq.reload(); window.OHUI.openLayer(modal, b, '.qz-o, input'); track('quiz_open', { from: b.className });
    });
    // keep the inline copy in sync after the modal changes the shared state
    modal.addEventListener('transitionend', function () { if (!modal.classList.contains('open')) inline.forEach(function (q) { q.reload(); }); });

    var hero = $('.hero'), qsec = $('.qz-sec'), ftr = $('.ftr'), obCta = $('.ob-cta-m');
    function dockPaint() {
      var y = window.scrollY, vh = window.innerHeight, show = y > (hero ? hero.offsetHeight - 120 : 500);
      if (obCta) show = obCta.getBoundingClientRect().bottom < 0;
      [qsec, ftr, $('#podbor'), $('.mdl.open')].forEach(function (el) { if (!el) return; var r = el.getBoundingClientRect(); if (r.top < vh - 40 && r.bottom > 60) show = false; });
      dock.classList.toggle('on', show);
    }
    window.addEventListener('scroll', function () { requestAnimationFrame(dockPaint); }, { passive: true }); dockPaint();

    $$('[data-calc]').forEach(calc);
  });

  /* ================= installment + costs calculator ================= */
  function calc(root) {
    var price = $('[name="price"]', root), first = $('[name="first"]', root), out = function (k) { return $('[data-o="' + k + '"]', root); };
    function months() { var c = $('.chips [aria-pressed="true"]', root); return c ? +c.dataset.m : 24; }
    function fill(r) { var p = (r.value - r.min) / (r.max - r.min) * 100; r.style.setProperty('--p', p + '%'); }
    function paint() {
      var P = +price.value, F = +first.value, M = months(), down = P * F / 100, rest = P - down, tax = P * 0.04;
      out('price').textContent = eur(P); out('first').textContent = F + '% · ' + eur(down);
      out('down').textContent = eur(down); out('month').textContent = eur(rest / M); out('months').textContent = M + ' ' + plural(M, 'месяц', 'месяца', 'месяцев');
      out('tax').textContent = eur(tax); out('fees').textContent = eur(P * 0.01) + ' – ' + eur(P * 0.02);
      out('total').textContent = eur(P + tax + P * 0.01) + ' – ' + eur(P + tax + P * 0.02);
      fill(price); fill(first);
      var go = $('[data-quiz]', root);
      go.dataset.budget = P < 50000 ? '0-50000' : P < 80000 ? '50000-80000' : P < 150000 ? '80000-150000' : '150000-';
    }
    root.addEventListener('input', paint);
    root.addEventListener('click', function (e) {
      var c = e.target.closest('.chips [data-m]'); if (!c) return;
      $$('.chips [data-m]', root).forEach(function (x) { x.setAttribute('aria-pressed', x === c ? 'true' : 'false'); }); paint();
    });
    paint();
  }
})();
