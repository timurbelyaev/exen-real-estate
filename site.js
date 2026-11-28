/* Site behaviour: currency, menu, catalog filters, calculator, gallery, lead forms that open WhatsApp. */
(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const fmt = (n) => Math.round(n).toLocaleString("ru-RU");
  const waHref = (text) => `https://wa.me/${window.EXEN?.cfg?.wa || "905315985770"}?text=${encodeURIComponent(text)}`;
  const objectsWord = (n) => (n % 10 === 1 && n % 100 !== 11 ? "объект" : [2, 3, 4].includes(n % 10) && ![12, 13, 14].includes(n % 100) ? "объекта" : "объектов");

  // Currency: EUR is the listing currency; USD comes from the catalog data (rate on 29.09.2026).
  let cur = "eur";
  try { cur = localStorage.getItem("exen-cur") || "eur"; } catch (e) { /* storage blocked */ }
  const money = (eur, usd, suffix = "") =>
    cur === "usd" ? "$" + fmt(usd) + suffix : fmt(eur) + " €" + suffix;
  function applyCur() {
    $$("[data-eur]").forEach((el) => {
      el.textContent = money(+el.dataset.eur, +el.dataset.usd, el.dataset.suffix || "");
    });
    $$("[data-cur]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.cur === cur)));
  }
  $$("[data-cur]").forEach((b) =>
    b.addEventListener("click", () => {
      cur = b.dataset.cur;
      try { localStorage.setItem("exen-cur", cur); } catch (e) { /* ignore */ }
      applyCur();
    })
  );
  applyCur();

  // Mobile menu
  const menuBtn = $("[data-menu]");
  const nav = $("#site-nav");
  if (menuBtn && nav) {
    const setMenu = (open) => { nav.classList.toggle("is-open", open); menuBtn.setAttribute("aria-expanded", String(open)); };
    menuBtn.addEventListener("click", () => setMenu(!nav.classList.contains("is-open")));
    nav.addEventListener("click", (e) => { if (e.target.closest("a")) setMenu(false); });
    document.addEventListener("click", (e) => { if (nav.classList.contains("is-open") && !nav.contains(e.target) && !menuBtn.contains(e.target)) setMenu(false); });
    document.addEventListener("keydown", (e) => { if (e.key === "Escape" && nav.classList.contains("is-open")) { setMenu(false); menuBtn.focus(); } });
  }

  // Shared listing filter
  const matches = (el, f) => {
    const d = el.dataset;
    if (f.d && f.d.length && !f.d.includes(d.district)) return false;
    if (f.st && f.st !== "any" && d.status !== f.st) return false;
    if (f.beds && f.beds !== "any" && (f.beds === "3" ? +d.beds < 3 : d.beds !== f.beds)) return false;
    if (f.max && +d.price > +f.max) return false;
    if (f.sea && +d.sea > +f.sea) return false;
    if (f.usdmin && +d.usd < +f.usdmin) return false;
    return true;
  };

  // Home: search counter
  const search = $("#home-search");
  if (search) {
    const pool = $$("[data-lot-src] .lot");
    const btnN = $("[data-count]", search);
    const btnW = $("[data-count-word]", search);
    const update = () => {
      const fd = new FormData(search);
      const f = { d: fd.get("d") ? [fd.get("d")] : [], max: fd.get("max"), st: fd.get("st") || "any" };
      const n = pool.filter((el) => matches(el, f)).length;
      btnN.textContent = n;
      if (btnW) btnW.textContent = objectsWord(n);
    };
    search.addEventListener("change", update);
    update();
  }

  // Home: showcase tabs (first 6 matching)
  const tabs = $$("[data-tab]");
  if (tabs.length) {
    const cards = $$("#showcase .lot");
    const rules = { all: {}, ready: { st: "ready" }, build: { st: "build" }, sea: { sea: 200 } };
    const show = (key) => {
      let shown = 0;
      cards.forEach((c) => {
        const ok = matches(c, rules[key]) && shown < 6;
        c.hidden = !ok;
        if (ok) shown++;
      });
      tabs.forEach((t) => t.setAttribute("aria-pressed", String(t.dataset.tab === key)));
    };
    tabs.forEach((t) => t.addEventListener("click", () => show(t.dataset.tab)));
    show("all");
  }

  // Catalog
  const form = $("#filters");
  if (form) {
    const grid = $("#results");
    const cards = $$(".lot", grid);
    const insert = $(".insert", grid);
    const empty = $("#empty");
    const active = $("#active");
    const labels = { tece: "Тедже", davultepe: "Давултепе", tomuk: "Томюк", limonlu: "Лимонлу", ayash: "Аяш" };
    const params = new URLSearchParams(location.search);
    // The address is the source of truth: drop whatever the browser restored on "Back"
    form.reset();
    $$('[name="d"]', form).forEach((i) => (i.checked = false));
    // Preselect from links on the home page
    params.getAll("d").forEach((v) => { const i = form.querySelector(`[name="d"][value="${v}"]`); if (i) i.checked = true; });
    ["st", "beds", "max", "sea", "sort", "usdmin"].forEach((k) => {
      const v = params.get(k);
      if (!v) return;
      const el = form.elements[k];
      if (!el) return;
      // Links from ads or the home search may carry a budget or distance that is not in the list yet.
      if (el.tagName === "SELECT" && /^\d+$/.test(v) && ![...el.options].some((o) => o.value === v)) {
        const o = new Option(k === "max" ? "до " + fmt(v) + " €" : "до " + v + " м", v);
        const after = [...el.options].find((x) => x.value && +x.value > +v);
        el.add(o, after || null);
      }
      el.value = v;
    });
    $$("button[data-district]").forEach((b) => {
      b.addEventListener("click", () => {
        const v = b.dataset.district;
        $$('[name="d"]', form).forEach((i) => { i.checked = v === "all" ? false : i.value === v ? !i.checked : i.checked; });
        run();
      });
    });

    const read = () => {
      const fd = new FormData(form);
      return { d: fd.getAll("d"), st: fd.get("st"), beds: fd.get("beds"), max: fd.get("max"), sea: fd.get("sea"), sort: fd.get("sort"), usdmin: fd.get("usdmin") };
    };
    const sorters = {
      pop: (a, b) => a.dataset.pop - b.dataset.pop,
      cheap: (a, b) => a.dataset.price - b.dataset.price,
      dear: (a, b) => b.dataset.price - a.dataset.price,
      sea: (a, b) => a.dataset.sea - b.dataset.sea,
      ppm: (a, b) => (a.dataset.ppm || 1e9) - (b.dataset.ppm || 1e9),
    };
    const chip = (text, clear) => {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "active-chip";
      b.innerHTML = `${text}<svg class="icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 7l10 10M17 7L7 17"/></svg>`;
      b.setAttribute("aria-label", `Убрать фильтр: ${text}`);
      b.addEventListener("click", () => { clear(); run(); });
      return b;
    };
    function run() {
      const f = read();
      const sorted = cards.slice().sort(sorters[f.sort] || sorters.pop);
      let n = 0;
      sorted.forEach((c) => {
        const ok = matches(c, f);
        c.hidden = !ok;
        if (ok) n++;
        grid.appendChild(c);
      });
      // Keep the consultation insert after the sixth visible card
      const visible = sorted.filter((c) => !c.hidden);
      if (insert) {
        if (visible.length > 6) { visible[5].after(insert); insert.hidden = false; }
        else { insert.hidden = true; }
      }
      $$("[data-found]").forEach((el) => (el.textContent = n));
      $$("[data-found-word]").forEach((el) => (el.textContent = objectsWord(n)));
      const q = new URLSearchParams();
      f.d.forEach((v) => q.append("d", v));
      if (f.st && f.st !== "any") q.set("st", f.st);
      if (f.beds && f.beds !== "any") q.set("beds", f.beds);
      ["max", "sea", "usdmin"].forEach((k) => { if (f[k]) q.set(k, f[k]); });
      if (f.sort && f.sort !== "pop") q.set("sort", f.sort);
      try { history.replaceState(null, "", location.pathname + (q.toString() ? "?" + q : "")); } catch (e) { /* file:// */ }
      empty.classList.toggle("is-on", n === 0);
      $$("button[data-district]").forEach((b) => {
        const v = b.dataset.district;
        b.setAttribute("aria-pressed", String(v === "all" ? f.d.length === 0 : f.d.includes(v)));
      });
      // Active filters
      active.textContent = "";
      let count = 0;
      f.d.forEach((v) => { count++; active.appendChild(chip(labels[v], () => { form.querySelector(`[name="d"][value="${v}"]`).checked = false; })); });
      const add = (name, text) => { count++; active.appendChild(chip(text, () => { form.elements[name].value = ["max", "sea", "usdmin"].includes(name) ? "" : "any"; })); };
      if (f.st && f.st !== "any") add("st", f.st === "ready" ? "Дом сдан" : "Строится");
      if (f.beds && f.beds !== "any") add("beds", f.beds === "3" ? "3+ спальни" : f.beds + (f.beds === "1" ? " спальня" : " спальни"));
      if (f.max) add("max", "до " + fmt(f.max) + " €");
      if (f.sea) add("sea", "до " + f.sea + " м до моря");
      if (f.usdmin) add("usdmin", "для ВНЖ, от " + fmt(f.usdmin) + " $");
      if (count > 1) {
        const all = document.createElement("button");
        all.type = "button";
        all.className = "textlink active-reset";
        all.textContent = "Сбросить все";
        all.addEventListener("click", resetAll);
        active.appendChild(all);
      }
      $$("[data-active-n]").forEach((el) => (el.textContent = count ? `(${count})` : ""));
    }
    form.addEventListener("change", run);
    function resetAll() {
      form.reset();
      form.elements.usdmin.value = "";
      $$('[name="d"]', form).forEach((i) => (i.checked = false));
      run();
    }
    $$("[data-reset]").forEach((b) => b.addEventListener("click", resetAll));
    run();

    // Mobile sheet
    const scrim = $("#scrim");
    const openBtn = $("[data-open-filters]");
    const close = () => { form.classList.remove("is-open"); scrim.hidden = true; openBtn.setAttribute("aria-expanded", "false"); openBtn.focus(); };
    openBtn.addEventListener("click", () => {
      form.classList.add("is-open"); scrim.hidden = false; openBtn.setAttribute("aria-expanded", "true");
      const first = form.querySelector("button, input, select"); if (first) first.focus();
    });
    $$("[data-close-filters]").forEach((b) => b.addEventListener("click", close));
    scrim.addEventListener("click", close);
    document.addEventListener("keydown", (e) => { if (e.key === "Escape" && form.classList.contains("is-open")) close(); });
  }

  // Installment calculator
  const calc = $("#calc-form");
  if (calc) {
    const out = (k) => $(`[data-out="${k}"]`);
    const lot = calc.elements.lot;
    const price = calc.elements.price;
    lot.addEventListener("change", () => { if (lot.value) price.value = lot.value; });
    price.addEventListener("input", () => { lot.value = [...lot.options].some((o) => o.value === price.value) ? price.value : ""; });
    const run = () => {
      const p = Math.max(10000, +price.value || 0);
      const share = +calc.elements.down.value / 100;
      const months = +calc.elements.term.value;
      const down = p * share;
      out("down").textContent = fmt(down) + " €";
      out("rest").textContent = fmt(p - down) + " €";
      out("monthly").textContent = fmt((p - down) / months) + " €";
      out("months").textContent = months;
      out("tapu").textContent = fmt(p * 0.04) + " €";
      out("fees").textContent = fmt(p * 0.01) + "–" + fmt(p * 0.02) + " €";
      out("total").textContent = fmt(p * 1.05) + "–" + fmt(p * 1.06) + " €";
      $(".paybar__tick").style.setProperty("--p", share * 100 + "%");
      const send = $("[data-calc-send]");
      if (send) {
        const lotName = lot.value ? lot.options[lot.selectedIndex].text : "своя сумма";
        send.href = waHref(`Здравствуйте! Посчитал(а) рассрочку на сайте EXEN.\nОбъект: ${lotName}\nСтоимость: ${fmt(p)} €\nПервый взнос: ${share * 100}% (${fmt(down)} €)\nСрок: ${months} мес., платёж около ${fmt((p - down) / months)} € в месяц\nПришлите, пожалуйста, точный график.`);
      }
    };
    price.addEventListener("blur", () => { if (+price.value < 10000) { price.value = 10000; run(); } });
    calc.addEventListener("input", run);
    calc.addEventListener("change", run);
    run();
  }

  // Gallery: thumbnails, arrows, keyboard arrows, swipe
  const main = $("#gallery-main");
  if (main) {
    const thumbs = $$("[data-src]");
    const counter = $("#gallery-count");
    let at = 0;
    const show = (i) => {
      at = (i + thumbs.length) % thumbs.length;
      const t = thumbs[at];
      main.src = t.dataset.src;
      counter.textContent = `${at + 1} / ${thumbs.length}`;
      thumbs.forEach((x) => x.setAttribute("aria-current", String(x === t)));
    };
    thumbs.forEach((t, i) => t.addEventListener("click", () => show(i)));
    $$("[data-gal]").forEach((b) => b.addEventListener("click", () => show(at + +b.dataset.gal)));
    const fig = main.closest("figure");
    const full = (on) => {
      fig.classList.toggle("is-full", on);
      document.documentElement.classList.toggle("is-locked", on);
      if (on) fig.focus();
    };
    main.addEventListener("click", () => full(!fig.classList.contains("is-full")));
    $$("[data-gal-close]").forEach((b) => b.addEventListener("click", () => full(false)));
    fig.addEventListener("keydown", (e) => {
      if (e.key === "ArrowRight") show(at + 1);
      if (e.key === "ArrowLeft") show(at - 1);
      if (e.key === "Escape") full(false);
      if (e.key === "Enter" && e.target === fig) full(true);
    });
    let x0 = null;
    fig.addEventListener("touchstart", (e) => { x0 = e.touches[0].clientX; }, { passive: true });
    fig.addEventListener("touchend", (e) => {
      if (x0 === null) return;
      const dx = e.changedTouches[0].clientX - x0;
      if (Math.abs(dx) > 40) show(at + (dx < 0 ? 1 : -1));
      x0 = null;
    });
  }

  // Lead forms: build the message and open WhatsApp in one tap; WhatsApp carries the visitor's number.
  $$("form[data-lead]").forEach((f) => f.addEventListener("submit", (e) => {
    e.preventDefault();
    const val = (k) => (f.elements[k] ? (f.elements[k].value || "").trim() : "");
    const lot = f.dataset.lot ? (window.EXEN?.lots || []).find((x) => x.code === f.dataset.lot) : null;
    const lines = [
      lot ? `Здравствуйте! Хочу посмотреть квартиру: код ${lot.code}, ${lot.t}.` : "Здравствуйте! Подберите, пожалуйста, квартиру в Мерсине.",
      val("how") ? `Как смотреть: ${val("how")}` : "",
      val("goal") ? `Для чего: ${val("goal")}` : "",
      val("name") ? `Меня зовут ${val("name")}.` : "",
      val("ch") === "Позвоните мне" ? "Удобнее, если перезвоните на этот номер." : "",
    ].filter(Boolean);
    const href = waHref(lines.join("\n"));
    $("[data-wa-send]", f).href = href;
    window.open(href, "_blank", "noopener");
    f.classList.add("is-sent");
    f.addEventListener("change", () => f.classList.remove("is-sent"), { once: true });
    $(".form__done", f).focus();
  }));

  // Object page: the bottom bar's "Записаться" jumps to the viewing form.
  $$("[data-focus-view]").forEach((a) => a.addEventListener("click", (e) => {
    const input = $("#view-form input:checked") || $("#view-form input");
    if (!input) return;
    e.preventDefault();
    input.closest("form").scrollIntoView({ block: "center" });
    input.focus({ preventScroll: true });
  }));
})();
