// Playground, Sentence tab: draw zimankit.parse() as a dependency diagram and explain whatever is clicked.

// The reader's choice for a contested Sorani form (guide.html#person-order), shared by every tool and kept in this browser.
window.zkPersonOrder = (function () {
  const KEY = "zimankit-person-order";
  const choices = [["both", "Accept both orders"], ["agent_last", "Agent last: گرتمی “he caught me”"], ["agent_first", "Agent first: گرتیم “he caught me”"], ["agent_last_3sg", "Agent last for he/she only: گرتمی, but گرتیانم “they caught me”"]];
  const bound = [];
  function get() {
    let v = "both";
    try { v = localStorage.getItem(KEY) || "both"; } catch (e) { /* storage blocked */ }
    return choices.some(([c]) => c === v) ? v : "both";
  }
  function bind(select, onChange) {
    select.value = get();
    bound.push(select);
    select.addEventListener("change", () => {
      try { localStorage.setItem(KEY, select.value); } catch (e) { /* storage blocked */ }
      bound.forEach((s) => { if (s !== select && s.isConnected) s.value = select.value; });
      onChange();
    });
  }
  return { choices, get, bind };
})();

(function () {
  // Example sentences by topic: [language, sentence, translation]. Every one is parsed in tests/test_site.py.
  const TOPICS = [
    ["Everyday", [
      ["kmr", "Jina min nan dixwe.", "My wife eats bread."],
      ["kmr", "Ez diçim dibistanê.", "I go to school."],
      ["kmr", "Ez û tu diçin bajêr.", "You and I go to the city."],
      ["kmr", "Zarok li baxçe dilîzin.", "The children play in the garden. A bare noun can be singular or plural."],
      ["ckb", "باوکم نان دەخوات.", "My father eats bread."],
      ["ckb", "من دەچمە ماڵەوە.", "I go home."],
      ["ckb", "من و تۆ دەچینە بازاڕ.", "You and I go to the market."],
      ["ckb", "ئێوە بە کوردی قسە دەکەن.", "You speak Kurdish. قسە کردن is a compound verb."],
    ]],
    ["To be", [
      ["kmr", "Navê min Rojda ye.", "My name is Rojda. After a vowel the copula is ye."],
      ["kmr", "Navê min Dilêr e.", "My name is Dilêr. After a consonant the copula is e."],
      ["kmr", "Ez mamoste me.", "I am a teacher."],
      ["kmr", "Tu çawa yî?", "How are you?"],
      ["kmr", "Bajar mezin e.", "The city is big."],
      ["ckb", "ئەو پیاوە باشە.", "That man is good. The copula -ە is joined to باش."],
      ["ckb", "ئەم ماڵە گەورەیە.", "This house is big."],
      ["ckb", "ئێمە مامۆستاین.", "We are teachers."],
      ["ckb", "هاوڕێکەم پزیشکە.", "My friend is a doctor."],
    ]],
    ["Past tense", [
      ["kmr", "Min pirtûka nû li dibistanê xwend.", "I read the new book at school."],
      ["kmr", "Min tu dîtî.", "I saw you. The past of a transitive verb agrees with the object."],
      ["kmr", "Wê nameyek nivîsî.", "She wrote a letter. The agent wê is in the oblique case."],
      ["kmr", "Ew hat malê.", "He came home. An intransitive verb agrees with its subject."],
      ["ckb", "کوڕەکە کتێبێکی نوێی لە قوتابخانە خوێندەوە.", "The boy read a new book at school."],
      ["ckb", "ئەو نامەیەکی نووسی.", "She wrote a letter."],
      ["ckb", "نانم خوارد.", "I ate bread. The agent is the clitic -م on the object."],
      ["ckb", "گرتمیان.", "They caught me with the agent last; گرتیانم puts it first. Set the person-marker order."],
    ]],
    ["Places and possession", [
      ["kmr", "Mala me li gund e.", "Our house is in the village."],
      ["kmr", "Keçik li malê ye.", "The girl is at home."],
      ["kmr", "Ez ji Amedê me.", "I am from Amed."],
      ["kmr", "Hevalê min doktor e.", "My friend is a doctor. Ezafe -ê joins heval and min."],
      ["kmr", "Pirtûka sor li ser maseyê ye.", "The red book is on the table."],
      ["ckb", "کتێبی من لەسەر مێزەکەیە.", "My book is on the table. Ezafe -ی joins کتێب and من."],
      ["ckb", "کچەکە لە ماڵەوەیە.", "The girl is at home."],
      ["ckb", "ئەوان چوون بۆ بازاڕ.", "They went to the market."],
    ]],
    ["Mistakes to fix", [
      ["kmr", "Navê min rojdae.", "A mistake on purpose: the copula is written apart, and after a vowel it is ye."],
      ["kmr", "Navê min Rojda e.", "A mistake on purpose: after a vowel the copula is ye."],
      ["kmr", "Ez mamoste ne.", "A mistake on purpose: ne is the plural copula; ez takes me."],
      ["kmr", "Min tu dîtim.", "A mistake on purpose: the verb should agree with the object “tu”."],
      ["kmr", "Ez te dibîne.", "A mistake on purpose: the present verb agrees with the subject “ez”."],
      ["kmr", "Ez hatin.", "A mistake on purpose: an intransitive verb agrees with its subject."],
    ]],
  ];
  const EXAMPLES = TOPICS.flatMap(([, list]) => list);
  const LANGS = [["en", "English"], ["kmr", "Kurmanji"], ["ckb", "Sorani"]];
  const LABELS_KEY = "zimankit-diagram-labels";
  let langs = (function () { // the languages of the labels, in this order, at least one
    let v = ["en"];
    try { v = JSON.parse(localStorage.getItem(LABELS_KEY)) || v; } catch (e) { /* storage blocked */ }
    v = LANGS.map(([k]) => k).filter((k) => Array.isArray(v) && v.includes(k));
    return v.length ? v : ["en"];
  })();
  let topic = 0;
  let langChoice = ""; // "" detects from the script
  const GROUP = {
    root: "root", nsubj: "nsubj", "nsubj:pass": "nsubj", obj: "obj", obl: "obl", case: "case", amod: "mod", nmod: "mod", "nmod:poss": "mod",
    det: "det", nummod: "det", conj: "conj", cc: "conj", advmod: "adv", aux: "fn", cop: "fn", mark: "fn", punct: "fn", dep: "fn", "compound:prt": "fn", "compound:lvc": "fn", advcl: "conj", ccomp: "conj", "acl:relcl": "conj",
  };
  const SVG = "http://www.w3.org/2000/svg";
  const $ = (id) => document.getElementById(id);
  let py = null;
  let parsed = null;
  let selected = null; // a word id
  let filter = null; // a relation name
  let timer = null;

  function el(name, attrs, parent, text) {
    const e = document.createElementNS(SVG, name);
    Object.entries(attrs || {}).forEach(([k, v]) => e.setAttribute(k, v));
    if (text !== undefined) e.textContent = text;
    if (parent) parent.append(e);
    return e;
  }
  function html(tag, cls, parent, text) {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) { e.textContent = text; e.dir = "auto"; }
    if (parent) parent.append(e);
    return e;
  }
  const fontStack = () => `Manrope, ${getComputedStyle(document.documentElement).getPropertyValue("--rtl-font").trim() || "Sahel"}, sans-serif`;
  const ctx = document.createElement("canvas").getContext("2d");
  function width(text, font) { ctx.font = font; return ctx.measureText(text).width; }
  const groupOf = (w) => "g-" + (GROUP[w.deprel] || "fn");
  // The relation's name in each chosen language that has one (English when none has), and the word class
  // in every chosen language, "" where there is no term, so the rows line up under the words.
  const terms = (w, key, fallback) => (w[key] || {}).en !== undefined ? w[key] : { en: fallback };
  const lines = (w) => {
    const t = terms(w, "relation_terms", w.relation);
    const out = langs.filter((l) => t[l]).map((l) => ({ lang: l, text: t[l] }));
    return out.length ? out : [{ lang: "en", text: w.relation }];
  };
  const posLines = (w) => { const t = terms(w, "pos_terms", w.pos_name); return langs.map((l) => ({ lang: l, text: t[l] || "" })); };
  const label = (w) => lines(w).map((x) => x.text).join(" · ");
  const LH = 15; // the step between the lines of a label
  const labelFont = (l) => (l === "en" ? "700 13px " : "600 13px ") + fontStack();
  const byId = (id) => parsed.tokens[id - 1];
  const dependents = (w) => parsed.tokens.filter((d) => d.head === w.id);

  // Word and arrow positions, in diagram units. The page and the image export both draw from this.
  function geometry(opts) {
    const { gap = 26 } = opts || {}; // the export tightens the columns and raises the arrows to fit its format
    const labelH = 18 + LH * (langs.length - 1); // the tallest label
    const step = Math.max((opts && opts.step) || 36, labelH + 18);
    const labelW = (w) => Math.max(...lines(w).map((x) => width(x.text, labelFont(x.lang))));
    const toks = parsed.tokens;
    const rtl = parsed.lang === "ckb";
    const arcs = toks.filter((w) => w.head > 0 && w.upos !== "PUNCT");
    const font = fontStack();

    // columns: wide enough for the word, its class and form, and for the label of a one-step arrow
    const cols = toks.map((w) => Math.max(
      width(w.text, `700 20px ${font}`), ...posLines(w).map((x) => width(x.text, `500 12px ${font}`)),
      w.segmentation !== w.text ? width(w.segmentation, `12px ${font}`) : 0, 34) + gap);
    const centre = [];
    let x = 10;
    cols.forEach((c) => { centre.push(x + c / 2); x += c; });
    arcs.filter((a) => Math.abs(a.id - a.head) === 1).forEach((a) => {
      const i = Math.min(a.id, a.head) - 1;
      const need = labelW(a) + gap - 4 - (centre[i + 1] - centre[i]);
      if (need > 0) for (let k = i + 1; k < centre.length; k++) centre[k] += need;
      if (need > 0) x += need;
    });
    const total = x + 10;
    const px = (id) => (rtl ? total - centre[id - 1] : centre[id - 1]);

    // levels: an arrow goes above every arrow it overlaps
    const span = (a) => [Math.min(a.id, a.head), Math.max(a.id, a.head)];
    const level = {};
    [...arcs].sort((a, b) => Math.abs(a.id - a.head) - Math.abs(b.id - b.head)).forEach((a) => {
      const [lo, hi] = span(a);
      let l = 1;
      arcs.forEach((b) => {
        if (level[b.id] === undefined || b === a) return;
        const [c, d] = span(b);
        if (c < hi && lo < d) l = Math.max(l, level[b.id] + 1);
      });
      level[a.id] = l;
    });
    const maxLevel = Math.max(0, ...Object.values(level));
    const rise = (l) => 24 + l * step;
    const top = 6 + labelH + 8; // below the root's label
    const y0 = rise(maxLevel) + labelH * 1.5 + 17;

    // ports: arrows meeting at a word fan out, the longest nearest the middle
    const port = {};
    toks.forEach((w) => {
      const here = arcs.filter((a) => a.id === w.id || a.head === w.id);
      [-1, 1].forEach((side) => {
        const other = (a) => (a.id === w.id ? px(a.head) : px(a.id));
        here.filter((a) => Math.sign(other(a) - px(w.id)) === side)
          .sort((a, b) => Math.abs(other(a) - px(w.id)) - Math.abs(other(b) - px(w.id))).reverse()
          .forEach((a, i) => { port[a.id + (a.id === w.id ? "d" : "h")] = side * Math.min(4 + i * 7, 22); });
      });
    });
    const rows = langs.length - 1;
    const posY = (k) => y0 + 47 + LH * k;
    return { toks, rtl, arcs, cols, total, px, level, rise, y0, port, maxLevel, labelH, top, posY, segY: posY(rows) + 19,
      boxH: (seg) => 60 + LH * rows + (seg ? 18 : 0), height: y0 + 92 + LH * rows, lines, posLines, labelW,
      root: toks.find((w) => w.head === 0) };
  }

  function draw() {
    const box = $("s-diagram");
    box.replaceChildren();
    const toks = parsed.tokens;
    if (!toks.length) return;
    const g0 = geometry();
    const { rtl, arcs, cols, total, px, level, rise, y0, port, labelH, top, height } = g0;

    // a label: one line per chosen language, centred on (x, cy); English in the relation's colour
    const tag = (parent, w, x, cy) => {
      const ls = lines(w);
      const h = 18 + LH * (ls.length - 1);
      const lw = g0.labelW(w) + 10;
      el("rect", { x: x - lw / 2, y: cy - h / 2, width: lw, height: h, rx: 4 }, parent);
      ls.forEach((l, k) => el("text", { class: "l-" + l.lang, x, y: cy - h / 2 + 13 + LH * k, dir: l.lang === "ckb" ? "rtl" : "ltr" }, parent, l.text));
      return lw;
    };
    const svg = el("svg", { width: total, height, viewBox: `0 0 ${total} ${height}`, role: "group" }, box);
    arcs.forEach((a) => {
      const xd = px(a.id) + port[a.id + "d"];
      const xh = px(a.head) + port[a.id + "h"];
      const h = rise(level[a.id]);
      const y = y0 - 2;
      const d = `M${xh} ${y} C${xh} ${y - h * 1.33},${xd} ${y - h * 1.33},${xd} ${y - 7}`;
      const g = el("g", { class: `edge ${groupOf(a)}`, "data-dep": a.id, "data-head": a.head, "data-rel": a.relation }, svg);
      el("path", { class: "arc", d }, g);
      el("path", { class: "tip", d: `M${xd - 5} ${y - 8} L${xd + 5} ${y - 8} L${xd} ${y} Z` }, g);
      el("path", { class: "hit", d }, g);
      tag(el("g", { class: "lab" }, g), a, (xd + xh) / 2, y - h);
      g.addEventListener("click", (e) => { e.stopPropagation(); choose(a.id); });
    });

    const root = toks.find((w) => w.head === 0);
    if (root) {
      const g = el("g", { class: `edge ${groupOf(root)}`, "data-dep": root.id, "data-head": root.id, "data-rel": root.relation }, svg);
      const from = top - 6; // just below the root's label
      el("path", { class: "arc", d: `M${px(root.id)} ${from} V${y0 - 9}` }, g);
      el("path", { class: "tip", d: `M${px(root.id) - 5} ${y0 - 10} L${px(root.id) + 5} ${y0 - 10} L${px(root.id)} ${y0 - 2} Z` }, g);
      el("path", { class: "hit", d: `M${px(root.id)} ${from} V${y0 - 9}` }, g);
      const lw = g0.labelW(root) + 10;
      const lx = Math.min(Math.max(px(root.id), lw / 2 + 2), total - lw / 2 - 2);
      tag(el("g", { class: "lab" }, g), root, lx, 6 + (18 + LH * (lines(root).length - 1)) / 2);
      g.addEventListener("click", (e) => { e.stopPropagation(); choose(root.id); });
    }

    toks.forEach((w, i) => {
      const cx = px(w.id);
      const seg = w.segmentation !== w.text;
      const wrong = (parsed.issues || []).some((x) => w.id >= x.start && w.id <= x.end);
      const g = el("g", { class: `w ${groupOf(w)}${wrong ? " err" : ""}`, tabindex: 0, role: "button", "data-id": w.id,
        "aria-label": `${w.text}: ${label(w)}, ${posLines(w).map((x) => x.text).filter(Boolean).join(" · ")}${wrong ? ", possible mistake" : ""}` }, svg);
      el("rect", { x: cx - cols[i] / 2 + 3, y: y0 + 2, width: cols[i] - 6, height: g0.boxH(seg), rx: 8 }, g);
      el("text", { class: "t", x: cx, y: y0 + 28 }, g, w.text);
      posLines(w).forEach((x, k) => { if (x.text) el("text", { class: "p l-" + x.lang, x: cx, y: g0.posY(k), dir: x.lang === "ckb" ? "rtl" : "ltr" }, g, x.text); });
      if (seg) el("text", { class: "s", x: cx, y: g0.segY }, g, w.segmentation);
      g.addEventListener("click", (e) => { e.stopPropagation(); choose(w.id); revealPanel(); });
      g.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") { e.preventDefault(); choose(w.id); }
        const step = { ArrowRight: rtl ? -1 : 1, ArrowLeft: rtl ? 1 : -1 }[e.key];
        if (step) {
          e.preventDefault();
          const next = svg.querySelector(`.w[data-id="${w.id + step}"]`);
          if (next) { next.focus(); choose(w.id + step); }
        }
        if (e.key === "Escape") choose(null);
      });
    });
    svg.addEventListener("click", () => choose(null));
    if (rtl) box.scrollLeft = box.scrollWidth;
    $("s-hint").hidden = box.scrollWidth <= box.clientWidth + 2;
    paint();
  }

  // Dim what is not related to the selected word or relation.
  function paint() {
    const svg = $("s-diagram").querySelector("svg");
    if (!svg) return;
    const onWord = new Set();
    const hot = (e) => {
      const dep = +e.dataset.dep;
      const head = +e.dataset.head;
      if (selected !== null) return dep === selected || head === selected;
      if (filter !== null) return e.dataset.rel === filter;
      return true;
    };
    svg.querySelectorAll(".edge").forEach((e) => {
      const on = hot(e);
      e.classList.toggle("dim", !on);
      if (on) { onWord.add(+e.dataset.dep); onWord.add(+e.dataset.head); }
    });
    svg.querySelectorAll(".w").forEach((w) => {
      const id = +w.dataset.id;
      const free = selected === null && filter === null;
      const self = id === selected || (filter !== null && byId(id).relation === filter);
      w.classList.toggle("dim", !(free || self || onWord.has(id)));
      w.classList.toggle("sel", id === selected);
    });
    $("s-reset").hidden = selected === null && filter === null;
    document.querySelectorAll("#s-words tr[data-id]").forEach((r) => r.classList.toggle("sel", +r.dataset.id === selected));
    document.querySelectorAll("#s-legend button").forEach((b) => b.setAttribute("aria-pressed", b.dataset.rel === filter ? "true" : "false"));
  }

  function chipFor(w, rel) {
    const b = html("button", "chip " + groupOf(w));
    b.type = "button";
    html("span", "", b, w.text);
    if (rel) html("small", "", b, rel);
    b.addEventListener("click", () => choose(w.id));
    return b;
  }
  function row(dl, term, build) {
    html("dt", "", dl, term);
    const dd = html("dd", "", dl);
    build(dd);
  }

  function overview() {
    const panel = $("s-panel");
    panel.className = "s-panel";
    panel.replaceChildren();
    html("p", "role", panel, parsed.lang === "ckb" ? "Sorani (Central Kurdish), read from right to left" : "Kurmanji (Northern Kurdish), read from left to right");
    const dl = html("dl", "", panel);
    if (parsed.order) row(dl, "Word order", (d) => { d.textContent = parsed.order; });
    const al = parsed.alignment;
    if (al && al.alignment) {
      row(dl, "Alignment", (d) => {
        d.textContent = al.alignment === "ergative"
          ? "Ergative: the verb is past and transitive, so the agent takes the oblique case and the verb agrees with the object."
          : "Accusative: the subject is in the direct case and the verb agrees with it.";
      });
      if (al.agreement_ok === false) row(dl, "Agreement", (d) => { d.textContent = "Problem: " + al.notes.join("; ") + "."; });
      if (al.agreement_ok === true) row(dl, "Agreement", (d) => { d.textContent = `The verb agrees with the ${al.controller}.`; });
    }
    row(dl, "Next", (d) => { d.textContent = "Click any word, arrow or colour to see what it does in the sentence."; });
    parsed.notes.forEach((n) => row(dl, "Note", (d) => { d.textContent = n; }));
    panel.append(window.zkLearn.section(window.zkLearn.forWord(parsed.tokens.find((w) => w.head === 0), parsed), "Learn more about this sentence"));
  }

  function backButton(panel) {
    const b = html("button", "btn small back", panel, "Back to the whole sentence");
    b.type = "button";
    b.addEventListener("click", () => choose(null));
  }

  function explainWord(w) {
    const panel = $("s-panel");
    panel.className = "s-panel " + groupOf(w);
    panel.replaceChildren();
    html("h3", "", panel, w.text);
    const role = html("p", "role", panel);
    role.append(w.relation.charAt(0).toUpperCase() + w.relation.slice(1));
    if (w.kurdish) { role.append(" · "); html("span", "ku", role, w.kurdish); }
    html("p", "", panel, w.meaning.charAt(0).toUpperCase() + w.meaning.slice(1) + ".");
    const dl = html("dl", "", panel);
    row(dl, "Names", (d) => LANGS.forEach(([l, name]) => {
      const rel = terms(w, "relation_terms", w.relation)[l];
      const cls = terms(w, "pos_terms", w.pos_name)[l];
      if (!rel && !cls) return;
      const c = html("span", "chip l-" + l, d);
      html("small", "", c, name);
      html("span", "", c, [rel, cls].filter(Boolean).join(" · "));
    }));
    row(dl, "Position", (d) => { d.textContent = w.position; });
    row(dl, "Depends on", (d) => {
      if (w.head) d.append(chipFor(byId(w.head), byId(w.head).relation));
      else d.textContent = "Nothing: this is the head of the sentence.";
    });
    const deps = dependents(w);
    if (deps.length) row(dl, "Its dependents", (d) => deps.forEach((x) => d.append(chipFor(x, x.relation))));
    if (w.upos !== "PUNCT") {
      row(dl, "Dictionary form", (d) => { d.textContent = w.lemma; });
      const parts = w.segmentation.split("+");
      const tags = w.gloss.split("+");
      if (parts.length > 1 && parts.length === tags.length) {
        row(dl, "Parts", (d) => parts.forEach((m, i) => {
          const c = html("span", "chip", d);
          html("span", "", c, m);
          html("small", "", c, tags[i]);
        }));
      }
      const feats = Object.entries(w.features).filter(([k]) => !["past_stem", "present_stem"].includes(k));
      if (feats.length) {
        row(dl, "Features", (d) => feats.forEach(([k, v]) => {
          const c = html("span", "chip", d);
          html("small", "", c, k);
          html("span", "", c, String(v).replaceAll("|", " / "));
        }));
      }
    }
    row(dl, "Explanation", (d) => { d.textContent = w.detail; });
    panel.append(window.zkLearn.section(window.zkLearn.forWord(w, parsed), "Learn more about this"));
    backButton(panel);
  }

  function explainRelation(name) {
    const words = parsed.tokens.filter((w) => w.relation === name);
    const panel = $("s-panel");
    panel.className = "s-panel " + groupOf(words[0]);
    panel.replaceChildren();
    html("h3", "", panel, name.charAt(0).toUpperCase() + name.slice(1));
    html("p", "", panel, words[0].meaning.charAt(0).toUpperCase() + words[0].meaning.slice(1) + ".");
    const dl = html("dl", "", panel);
    row(dl, "In this sentence", (d) => words.forEach((w) => d.append(chipFor(w, w.head ? "→ " + byId(w.head).text : ""))));
    panel.append(window.zkLearn.section(window.zkLearn.forWord(words[0], parsed), "Learn more about this"));
    backButton(panel);
  }

  function wordTable() {
    const box = $("s-words");
    box.replaceChildren();
    const wrap = html("div", "table-wrap", box);
    const t = html("table", "", wrap);
    const head = html("tr", "", t);
    ["Word", "Role", "Depends on"].forEach((x) => { html("th", "", head, x).scope = "col"; });
    parsed.tokens.filter((w) => w.upos !== "PUNCT").forEach((w) => {
      const tr = html("tr", groupOf(w), t);
      tr.dataset.id = w.id;
      const first = html("td", "", tr);
      const b = html("button", "w-text", first, w.text);
      b.type = "button";
      b.setAttribute("aria-label", `${w.text}: ${w.relation}`);
      const rel = html("span", "w-rel", html("td", "", tr));
      html("i", "", rel);
      rel.append(w.relation);
      html("td", "w-head", tr, w.head ? byId(w.head).text : "–");
      tr.addEventListener("click", () => { choose(w.id); revealPanel(); });
    });
  }

  // On a narrow screen the explanation sits above the table, so bring it into view.
  function revealPanel() {
    if (!window.matchMedia("(max-width: 900px)").matches) return;
    const calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    $("s-panel").scrollIntoView({ behavior: calm ? "auto" : "smooth", block: "nearest" });
  }

  function state(iconSvg, text) {
    const box = $("s-diagram");
    box.innerHTML = '<div class="diagram-state"></div>';
    const st = box.firstChild;
    if (iconSvg) st.innerHTML = iconSvg;
    html("span", "", st, text);
    $("s-hint").hidden = true;
  }

  function clearDetails() {
    $("s-legend").replaceChildren();
    $("s-words").replaceChildren();
    $("s-panel").replaceChildren();
    $("s-panel").className = "s-panel";
    $("s-panel").hidden = true;
  }

  function choose(id) {
    selected = id;
    filter = null;
    paint();
    if (id === null) overview(); else explainWord(byId(id));
  }

  function legend() {
    const box = $("s-legend");
    box.replaceChildren();
    const seen = new Map();
    parsed.tokens.forEach((w) => { if (w.upos !== "PUNCT" && !seen.has(w.relation)) seen.set(w.relation, w); });
    seen.forEach((w, name) => {
      const b = html("button", groupOf(w), box);
      b.type = "button";
      b.dataset.rel = name;
      html("i", "", b);
      b.append(name);
      b.addEventListener("click", () => {
        const on = filter !== name;
        selected = null;
        filter = on ? name : null;
        paint();
        if (on) explainRelation(name); else overview();
      });
    });
  }

  // Possible mistakes (Parse.issues) with the corrected sentence; a click on a suggestion analyses it.
  function check() {
    const box = $("s-check");
    box.replaceChildren();
    const issues = (parsed && parsed.issues) || [];
    box.hidden = !issues.length;
    if (!issues.length) return;
    html("p", "s-check-title", box, issues.length > 1 ? "These may be mistakes" : "This may be a mistake");
    const ul = html("ul", "", box);
    issues.forEach((x) => html("li", "", ul, x.message));
    const fix = html("p", "s-check-fix", box, "Did you mean");
    const offer = (text) => {
      const b = html("button", "btn small", fix, text);
      b.type = "button";
      b.addEventListener("click", () => { $("s-input").value = text; render(); });
    };
    offer(parsed.correction);
    issues.forEach((x) => { if (x.alternative_sentence) { html("span", "", fix, "or"); offer(x.alternative_sentence); } });
  }

  // The language the parse used, and the Sorani-only person-marker option.
  function detected() {
    const l = parsed && parsed.lang;
    const badge = $("s-detected");
    badge.textContent = l ? (langChoice ? "" : "Detected: ") + (l === "ckb" ? "Sorani, right to left" : "Kurmanji, left to right") : "";
    badge.className = "s-detected" + (l ? " l-" + l : "");
    $("s-order-box").hidden = l !== "ckb" && langChoice !== "ckb";
  }

  function examples() {
    const box = $("s-examples");
    box.replaceChildren();
    document.querySelectorAll("#s-topics button").forEach((b, i) => {
      b.setAttribute("aria-selected", i === topic ? "true" : "false");
      b.tabIndex = i === topic ? 0 : -1;
    });
    const list = TOPICS[topic][1];
    [["kmr", "Kurmanji"], ["ckb", "Sorani"]].forEach(([l, name]) => {
      const group = html("div", "ex-group l-" + l, box);
      html("span", "", group, name);
      const mine = list.filter(([x]) => x === l);
      if (!mine.length) html("em", "ex-none", group, "No Sorani examples in this topic yet: the mistake check covers Kurmanji.");
      mine.forEach(([, sentence, gloss]) => {
        const b = html("button", "", group);
        b.type = "button";
        html("span", "ex-s", b, sentence);
        html("small", "ex-t", b, gloss.split(/(?<=\.) /)[0]);
        b.title = gloss;
        b.addEventListener("click", () => { $("s-input").value = sentence; render(); });
      });
    });
    box.setAttribute("aria-labelledby", "s-topic-" + topic);
  }

  function render() {
    if (!py) return;
    const text = $("s-input").value.trim();
    selected = null;
    filter = null;
    const known = EXAMPLES.find(([, x]) => x === text);
    $("s-trans").textContent = known ? known[2] : "";
    $("s-clear").hidden = !text;
    if (!text) {
      parsed = null;
      check();
      conllu();
      clearDetails();
      detected();
      state("", "Type a sentence above, or pick an example.");
      document.dispatchEvent(new Event("zk-parsed"));
      return;
    }
    try {
      py.globals.set("S_TEXT", text);
      py.globals.set("S_LANG", langChoice);
      py.globals.set("S_ORDER", $("s-order").value);
      parsed = JSON.parse(py.runPython(`
import json, zimankit
json.dumps(zimankit.parse(S_TEXT, S_LANG or None, S_ORDER).to_dict(), ensure_ascii=False)
`));
    } catch (e) {
      parsed = null;
      check();
      conllu();
      clearDetails();
      detected();
      state("", "This sentence could not be analysed. Please try another one, or tell us about it.");
      document.dispatchEvent(new Event("zk-parsed"));
      return;
    }
    detected();
    check();
    conllu();
    $("s-panel").hidden = false;
    draw();
    legend();
    wordTable();
    overview();
    paint();
    document.dispatchEvent(new Event("zk-parsed"));
  }

  // The same parse as CoNLL-U (Parse.to_conllu), optionally with Sorani clitics as multiword tokens.
  function conllu() {
    const split = $("s-split").checked;
    $("s-agent").disabled = !split;
    if (!py || !parsed) { $("s-conllu-out").textContent = ""; return; }
    try {
      py.globals.set("S_SPLIT", split);
      py.globals.set("S_AGENT", $("s-agent").value);
      $("s-conllu-out").textContent = py.runPython(`
import zimankit
zimankit.parse(S_TEXT, S_LANG or None, S_ORDER).to_conllu(S_SPLIT, S_AGENT)
`);
    } catch (e) {
      $("s-conllu-out").textContent = "# This sentence could not be written as CoNLL-U.";
    }
  }

  function downloadConllu() {
    const text = $("s-conllu-out").textContent;
    if (!text) return;
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([text], { type: "text/plain;charset=utf-8" }));
    a.download = "sentence.conllu";
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  }

  window.zkSentence = {
    current: () => parsed,
    geometry,
    fontStack,
    label,
    groupOf: (w) => GROUP[w.deprel] || "fn",
    lines,
    posLines,
    langs: () => langs.slice(),
    translation: () => { const k = parsed && EXAMPLES.find(([, x]) => x === $("s-input").value.trim()); return k ? k[2] : ""; },
    init() {
      document.addEventListener("zk-font", () => { if (parsed) { draw(); legend(); wordTable(); paint(); } });
      TOPICS.forEach(([name], i) => {
        const b = html("button", "", $("s-topics"), name);
        b.type = "button";
        b.id = "s-topic-" + i;
        b.setAttribute("role", "tab");
        b.setAttribute("aria-controls", "s-examples");
        b.addEventListener("click", () => { topic = i; examples(); });
        b.addEventListener("keydown", (e) => {
          const step = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
          if (!step) return;
          e.preventDefault();
          topic = (topic + step + TOPICS.length) % TOPICS.length;
          examples();
          $("s-topic-" + topic).focus();
        });
      });
      $("s-examples").setAttribute("role", "tabpanel");
      examples();
      document.querySelectorAll("#s-lang button").forEach((b) => b.addEventListener("click", () => {
        langChoice = b.dataset.lang;
        document.querySelectorAll("#s-lang button").forEach((x) => x.setAttribute("aria-checked", x === b ? "true" : "false"));
        render();
      }));
      const showLabels = () => document.querySelectorAll("#s-labels button").forEach((b) => b.setAttribute("aria-pressed", langs.includes(b.dataset.lang) ? "true" : "false"));
      document.querySelectorAll("#s-labels button").forEach((b) => b.addEventListener("click", () => {
        const l = b.dataset.lang;
        const next = langs.includes(l) ? langs.filter((x) => x !== l) : LANGS.map(([k]) => k).filter((k) => k === l || langs.includes(k));
        if (!next.length) return; // keep at least one language
        langs = next;
        try { localStorage.setItem(LABELS_KEY, JSON.stringify(langs)); } catch (e) { /* storage blocked */ }
        showLabels();
        if (parsed) { draw(); if (selected !== null) explainWord(byId(selected)); }
        document.dispatchEvent(new Event("zk-parsed"));
      }));
      showLabels();
      $("s-clear").addEventListener("click", () => { $("s-input").value = ""; render(); $("s-input").focus(); });
      $("s-reset").addEventListener("click", () => { selected = null; choose(null); });
      // a click on the empty part of the diagram, or Escape, also clears the selection
      $("s-diagram").addEventListener("click", (e) => { if (parsed && !e.target.closest(".w, .edge")) choose(null); });
      document.addEventListener("keydown", (e) => {
        if (e.key === "Escape" && parsed && !$("sent").hidden && !document.querySelector("dialog[open]") && (selected !== null || filter !== null)) choose(null);
      });
      $("s-input").addEventListener("input", () => { clearTimeout(timer); timer = setTimeout(render, 250); });
      $("s-split").addEventListener("change", conllu);
      $("s-agent").addEventListener("change", conllu);
      $("s-conllu-dl").addEventListener("click", downloadConllu);
      window.zkPersonOrder.bind($("s-order"), render);
    },
    failed() { clearDetails(); state("", "The analyser could not start. Check your connection and reload the page."); },
    ready(instance) {
      py = instance;
      window.zkTools.init();
      render();
      if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { if (parsed) { draw(); wordTable(); } });
    },
  };
})();
