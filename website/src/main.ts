import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

interface Seed {
  shown: Record<string, string>;
  raw: Record<string, number>;
  evidence: string[];
}
type Data = StudyData & { seeds: Seed[]; target_decades: number };

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const PREFS = "study141-prefs";
const SVG = "http://www.w3.org/2000/svg";

function claim(data: Data, id: string): string {
  const c = data.claims.find((x) => x.id === id);
  if (!c) throw new Error(`claim ${id} missing`);
  return c.text;
}

function el<K extends keyof HTMLElementTagNameMap>(tag: K, attrs: Record<string, string> = {}, text?: string): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  if (text !== undefined) node.textContent = text;
  return node;
}

function svgEl(tag: string, attrs: Record<string, string | number>): SVGElement {
  const node = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  return node;
}

// One decade rule: log10 gap axis from 1e-6 to 1e0, an Armijo cursor and an Adam cursor.
function decadeRule(label: string, logArmijo: number, logAdam: number, span: string): SVGSVGElement {
  const w = 560, h = 92, left = 24, right = 536;
  const x = (v: number) => left + ((v + 6) / 6) * (right - left);
  const svg = svgEl("svg", { viewBox: `0 0 ${w} ${h}`, class: "rule", role: "img", "aria-label": `${label}: SGD + Armijo and Adam gaps to the optimum, ${span} decades apart` }) as SVGSVGElement;
  svg.append(svgEl("line", { x1: left, x2: right, y1: 48, y2: 48, class: "rule-base" }));
  for (let d = -6; d <= 0; d++) {
    svg.append(svgEl("line", { x1: x(d), x2: x(d), y1: 40, y2: 56, class: "rule-major" }));
    const t = svgEl("text", { x: x(d), y: 74, class: "rule-num", "text-anchor": "middle" });
    t.textContent = d === 0 ? "1" : `1e${d}`;
    if (d === -6 || d === -3 || d === 0) t.classList.add("phone-major");
    svg.append(t);
  }
  // Backtrack ticks: spacing and length shrink by the line search's factor 0.9, starting at the accepted cursor.
  let px = x(logArmijo), gap = 10, len = 14;
  for (let k = 0; k < 6; k++) {
    px += gap;
    svg.append(svgEl("line", { x1: px, x2: px, y1: 48 - len, y2: 48, class: "rule-tick", "aria-hidden": "true" }));
    gap *= 0.9;
    len *= 0.9;
  }
  svg.append(svgEl("line", { x1: x(logArmijo), x2: x(logAdam), y1: 24, y2: 24, class: "rule-span" }));
  const s = svgEl("text", { x: (x(logArmijo) + x(logAdam)) / 2, y: 18, class: "rule-span-label", "text-anchor": "middle" });
  s.textContent = span;
  svg.append(s);
  svg.append(svgEl("rect", { x: x(logArmijo) - 3, y: 28, width: 6, height: 28, class: "cursor-armijo" }));
  svg.append(svgEl("rect", { x: x(logAdam) - 3, y: 28, width: 6, height: 28, class: "cursor-adam" }));
  return svg;
}

