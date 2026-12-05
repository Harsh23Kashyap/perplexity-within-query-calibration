import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

type Scorer = "resp" | "full" | "len";
interface Item { row: number; excerpt: string; truncated: boolean; mean_rating: number; votes: number[]; resp_ppl: number; full_ppl: number; resp_chars: number }
interface Case { qkey: string; query: string; rho: Record<Scorer, number>; items: Item[] }
interface Bench extends StudyData { cases: Case[]; scorers: Record<Scorer, string>; parquet_sha256: string; run: string }

const PREFS_KEY = "study-082-bench";
const SAVED_QKEY = "6df420";
const NAMES: Record<Scorer, string> = { resp: "Response-only perplexity", full: "Full-sequence perplexity", len: "Response length" };
// Cohort means come from claim text so the bench never shows a number that claims.json does not carry.
const MEAN_CLAIM: Record<Scorer, [string, number]> = { resp: ["C2", 2], full: ["C5", 0], len: ["C3", 1] };

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

const f3 = (x: number) => (x < 0 ? "-" : "") + Math.abs(x).toFixed(3);
const f2 = (x: number) => x.toFixed(2);

function el(tag: string, cls?: string, text?: string): HTMLElement {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text !== undefined) e.textContent = text;
  return e;
}

function scoreOf(it: Item, s: Scorer): number {
  return s === "len" ? it.resp_chars : -(s === "resp" ? it.resp_ppl : it.full_ppl);
}

function rawValue(it: Item, s: Scorer): string {
  return s === "len" ? `${it.resp_chars} characters` : `perplexity ${f2(s === "resp" ? it.resp_ppl : it.full_ppl)}`;
}

// Rank 1 is the best; ties share the lowest rank so a reader sees equal positions as equal.
function rankBy(items: Item[], key: (i: Item) => number): Map<number, number> {
  const sorted = [...items].sort((a, b) => key(b) - key(a));
  const out = new Map<number, number>();
  sorted.forEach((it, i) => {
    const prev = sorted[i - 1];
    out.set(it.row, prev && key(prev) === key(it) ? out.get(prev.row)! : i + 1);
  });
  return out;
}

function tally(votes: number[]): HTMLElement {
  const wrap = el("span", "tally");
  wrap.setAttribute("role", "img");
  wrap.setAttribute("aria-label", "Votes by rating: " + votes.map((n, i) => `${i + 1}: ${n}`).join(", "));
  votes.forEach((n) => {
    const bin = el("span", "bin");
    const ticks = el("span", "ticks");
    ticks.style.setProperty("--n", String(n));
    bin.append(ticks);
    wrap.append(bin);
  });
  return wrap;
}

