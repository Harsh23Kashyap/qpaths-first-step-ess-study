import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

interface Case {
  id: string; dataset: string; treatment: string; control: string; treatment_name: string; control_name: string;
  n_clusters: string; ratio: string; direction: string; claim_ids: string[]; analysis_key: string;
  mean_log_ratio?: string; ci95?: [string, string];
}
interface MedianRow { arm: string; name: string; m1: string; m5: string }
interface Claim { id: string; text: string; label: string; evidence: string[]; display_values: string[] }

const PREFS_KEY = "qpath-bench";
const DATASET = { pima: "Pima", sonar: "Sonar" } as Record<string, string>;
const SETTING = { pima: "fixed linear schedule", sonar: "fixed linear schedule, this library setup" } as Record<string, string>;
const ARM_NOTE: Record<string, string> = {
  geo: "The same median error at both settings, consistent with the collapse after the first step that we saw in this library setup, so more moves did not lower it.",
  alg1: "It sets q from the same initial particles as our rule.",
  fsess: "Higher error than the grid-selected q at both settings.",
  grid: "The lowest error, and the most informed arm, since it was chosen with the ground truth it is scored against.",
};

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

function el<K extends keyof HTMLElementTagNameMap>(tag: K, props: Partial<HTMLElementTagNameMap[K]> = {}, ...kids: (Node | string)[]): HTMLElementTagNameMap[K] {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...kids);
  return node;
}

const SVG = "http://www.w3.org/2000/svg";
function svg(tag: string, attrs: Record<string, string | number>): SVGElement {
  const node = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  return node;
}

// The signature: ten setpoint treads, one per temperature, with M soak ticks on each.
function staircase(moves: number, width: number, height: number): SVGElement {
  const root = svg("svg", { viewBox: `0 0 ${width} ${height}`, width, height, class: "stair-svg", focusable: "false" });
  const treads = 10, tw = width / treads, rise = (height - 16) / treads;
  let d = `M 0 ${height - 4}`;
  for (let i = 0; i < treads; i++) {
    const y = height - 4 - (i + 1) * rise;
    d += ` L ${i * tw} ${y} L ${(i + 1) * tw} ${y}`;
    for (let k = 0; k < moves; k++) {
      const x = i * tw + ((k + 1) * tw) / (moves + 1);
      root.append(svg("line", { x1: x, y1: y + 3, x2: x, y2: y + 9, class: "stair-tick" }));
    }
  }
  root.prepend(svg("path", { d, class: "stair-line" }));
  return root;
}

function caseHeading(c: Case): string {
  return `${DATASET[c.dataset]}, ${SETTING[c.dataset]}, ${c.n_clusters} seed clusters: ${c.treatment_name} against ${c.control_name}`;
}

function renderCase(target: HTMLElement, c: Case | undefined, claims: Map<string, Claim>, headingId?: string): void {
  target.replaceChildren();
  if (!c) {
    target.append(el("p", { className: "note" }, "No second case chosen. Pick one above to see two contrasts side by side."));
    return;
  }
  const h = el("h3", {}, caseHeading(c));
  if (headingId) h.id = headingId;
  const facts = el("dl", { className: "pair-list figures" },
    el("dt", {}, "Error ratio"), el("dd", {}, `${c.ratio}, ${c.treatment_name} has the ${c.direction.replace(" than the control", "")}`),
    el("dt", {}, "Seed clusters"), el("dd", {}, c.n_clusters));
  if (c.mean_log_ratio) facts.append(el("dt", {}, "Mean log ratio"), el("dd", {}, c.mean_log_ratio));
  if (c.ci95) facts.append(el("dt", {}, "95 percent interval of the log ratio"), el("dd", {}, `${c.ci95[0]} to ${c.ci95[1]}`));
  const ev = el("ul", { className: "case-evidence" });
  for (const id of c.claim_ids) {
    const cl = claims.get(id)!;
    ev.append(el("li", {}, el("p", {}, el("strong", {}, `${cl.id}, ${cl.label}. `), cl.text),
      el("p", { className: "paths" }, cl.evidence.join("; "))));
  }
  const cited = c.claim_ids.map((id) => claims.get(id)!.text);
  const both = cited.some((t) => t.includes("Pima") && t.includes("Sonar"));
  const evHeading = `Evidence: ${c.claim_ids.join(", ")} quoted in full${both ? ", a claim that covers both Pima and Sonar" : ""}`;
  target.append(h, facts, el("h4", {}, evHeading), ev);
}