function ruleCard(seed: Seed): HTMLElement {
  const card = el("figure", { class: "rule-card" });
  const cap = el("figcaption");
  cap.append(el("span", { class: "label" }, "Saved case"), el("span", { class: "mono" }, ` seed ${seed.shown.seed}`));
  card.append(cap);
  card.append(el("p", { class: "rule-title" }, "lambda 0, interpolating control"));
  card.append(decadeRule("lambda 0", seed.raw.log_gap_armijo_0, seed.raw.log_gap_adam_0, seed.shown.adv_0));
  card.append(el("p", { class: "phone-rule-values" }, `SGD + Armijo: ${seed.shown.gap_armijo_0}. Adam: ${seed.shown.gap_adam_0}. Gap: ${seed.shown.adv_0} decades.`));
  card.append(el("p", { class: "rule-title" }, "lambda 1e-6, interpolation broken"));
  card.append(decadeRule("lambda 1e-6", seed.raw.log_gap_armijo_1, seed.raw.log_gap_adam_1, seed.shown.adv_1));
  card.append(el("p", { class: "phone-rule-values" }, `SGD + Armijo: ${seed.shown.gap_armijo_1}. Adam: ${seed.shown.gap_adam_1}. Gap: ${seed.shown.adv_1} decades.`));
  const legend = el("p", { class: "legend" });
  legend.append(el("span", { class: "key key-armijo", "aria-hidden": "true" }), " SGD + Armijo  ", el("span", { class: "key key-adam", "aria-hidden": "true" }), " Adam, default step. Axis: training loss minus f*, log10. The dashed span is the advantage A in decades.");
  card.append(legend);
  card.append(el("p", { class: "mono small" }, `D = ${seed.shown.adv_0} - ${seed.shown.adv_1} = ${seed.shown.D} decades`));
  return card;
}

function pairList(rows: [string, string][]): HTMLElement {
  const dl = el("dl", { class: "pair-list" });
  for (const [k, v] of rows) dl.append(el("dt", {}, k), el("dd", { class: "mono" }, v));
  return dl;
}

function evidenceRows(s: Seed): [string, string][] {
  return [
    ["lambda 0: SGD + Armijo gap", s.shown.gap_armijo_0],
    ["lambda 0: Adam gap", s.shown.gap_adam_0],
    ["lambda 0: advantage, decades", s.shown.adv_0],
    ["lambda 1e-6: SGD + Armijo gap", s.shown.gap_armijo_1],
    ["lambda 1e-6: Adam gap", s.shown.gap_adam_1],
    ["lambda 1e-6: advantage, decades", s.shown.adv_1],
    ["lambda 1e-6: mean accepted step", s.shown.step_1],
    ["Gradient norm ratio, 1e-6 over 0", s.shown.noise_ratio],
    ["D, decades", s.shown.D],
  ];
}

// The one measured chart: D per evaluation seed against the 1 decade target.
function dChart(data: Data, selected: string): HTMLElement {
  const wrap = el("figure", { class: "d-chart" });
  wrap.append(el("figcaption", {}, "D per evaluation seed, decades. Dashed line: the target of at least 1 decade, fixed before the run."));
  const region = el("div", { class: "scroll-region", role: "region", "aria-label": "D per seed chart", tabindex: "0" });
  const w = 520, rowH = 36, top = 12, left = 72, right = 500;
  const h = top + data.seeds.length * rowH + 32;
  const x = (v: number) => left + (v / 5) * (right - left);
  const svg = svgEl("svg", { viewBox: `0 0 ${w} ${h}`, role: "img", "aria-label": `D per seed: ${data.seeds.map((s) => `seed ${s.shown.seed} ${s.shown.D}`).join(", ")}` });
  for (let v = 0; v <= 5; v++) {
    svg.append(svgEl("line", { x1: x(v), x2: x(v), y1: top - 4, y2: h - 28, class: "grid" }));
    const t = svgEl("text", { x: x(v), y: h - 10, class: "rule-num", "text-anchor": "middle" });
    t.textContent = String(v);
    svg.append(t);
  }
  svg.append(svgEl("line", { x1: x(data.target_decades), x2: x(data.target_decades), y1: top - 4, y2: h - 28, class: "target" }));
  data.seeds.forEach((s, i) => {
    const y = top + i * rowH + rowH / 2;
    const label = svgEl("text", { x: left - 12, y: y + 5, class: "rule-num", "text-anchor": "end" });
    label.textContent = `seed ${s.shown.seed}`;
    svg.append(label);
    svg.append(svgEl("line", { x1: x(0), x2: x(s.raw.D), y1: y, y2: y, class: s.shown.seed === selected ? "bar bar-on" : "bar" }));
    svg.append(svgEl("circle", { cx: x(s.raw.D), cy: y, r: 5, class: s.shown.seed === selected ? "dot dot-on" : "dot" }));
  });
  region.append(svg);
  const phone = el("dl", { class: "phone-d-chart", "aria-label": "Difference by seed, in decades" });
  phone.style.setProperty("--target", `${data.target_decades / 5 * 100}%`);
  for (const seed of data.seeds) {
    const row = el("div");
    row.classList.toggle("selected", seed.shown.seed === selected);
    const track = el("span", { class: "phone-d-track", "aria-hidden": "true" });
    const bar = el("i");
    bar.style.width = `${seed.raw.D / 5 * 100}%`;
    track.append(bar);
    row.append(el("dt", {}, `Seed ${seed.shown.seed}`), el("dd", {}, seed.shown.D), track);
    phone.append(row);
  }
  wrap.append(region, phone);
  return wrap;
}

