/* Selection quiz: five questions with a live match counter, then the matching listings and a pre-filled WhatsApp message.
   Russian or Turkish, by <html lang>.
   Renders into every [data-quiz-root] (inline on the home page and inside the dialog).
   There is no backend yet: the request is handed to WhatsApp with a pre-filled message. */
(function () {
  'use strict';
  var DATA = window.EXEN || { cfg: { wa: '' }, lots: [] };
  var LOTS = DATA.lots;
  var NB = '\u00a0';
  var TR = document.documentElement.lang === 'tr';
  // Answers are stored as codes, so a quiz started in one language continues in the other
  var KEY = 'exen-quiz-v3';

  function $(s, r) { return (r || document).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function num(n) { return String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, TR ? '.' : NB); }
  function eur(n) { return num(n) + NB + '€'; }
  function plural(n, a, b, c) { var x = n % 10, y = n % 100; return x === 1 && y !== 11 ? a : (x >= 2 && x <= 4 && (y < 12 || y > 14) ? b : c); }
  function svg(d, sw) { return '<svg class="icon" viewBox="0 0 24 24" aria-hidden="true"' + (sw ? ' style="stroke-width:' + sw + '"' : '') + '>' + d + '</svg>'; }
  var I = {
    arr: svg('<path d="M5 12h14M13 6l6 6-6 6"/>'),
    back: svg('<path d="M19 12H5M11 6l-6 6 6 6"/>'),
    check: svg('<path d="M5 12.5l4.5 4.5L19 7.5"/>', 2.2),
    wa: svg('<path fill="currentColor" stroke="none" d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z"/>'),
    tg: svg('<path d="M21 4 3 11.4l6.4 2.3L12 20.5l3.2-4.3L19.6 19 21 4z"/><path d="M9.4 13.7 21 4"/>'),
    call: svg('<path d="M5 4h3l2 5-2.5 1.5a11 11 0 0 0 6 6L15 14l5 2v3a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>')
  };

  var STEPS_RU = [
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
  var STEPS_TR = [
    { id: 'goal', q: 'Daireyi ne için alıyorsunuz?', opts: [
      { v: 'live', t: 'Taşınıp yaşayacağım', d: 'yıl boyu; doğalgaz, okul ve market önemli' },
      { v: 'holiday', t: 'Yazın tatil için', d: 'denize yakın, sitede havuz olsun' },
      { v: 'rent', t: 'Kiraya vermek için', d: 'talebin yüksek olduğu yerleri gösteririz' },
      { v: 'vnzh', t: 'Oturma izni için', d: 'değerlemesi 200.000 $ ve üzeri daire' }] },
    { id: 'budget', q: 'Bütçeniz ne kadar?', hint: 'Peşinat değil, dairenin toplam fiyatı.', opts: [
      { v: '0-50000', t: '50.000 €’ya kadar', d: 'Tömük ve Limonlu’da 1+1' },
      { v: '50000-80000', t: '50.000 – 80.000 €', d: 'Tece’de 1+1 ve 2+1, yeni projeler' },
      { v: '80000-150000', t: '80.000 – 150.000 €', d: 'denize yakın 2+1, havuzlu siteler' },
      { v: '150000-', t: '150.000 €’dan fazla', d: 'denize sıfır, dubleksler; 200.000 $ üzeri oturma iznine uygun' }] },
    { id: 'pay', q: 'Nasıl ödemeyi düşünüyorsunuz?', opts: [
      { v: 'cash', t: 'Peşin', d: 'hazır daireler uygun, pazarlık payı olur' },
      { v: 'inst', t: 'Müteahhitten taksitle', d: '15.000 €’dan başlayan peşinat, kalanı 36 aya kadar taksit' },
      { v: 'unsure', t: 'Henüz karar vermedim', d: 'iki seçeneği gösterip toplam fiyatı karşılaştırırız' }] },
    { id: 'rooms', q: 'Kaç yatak odası gerekiyor?', hint: '«1+1»: bir yatak odası ve mutfaklı salon.', opts: [
      { v: '1', t: '1+1', d: '45–55 m²' },
      { v: '2', t: '2+1', d: '60–90 m²' },
      { v: '3', t: '3+1 ve üzeri', d: '110 m² ve üzeri' },
      { v: 'any', t: 'Fark etmez', d: 'bütçeye göre bakarız' }] },
    { id: 'want', q: 'Sizin için ne önemli?', multi: true, opts: [
      { v: 'sea', t: 'Denize yürüme mesafesi, 300 m’ye kadar' },
      { v: 'ready', t: 'Bina teslim edilmiş, hemen taşınılabilir' },
      { v: 'pool', t: 'Havuz ve kapalı site' },
      { v: 'quiet', t: 'Sakin, kalabalık sahil yolundan uzak' },
      { v: 'view', t: 'Pencereden deniz manzarası' },
      { v: 'city', t: 'Mersin merkezine yakın' }] }
  ];
  var STEPS = TR ? STEPS_TR : STEPS_RU;
  // Timing does not change the picks, so it is an optional detail on the send step, not a question.
  var WHEN = TR ? { id: 'when', q: 'Ne zaman almak istiyorsunuz?', opts: [
    { v: 'month', t: 'Önümüzdeki ay içinde' },
    { v: 'q', t: '1–3 ay içinde' },
    { v: 'half', t: '6 ay veya daha sonra' },
    { v: 'look', t: 'Henüz piyasayı inceliyorum' }] } : { id: 'when', q: 'Когда хотите купить?', opts: [
    { v: 'month', t: 'В ближайший месяц' },
    { v: 'q', t: 'Через 1–3 месяца' },
    { v: 'half', t: 'Через полгода и позже' },
    { v: 'look', t: 'Пока изучаю рынок' }] };
  var T = TR ? {
    noExact: 'Tam eşleşme yok, en yakınlarını göstereceğiz',
    fit: function (n, all) { return 'Uygun ilan: <b class="num">' + n + ' / ' + all + '</b>'; },
    next: 'İleri', skip: 'Seçmeden ileri', back: 'Geri', time: function (n) { return n + ' soru, yaklaşık bir dakika'; },
    stopped: function (i) { return i + '. soruda kaldınız'; }, resume: 'Devam et', restart: 'Baştan başla',
    qn: function (i, n) { return 'Soru ' + i + ' / ' + n; }, one: 'Tek bir seçenek seçin', many: 'Birden fazla seçebilirsiniz',
    msg: function (sum, picks) { return 'Merhaba! EXEN sitesinde daire seçimini tamamladım.\n' + sum + '\nUygun ilanlar: ' + picks + '\nVideo ve masraf hesabı gönderebilir misiniz?'; },
    vnzh: 'Oturma izni için daire 200.000 $ ve üzeri olmalı. Bütçenizde böyle daire yok, en yakınlarını gösteriyoruz.',
    none: 'Tam eşleşme yok, en yakın seçenekleri gösteriyoruz. Danışmanımız sitede olmayan projeleri de gönderecek.',
    toSea: function (m) { return 'denize ' + m + NB + 'm'; }, ready: 'Seçim hazır',
    head: function (exact, n) { return exact ? 'Size uygun ' + n + ' daire' : 'En yakın seçenekler: ' + n; },
    send: 'Seçimi danışmana gönderin: dairelerden video ve masraf hesabı gönderir. Mesaj metni hazır.',
    optional: 'isteğe bağlı', wa: 'WhatsApp’tan gönder', call: 'Arayın', edit: 'Cevapları değiştir', all: 'Tüm ilanlar'
  } : {
    noExact: 'Точных совпадений нет, покажем ближайшие',
    fit: function (n, all) { return (n === 1 ? 'Подходит' : 'Подходят') + ' <b class="num">' + n + ' из ' + all + '</b>'; },
    next: 'Дальше', skip: 'Дальше без выбора', back: 'Назад', time: function (n) { return n + ' вопросов, около минуты'; },
    stopped: function (i) { return 'Вы остановились на вопросе ' + i; }, resume: 'Продолжить', restart: 'Начать заново',
    qn: function (i, n) { return 'Вопрос ' + i + ' из ' + n; }, one: 'Выберите один вариант', many: 'Можно выбрать несколько',
    msg: function (sum, picks) { return 'Здравствуйте! Прошёл подбор на сайте EXEN.\n' + sum + '\nПодошли объекты: ' + picks + '\nПришлите, пожалуйста, видео и расчёт расходов.'; },
    vnzh: 'Для ВНЖ квартира должна стоить от 200 000 $. В вашем бюджете таких нет, показываем ближайшие.',
    none: 'Точных совпадений нет, показываем самые близкие. Менеджер пришлёт и проекты, которых нет на сайте.',
    toSea: function (m) { return m + NB + 'м до моря'; }, ready: 'Подборка готова',
    head: function (exact, n) { return exact ? 'Подходят ' + n + ' ' + plural(n, 'квартира', 'квартиры', 'квартир') : 'Ближайшие варианты: ' + n; },
    send: 'Отправьте подборку менеджеру: пришлёт видео с объектов и расчёт расходов. Текст сообщения уже готов.',
    optional: 'необязательно', wa: 'Отправить в WhatsApp', call: 'Позвонить', edit: 'Изменить ответы', all: 'Весь каталог'
  };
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
      if (w.indexOf('view') >= 0 && p.view) s += 1;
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
    if (!n) return T.noExact;
    return T.fit(n, LOTS.length);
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
    var next = multi ? '<button type="button" class="btn btn--ink" data-next>' + ((a || []).length ? T.next : T.skip) + I.arr + '</button>'
      : (a ? '<button type="button" class="btn btn--line" data-next>' + T.next + I.arr + '</button>' : '');
    var resume = this.resume ? '<div class="q-resume"><span>' + T.stopped(i + 1) + '</span>' +
      '<span class="q-resume__acts"><button type="button" class="q-link" data-resume>' + T.resume + '</button><span aria-hidden="true">·</span>' +
      '<button type="button" class="q-link" data-restart>' + T.restart + '</button></span></div>' : '';
    return resume + this.head(i + 1, T.qn(i + 1, STEPS.length)) +
      '<h3 class="q-q">' + esc(s.q) + '</h3>' +
      '<p class="q-how">' + (multi ? T.many : T.one) + (s.hint ? '. ' + esc(s.hint) : '') + '</p>' +
      '<div class="q-opts" role="' + (multi ? 'group' : 'radiogroup') + '" aria-label="' + esc(s.q) + '">' + opts + '</div>' +
      '<div class="q-nav">' + (i > 0 ? '<button type="button" class="q-back" data-back>' + I.back + T.back + '</button>' : '<span class="q-time">' + T.time(STEPS.length) + '</span>') + next + '</div>' +
      '<p class="q-count" aria-live="polite">' + this.countLine() + '</p>';
  };
  // The answers reach the manager through WhatsApp, which already carries the visitor's number,
  // so the picks are shown right away instead of being locked behind a contact form.
  Quiz.prototype.message = function (m) {
    return T.msg(summary(this.st.a), m.top.map(function (p) { return p.code + ' (' + eur(p.eur) + ')'; }).join(', '));
  };
  Quiz.prototype.note = function (m) {
    var a = this.st.a, hi = String(a.budget || '').split('-')[1];
    if (a.goal === 'vnzh' && hi && +hi < 180000) return T.vnzh;
    if (!m.exact) return T.none;
    return '';
  };
  Quiz.prototype.doneView = function () {
    var a = this.st.a, m = match(a), n = m.top.length, note = this.note(m);
    var cards = m.top.map(function (p) {
      return '<a class="q-card" href="' + p.href + '"><img src="' + p.img + '" alt="" loading="lazy" decoding="async" width="800" height="600">' +
        '<span class="q-cb"><b>' + esc(p.t) + '</b><span>' + esc(p.dn) + ', ' + T.toSea(p.sea) + '</span><em class="num">' + eur(p.eur) + '</em></span></a>';
    }).join('');
    var when = WHEN.opts.map(function (o) {
      return '<button type="button" class="chip" data-when="' + o.v + '" aria-pressed="' + (a.when === o.v) + '">' + esc(o.t) + '</button>';
    }).join('');
    return '<div class="q-head"><span class="q-n q-ok">' + I.check + T.ready + '</span></div>' +
      '<h3 class="q-q" tabindex="-1">' + T.head(m.exact, n) + '</h3>' +
      (note ? '<p class="q-hint">' + esc(note) + '</p>' : '') +
      '<div class="q-cards">' + cards + '</div>' +
      '<div class="q-send"><p>' + T.send + '</p>' +
      '<div class="q-when" role="group" aria-label="' + WHEN.q + '"><span class="q-when__h">' + WHEN.q + ' <small>' + T.optional + '</small></span>' +
      '<div class="q-chips">' + when + '</div></div>' +
      '<a class="btn btn--wa btn--block" href="' + waHref(this.message(m)) + '" target="_blank" rel="noopener" data-sent>' + I.wa + T.wa + '</a>' +
      '<a class="btn btn--line btn--block" href="tel:+' + DATA.cfg.wa + '">' + I.call + T.call + '</a></div>' +
      '<div class="q-nav"><button type="button" class="q-back" data-back>' + I.back + T.edit + '</button><a class="btn btn--line" href="catalog.html">' + T.all + I.arr + '</a></div>';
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
      var nb = $('[data-next]', this.root); if (nb) nb.firstChild.textContent = arr.length ? T.next : T.skip;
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
    if (inline && !wantsDialog && window.matchMedia('(min-width: 980px)').matches) {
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