function renderChart(rows: MedianRow[], n: string): SVGElement {
  const W = 640, rowH = 56, top = 16, left = 196, right = 24, H = top + rows.length * rowH + 40;
  const lo = Math.log10(1), hi = Math.log10(300);
  const x = (v: number) => left + ((Math.log10(v) - lo) / (hi - lo)) * (W - left - right);
  const root = svg("svg", { viewBox: `0 0 ${W} ${H}`, width: W, height: H, class: "chart-svg", role: "img", "aria-labelledby": "chart-title chart-desc" });
  const title = svg("title", { id: "chart-title" }); title.textContent = `Median error on Pima by arm, ${n} runs per cell`;
  const desc = svg("desc", { id: "chart-desc" });
  desc.textContent = rows.map((r) => `${r.name}: ${r.m1} at M = 1, ${r.m5} at M = 5`).join(". ");
  root.append(title, desc);
  for (const t of [1, 10, 100]) {
    root.append(svg("line", { x1: x(t), y1: top - 4, x2: x(t), y2: H - 32, class: "grid-line" }));
    const lab = svg("text", { x: x(t), y: H - 12, class: "axis-label", "text-anchor": "middle" }); lab.textContent = String(t);
    root.append(lab);
  }
  rows.forEach((r, i) => {
    const y = top + i * rowH + rowH / 2;
    const g = svg("g", { class: `row${r.arm === "fsess" ? " ours" : ""}`, "data-arm": r.arm });
    const name = svg("text", { x: 16, y: y + 5, class: "row-label" }); name.textContent = r.name;
    const a = x(Number(r.m1)), b = x(Number(r.m5));
    g.append(name, svg("line", { x1: Math.min(a, b), y1: y, x2: Math.max(a, b), y2: y, class: "span" }));
    g.append(svg("circle", { cx: b, cy: y, r: 7, class: "dot-m5" }), svg("circle", { cx: a, cy: y, r: 7, class: "dot-m1" }));
    const same = r.m1 === r.m5;
    // Labels near the right edge sit to the left of their mark so they are never clipped.
    const nearEdge = a > W - right - 120;
    const v1 = svg("text", { x: nearEdge ? a - 12 : a + 12, y: y - 10, class: "value", "text-anchor": nearEdge ? "end" : "start" });
    v1.textContent = same ? `${r.m1} at both M = 1 and M = 5` : `${r.m1} at M = 1`;
    g.append(v1);
    if (!same) { const v5 = svg("text", { x: b - 12, y: y + 22, class: "value", "text-anchor": "end" }); v5.textContent = `${r.m5} at M = 5`; g.append(v5); }
    root.append(g);
  });
  return root;
}