function render(data: Data): void {
  app.replaceChildren();
  const seeds = data.seeds;
  const ids = seeds.map((s) => s.shown.seed);
  const prefs = readPrefs(PREFS, { seed: ids[0], compare: ids[1] });
  let selected = ids.includes(prefs.seed) ? prefs.seed : ids[0];
  let compare = ids.includes(prefs.compare) && prefs.compare !== selected ? prefs.compare : ids.find((i) => i !== selected)!;
  const bySeed = (id: string) => seeds.find((s) => s.shown.seed === id)!;

  const hero = el("section", { class: "hero", "aria-labelledby": "q" });
  const lead = el("div", { class: "hero-text" });
  const questionDetails = el("details", { class: "study-question" });
  questionDetails.append(el("summary", {}, "Read the full question"), el("p", {}, "Does the Armijo line search keep its lead over Adam once the model can no longer interpolate the data?"));
  lead.append(el("h1", { id: "q" }, "Line search without interpolation"), questionDetails);
  lead.append(el("p", { class: "paper-line" }, "The paper showed that on an RBF-kernel logistic model of mushrooms, which fits every training point, SGD with a stochastic Armijo line search drives the training loss down by several decades with no step-size tuning, while Adam at its default step stalls."));
  const finding = el("p", { class: "finding" });
  finding.append(el("span", { class: "label" }, "Our finding  "), claim(data, "C1"));
  lead.append(finding);
  lead.append(el("p", { class: "control" }, claim(data, "C3")));
  lead.append(el("p", { class: "control" }, claim(data, "C4")));
  const act = el("a", { class: "action", href: "#bench" }, "Open the seed bench");
  lead.append(act);
  hero.append(lead, ruleCard(bySeed(ids[0])));
  app.append(hero);

  const halves = el("div", { class: "halves" });
  const paper = el("section", { class: "half", "aria-labelledby": "paper-h" });
  paper.append(el("h2", { id: "paper-h" }, "The paper: mushrooms, RBF bandwidth 0.5, no regularization"));
  paper.append(el("p", {}, "Under interpolation, every mini-batch loss is minimized at the same point, so a step that satisfies the Armijo condition on one batch also makes progress on the full loss. The paper proves fast rates for SGD with this line search under that condition and shows it on kernel models and deep networks."));
  paper.append(el("p", {}, "The line search tries a step, shrinks it by 0.9 until the mini-batch loss falls by at least 0.1 times the step times the squared gradient norm, then grows the next starting step by a reset factor. Our reproduction target was Figure 3 left: batch 100, 35 epochs."));
  paper.append(el("h3", {}, "Our reproduction of that setting, development seeds, lambda 0"));
  paper.append(el("p", {}, claim(data, "C10")));
  paper.append(el("p", {}, claim(data, "C11")));
  const ours = el("section", { class: "half", "aria-labelledby": "ours-h" });
  ours.append(el("h2", { id: "ours-h" }, "Our study: lambda 0 against lambda 1e-6, evaluation seeds"));
  ours.append(el("p", {}, "We added an L2 term of lambda 1e-6. With it, the mini-batch losses no longer share a minimizer, so interpolation fails while the data and kernel stay the same. A is the log10 ratio of Adam's gap to f* over the SGD + Armijo gap at epoch 35. D is A at lambda 0 minus A at lambda 1e-6."));
  ours.append(el("p", {}, claim(data, "C2")));
  ours.append(el("p", {}, claim(data, "C6")));
  ours.append(el("p", {}, claim(data, "C5")));
  ours.append(el("p", { class: "muted" }, `${claim(data, "C8")} ${claim(data, "C9")}`));
  halves.append(paper, ours);
  app.append(halves);

  const bench = el("section", { id: "bench", class: "bench", "aria-labelledby": "bench-h", tabindex: "-1" });
  bench.append(el("h2", { id: "bench-h" }, "Compare runs at lambda 0 and lambda 1e-6"));
  bench.append(el("p", {}, "Choose two training runs to compare their saved losses. Download the pair to check the values and source paths against the study data."));
  const grid = el("div", { class: "bench-grid" });
  const list = el("div", { class: "seed-list", role: "group", "aria-label": "Evaluation seed" });
  const sheet = el("div", { class: "sheet", id: "sheet", "aria-live": "polite" });
  const side = el("div", { class: "side" });
  const cmpLabel = el("label", { for: "compare" }, "Compare with");
  const cmpSel = el("select", { id: "compare" });
  const cmpOut = el("div", { id: "compare-out", "aria-live": "polite" });
  const controls = el("div", { class: "controls" });
  const play = el("button", { id: "play", type: "button" }, "Step through seeds");
  const pause = el("button", { id: "pause", type: "button" }, "Pause");
  const playState = el("p", { id: "playstate", class: "small muted" }, "paused");
  const exportBtn = el("button", { id: "export", type: "button", class: "primary" }, "Export seed sheet");
  if (reducedMotion.matches) { play.hidden = true; pause.hidden = true; playState.textContent = "Step-through off: reduced motion is set. Every seed is listed above."; }
  controls.append(play, pause, playState);
  side.append(cmpLabel, cmpSel, cmpOut, controls, exportBtn);
  const chartSlot = el("div", { class: "chart-slot" });
  grid.append(list, sheet, side);
  bench.append(grid, chartSlot);
  app.append(bench);

  const buttons = seeds.map((s) => {
    const b = el("button", { type: "button", class: "seed", "data-seed": s.shown.seed, "aria-pressed": "false" });
    b.append(el("span", {}, `Seed ${s.shown.seed}`), el("span", { class: "mono" }, `D ${s.shown.D}`));
    b.addEventListener("click", () => select(s.shown.seed));
    list.append(b);
    return b;
  });

  function fillCompare(): void {
    cmpSel.replaceChildren(...ids.filter((i) => i !== selected).map((i) => {
      const o = el("option", { value: i }, `Seed ${i}`);
      if (i === compare) o.selected = true;
      return o;
    }));
    if (compare === selected || !ids.includes(compare)) compare = cmpSel.value;
  }

  function showCompare(): void {
    const a = bySeed(selected), b = bySeed(compare);
    const t = el("table", { class: "cmp" });
    const head = el("tr");
    head.append(el("th", { scope: "col" }, "Value"), el("th", { scope: "col" }, `Seed ${a.shown.seed}`), el("th", { scope: "col" }, `Seed ${b.shown.seed}`));
    t.append(head);
    for (const [label, key] of [["lambda 1e-6: SGD + Armijo gap", "gap_armijo_1"], ["lambda 1e-6: advantage, decades", "adv_1"], ["lambda 1e-6: mean accepted step", "step_1"], ["D, decades", "D"]] as const) {
      const r = el("tr");
      r.append(el("th", { scope: "row" }, label), el("td", { class: "mono" }, a.shown[key]), el("td", { class: "mono" }, b.shown[key]));
      t.append(r);
    }
    const region = el("div", { class: "scroll-region", role: "region", "aria-label": "Seed comparison", tabindex: "0" });
    region.append(t);
    cmpOut.replaceChildren(region, el("p", { class: "small muted" }, "Both seeds meet the 1 decade target. At lambda 0 the two seeds give the same advantage to the printed precision."));
  }

  function select(id: string): void {
    selected = id;
    buttons.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.seed === id)));
    const s = bySeed(id);
    sheet.replaceChildren(el("h3", {}, `Seed ${id}: evidence`), pairList(evidenceRows(s)), el("p", { class: "small muted" }, "Evidence paths"), el("p", { class: "mono small path" }, s.evidence.join("  ")));
    fillCompare();
    showCompare();
    chartSlot.replaceChildren(dChart(data, id));
    writePrefs(PREFS, { seed: selected, compare });
  }

  cmpSel.addEventListener("change", () => { compare = cmpSel.value; showCompare(); writePrefs(PREFS, { seed: selected, compare }); });
  const pb = new Playback(ids.length, 900, (i) => select(ids[i]), (st) => { playState.textContent = st; });
  play.addEventListener("click", () => { if (playState.textContent === "done") pb.reset(); pb.play(); });
  pause.addEventListener("click", () => pb.pause());
  exportBtn.addEventListener("click", () => {
    const picked = [bySeed(selected), bySeed(compare)].map((s) => ({ seed: s.shown.seed, shown: s.shown, evidence: s.evidence }));
    downloadJson(`seed-sheet-${selected}-vs-${compare}.json`, { seeds: picked }, data, ["C1", "C2", "C3", "C4", "C13"]);
  });
  select(selected);

  const more = el("section", { class: "more", "aria-labelledby": "more-h" });
  more.append(el("h2", { id: "more-h" }, "Methods, limits and sources"));
  const disc = (title: string, ...paras: string[]) => {
    const d = el("details");
    d.append(el("summary", {}, title), ...paras.map((p) => el("p", {}, p)));
    more.append(d);
  };
  disc("Methods: what ran, on what",
    "NumPy reimplementation of SGD with the stochastic Armijo line search and of Adam at its PyTorch defaults, on the LIBSVM mushrooms file with an RBF kernel of bandwidth 0.5, binary logistic loss, the first 6,499 rows for training. The protocol and code were sealed before any evaluation seed ran.",
    claim(data, "C7"));
  disc("Reproduction attempts",
    "Three baseline attempts are kept. The first capped the step at 1 and missed the paper's ordering; the second returned NaN because of our own start-step bug; the third, with no cap and a start step of 1 as in the reference code, matched.",
    claim(data, "C11"));
  disc("Limits",
    "One dataset, one kernel bandwidth, one lambda value besides 0, three evaluation seeds. The paper's softmax wording and the reference code's logistic loss give the same model family for two classes; we followed the code. The reading that the paper's maximum step is a starting step comes from the reference code, not the paper text.",
    claim(data, "C12"));
  disc("Evidence",
    "Every number on this page comes from claims.json through data.json, which build/project_data.py writes only after the independent validation passed and its input hashes match; build/check_projection.py compares each field back.",
    `Data sha256: ${data.data_sha256}`);
  disc("Sources and licenses",
    "Paper: arXiv 1905.09997 (NeurIPS 2019). Reference code: github.com/IssamLaradji/sls, which has no license file, so it was read and not copied. Data: LIBSVM mushrooms, derived from the UCI Mushroom dataset under CC BY 4.0. Design checks used the Unslop signs list by Damir Sokolovsky, CC BY 4.0.");
  app.append(more);
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as Data;
    if (!Array.isArray(data.seeds) || data.seeds.length === 0) throw new Error("no seeds");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