function render(raw: StudyData): void {
  const data = raw as Bench;
  if (!Array.isArray(data.cases) || data.cases.length === 0) throw new Error("no cases");
  const claimText = new Map(data.claims.map((c) => [c.id, c.text]));
  const claimValue = (id: string, i: number) => data.claims.find((c) => c.id === id)!.display_values[i];
  document.querySelectorAll<HTMLElement>("[data-claim]").forEach((p) => { p.textContent = claimText.get(p.dataset.claim!) ?? ""; });

  const prefs = readPrefs(PREFS_KEY, { qkey: "", scorer: "resp" as Scorer });
  const byKey = new Map(data.cases.map((c) => [c.qkey, c]));
  const saved = data.cases.find((c) => c.qkey.startsWith(SAVED_QKEY)) ?? data.cases[0];
  let current = byKey.get(prefs.qkey) ?? saved;
  let scorer: Scorer = (["resp", "full", "len"] as const).includes(prefs.scorer) ? prefs.scorer : "resp";
  let selectedRow = [...current.items].sort((a, b) => b.mean_rating - a.mean_rating)[0].row;

  // Saved example on the first screen
  $("#saved-query").textContent = `"${saved.query}"`;
  const savedList = el("ol", "saved-list");
  [...saved.items].sort((a, b) => b.mean_rating - a.mean_rating).forEach((it) => {
    const li = el("li");
    li.append(tally(it.votes), el("span", "saved-text", it.excerpt.split("\n")[0].slice(0, 60)), el("span", "num", f2(it.mean_rating)));
    savedList.append(li);
  });
  $("#saved-tally").replaceChildren(savedList);
  $("#saved-caption").textContent = `Ordered by mean rating. Inside this prompt, response-only perplexity ranks the answers at Spearman ${f3(saved.rho.resp)}; response length ranks them at ${f3(saved.rho.len)}.`;

  // Query list
  const select = $<HTMLSelectElement>("#query");
  select.replaceChildren(...data.cases.map((c) => {
    const o = document.createElement("option");
    o.value = c.qkey;
    o.textContent = c.query.length > 70 ? c.query.slice(0, 68) + "..." : c.query;
    return o;
  }));

  const rows = $<HTMLTableSectionElement>("#tally tbody");
  let order: Item[] = [];
  let walkIndex = -1;

  function drawEvidence(): void {
    const it = current.items.find((i) => i.row === selectedRow)!;
    const box = $("#evidence");
    const text = el("blockquote", "excerpt", it.excerpt + (it.truncated ? " ..." : ""));
    const facts = el("dl", "pair-list");
    const add = (k: string, v: string) => { facts.append(el("dt", undefined, k), el("dd", "num", v)); };
    add("Mean rating", f2(it.mean_rating));
    add("Votes 1 to 5", it.votes.join(" · "));
    add("Response-only perplexity", f2(it.resp_ppl));
    add("Full-sequence perplexity", f2(it.full_ppl));
    add("Length", `${it.resp_chars} characters`);
    add("Dataset row", String(it.row));
    box.replaceChildren(tally(it.votes), text, facts);
  }

  function drawTable(): void {
    const people = rankBy(current.items, (i) => i.mean_rating);
    const model = rankBy(current.items, (i) => scoreOf(i, scorer));
    order = [...current.items].sort((a, b) => scoreOf(b, scorer) - scoreOf(a, scorer));
    const walked = walkIndex >= 0 ? order[walkIndex].row : -1;
    rows.replaceChildren(...[...current.items].sort((a, b) => b.mean_rating - a.mean_rating).map((it) => {
      const tr = document.createElement("tr");
      if (it.row === selectedRow) tr.className = "selected";
      if (it.row === walked) tr.classList.add("walked");
      const btn = el("button", "row-btn", it.excerpt.split("\n")[0].slice(0, 90));
      btn.setAttribute("type", "button");
      btn.setAttribute("aria-pressed", String(it.row === selectedRow));
      btn.addEventListener("click", () => { selectedRow = it.row; drawTable(); drawEvidence(); });
      const td = (child: Node | string, cls?: string) => { const c = el("td", cls); c.append(child); return c; };
      tr.append(td(String(people.get(it.row)), "num"), td(btn), td(tally(it.votes)), td(f2(it.mean_rating), "num"), td(`${model.get(it.row)} (${rawValue(it, scorer)})`, "num"));
      return tr;
    }));
    $("#result").textContent = `${NAMES[scorer]}: Spearman ${f3(current.rho[scorer])} with the mean rating over these ${current.items.length} responses.`;
  }

  function drawCompare(): void {
    $("#compare tbody").replaceChildren(...(["resp", "full", "len"] as Scorer[]).map((s) => {
      const tr = document.createElement("tr");
      if (s === scorer) tr.className = "selected";
      const [cid, idx] = MEAN_CLAIM[s];
      tr.append(el("th", undefined, NAMES[s]), el("td", "num", f3(current.rho[s])), el("td", "num", `${claimValue(cid, idx)} (claim ${cid})`));
      tr.firstElementChild!.setAttribute("scope", "row");
      return tr;
    }));
  }

  function drawStrip(): void {
    const svg = $<HTMLElement>("#strip");
    const ns = "http://www.w3.org/2000/svg";
    const x = (v: number) => 40 + ((v + 1) / 2) * 640;
    const mk = (tag: string, attrs: Record<string, string | number>, text?: string) => {
      const n = document.createElementNS(ns, tag);
      Object.entries(attrs).forEach(([k, v]) => n.setAttribute(k, String(v)));
      if (text) n.textContent = text;
      return n;
    };
    const desc = svg.querySelector("desc")!;
    svg.replaceChildren(desc);
    svg.append(mk("line", { x1: x(-1), x2: x(1), y1: 92, y2: 92, class: "axis" }));
    for (const t of [-1, -0.5, 0, 0.5, 1]) {
      svg.append(mk("line", { x1: x(t), x2: x(t), y1: 92, y2: 98, class: "axis" }));
      svg.append(mk("text", { x: x(t), y: 116, class: "tick", "text-anchor": "middle" }, t === 0 ? "0" : (t < 0 ? "-" : "") + String(Math.abs(t))));
    }
    const mean = parseFloat(claimValue("C2", 2));
    const pooled = parseFloat(claimValue("C2", 0));
    svg.append(mk("line", { x1: x(mean), x2: x(mean), y1: 26, y2: 92, class: "rule" }));
    svg.append(mk("text", { x: x(mean) - 6, y: 20, class: "rule-label", "text-anchor": "end" }, `mean within prompt ${claimValue("C2", 2)}`));
    svg.append(mk("line", { x1: x(pooled), x2: x(pooled), y1: 26, y2: 92, class: "rule rule-pooled" }));
    svg.append(mk("text", { x: x(pooled) + 6, y: 20, class: "rule-label" }, `pooled full-sequence ${claimValue("C2", 0)}`));
    const sorted = [...data.cases].sort((a, b) => a.rho.resp - b.rho.resp);
    sorted.forEach((c, i) => {
      const dot = mk("circle", { cx: x(c.rho.resp), cy: 60 + ((i % 3) - 1) * 12, r: c.qkey === current.qkey ? 7 : 5, class: c.qkey === current.qkey ? "dot dot-on" : "dot" });
      dot.append(mk("title", {}, `${c.query.slice(0, 60)}: ${f3(c.rho.resp)}`));
      svg.append(dot);
    });
    svg.append(mk("text", { x: x(-1), y: 140, class: "tick" }, "Spearman inside one prompt, response-only perplexity against mean rating"));
    $("#strip-caption").textContent = `The larger dot is the prompt open in the query bench (${f3(current.rho.resp)}). Each prompt contributes 15 responses.`;
  }

  function drawAll(): void {
    select.value = current.qkey;
    document.querySelectorAll<HTMLButtonElement>("[data-scorer]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.scorer === scorer)));
    drawTable(); drawEvidence(); drawCompare(); drawStrip();
    writePrefs(PREFS_KEY, { qkey: current.qkey, scorer });
  }

  const playState = $("#playstate");
  const playback = new Playback(15, 700, (i) => {
    walkIndex = i;
    selectedRow = order[i].row;
    drawTable(); drawEvidence();
  }, (s) => { playState.textContent = s === "playing" ? "playing" : s === "done" ? "done: walked all responses in the scorer's order" : "paused"; });

  select.addEventListener("change", () => { playback.pause(); walkIndex = -1; current = byKey.get(select.value) ?? current; selectedRow = [...current.items].sort((a, b) => b.mean_rating - a.mean_rating)[0].row; drawAll(); });
  document.querySelectorAll<HTMLButtonElement>("[data-scorer]").forEach((b) => b.addEventListener("click", () => { playback.pause(); walkIndex = -1; scorer = b.dataset.scorer as Scorer; drawAll(); }));
  $("#play").addEventListener("click", () => playback.play());
  $("#pause").addEventListener("click", () => playback.pause());
  if (reducedMotion.matches) { $("#play").hidden = true; $("#pause").hidden = true; playState.textContent = "Reduced motion: the full order is shown in the table"; }

  $("#export").addEventListener("click", () => {
    const payload = {
      kind: "ranking-card",
      qkey: current.qkey,
      query: current.query,
      scorer,
      scorer_label: data.scorers[scorer],
      spearman: current.rho[scorer],
      compare: current.rho,
      run: data.run,
      parquet_sha256: data.parquet_sha256,
      rows: order.map((it) => ({ row: it.row, mean_rating: it.mean_rating, score: scoreOf(it, scorer) })),
    };
    downloadJson(`ranking-card-${current.qkey.slice(0, 8)}-${scorer}.json`, payload, data, ["C2", "C3", "C5"]);
  });

  $("#provenance").textContent = `Bundled data: package ${data.package_version}, data sha256 ${data.data_sha256.slice(0, 16)}, run ${data.run}, released parquet sha256 ${data.parquet_sha256.slice(0, 16)}.`;
  drawAll();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  errorBox.hidden = true;
  try {
    const data = await loadData();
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