function render(data: StudyData): void {
  const claims = new Map((data.claims as Claim[]).map((c) => [c.id, c]));
  const cases = data.cases as Case[];
  const medians = data.pima_medians as { n_per_cell: string; rows: MedianRow[] };

  $("#stair-hero").replaceChildren(staircase(5, 560, 140));

  const prefs = readPrefs(PREFS_KEY, { selected: cases[0].id, compare: "" });
  let selected = cases.some((c) => c.id === prefs.selected) ? prefs.selected : cases[0].id;
  let compare = cases.some((c) => c.id === prefs.compare && c.id !== selected) ? prefs.compare : "";

  const list = $("#case-list");
  list.replaceChildren();
  for (const c of cases) {
    const input = el("input", { type: "radio", name: "case", value: c.id, id: `case-${c.id}` });
    const label = el("label", { htmlFor: `case-${c.id}`, className: "case-row" }, input,
      el("span", { className: "case-name" }, `${DATASET[c.dataset]}: ${c.treatment_name} against ${c.control_name}`),
      el("span", { className: "case-meta" }, `${c.n_clusters} clusters, ratio ${c.ratio}`));
    list.append(label);
  }
  const select = $<HTMLSelectElement>("#compare-with");

  const update = () => {
    for (const input of list.querySelectorAll<HTMLInputElement>("input")) input.checked = input.value === selected;
    select.replaceChildren(el("option", { value: "" }, "No second case"),
      ...cases.filter((c) => c.id !== selected).map((c) => el("option", { value: c.id }, `${DATASET[c.dataset]}: ${c.treatment_name} against ${c.control_name}`)));
    if (compare === selected) compare = "";
    select.value = compare;
    renderCase($("#case-detail"), cases.find((c) => c.id === selected), claims, "case-heading");
    renderCase($("#compare-detail"), cases.find((c) => c.id === compare), claims);
    writePrefs(PREFS_KEY, { selected, compare });
  };
  list.addEventListener("change", (e) => { selected = (e.target as HTMLInputElement).value; update(); });
  select.addEventListener("change", () => { compare = select.value; update(); });
  update();

  $("#open-case").addEventListener("click", () => {
    selected = "pima-rule-grid"; update();
    const bench = $<HTMLDetailsElement>("#bench"); bench.open = true;
    const h = $("#case-heading"); h.tabIndex = -1; h.focus();
  });

  $("#export").addEventListener("click", () => {
    const chosen = [selected, compare].filter(Boolean).map((id) => cases.find((c) => c.id === id)!);
    const ids = [...new Set(chosen.flatMap((c) => c.claim_ids))];
    downloadJson(`qpath-contrast-${chosen.map((c) => c.id).join("-vs-")}.json`, { kind: "contrast comparison", cases: chosen }, data, ids);
    $("#export-note").textContent = `Exported ${chosen.map((c) => DATASET[c.dataset] + ": " + c.treatment_name + " against " + c.control_name).join(", beside ")}.`;
  });

  $("#chart").replaceChildren(renderChart(medians.rows, medians.n_per_cell));
  const captions = $("#walk-captions");
  captions.replaceChildren(...medians.rows.map((r) => el("li", { className: "caption", id: `caption-${r.arm}` },
    el("strong", {}, `${r.name.charAt(0).toUpperCase()}${r.name.slice(1)}. `), `${ARM_NOTE[r.arm]} Median error ${r.m1} at M = 1 and ${r.m5} at M = 5.`)));
  const rowsEls = [...document.querySelectorAll<SVGGElement>("#chart .row")];
  const capEls = [...captions.querySelectorAll<HTMLElement>("li")];
  const play = $<HTMLButtonElement>("#play"), pause = $<HTMLButtonElement>("#pause"), state = $("#playstate");
  const show = (i: number | null) => {
    rowsEls.forEach((g, k) => g.classList.toggle("dim", i !== null && k !== i));
    capEls.forEach((c, k) => { c.hidden = i !== null && k !== i; });
  };
  const words = { playing: "Walk-through playing", paused: "Walk-through paused", done: "Walk-through finished, all arms shown" };
  const pb = new Playback(medians.rows.length, 1800, (i) => show(i), (s) => {
    state.textContent = words[s];
    play.disabled = s === "playing"; pause.disabled = s !== "playing";
    if (s === "done") show(null);
  });
  const applyMotion = () => {
    const reduce = reducedMotion.matches;
    play.hidden = reduce; pause.hidden = reduce;
    if (reduce) { pb.pause(); show(null); state.textContent = "Every arm is shown at once"; }
  };
  reducedMotion.addEventListener("change", applyMotion);
  applyMotion();
  play.addEventListener("click", () => { pb.reset(); pb.play(); });
  pause.addEventListener("click", () => pb.pause());

  $("#setting-text").textContent = claims.get("C1")!.text;
  $("#limit-text").textContent = claims.get("C14")!.text;
  $("#unrun-text").textContent = claims.get("C15")!.text;

  const evList = $("#evidence-list");
  evList.replaceChildren(...(data.claims as Claim[]).map((c) => el("li", {},
    el("p", {}, el("strong", {}, `${c.id}, ${c.label}. `), c.text), el("p", { className: "paths" }, c.evidence.join("; ")))));
  const edits = (data.documented_edits as { file: string }[]) ?? [];
  $("#edits-note").textContent = edits.length
    ? `Validation record used: ${(data.validation_records as string[]).join(", ")}. ${edits.map((e) => e.file).join(", ")} was edited once after that record: a rounded bound in its sensitivity table, while the run table the validator reads did not change, as the file itself states.`
    : `Validation record used: ${(data.validation_records as string[]).join(", ")}.`;
}

const retry = document.querySelector<HTMLButtonElement>("#retry")!;

async function start(retrying = false): Promise<void> {
  if (retrying) retry.setAttribute("aria-disabled", "true");
  status.setAttribute("aria-busy", "true");
  status.classList.remove("loaded");
  status.textContent = "Loading saved results";
  if (!retrying) errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray(data.cases) || typeof data.pima_medians !== "object") throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.classList.add("loaded");
    // A keyboard retry should resume at the study, unless the reader moved focus.
    const focusResults = document.activeElement === retry;
    errorBox.hidden = true;
    if (focusResults) {
      const heading = document.querySelector<HTMLElement>("h1")!;
      heading.tabIndex = -1;
      heading.focus();
    }
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  } finally {
    retry.removeAttribute("aria-disabled");
  }
}

retry.addEventListener("click", () => {
  if (retry.getAttribute("aria-disabled") !== "true") void start(true);
});
void start();
