// Shows one trial of a benchmark: its brief, what the model delivered, and its scoring against the rules.
//
// ?job=<folder>&trial=<name>                              files on this web server, for testing
// ?repo=<owner>/<name>&ref=<branch>&job=<folder>&trial=   files in a public GitHub repository
//
// ref is main if left out, and with no job the page shows the published one. The job folder needs viewer.json, which summarise.py writes. Everything loaded is treated as untrusted: text goes in as
// text, and markdown is cleaned by DOMPurify.
"use strict";

const PUBLISHED = { repo: "cHemingway/circuitgen_benchmarks", job: "results/jobs/circuitgen-merged" };
const POINTS = { yes: 1, partial: 0.5, no: 0 };  // as in pcb_checks/scoring.py
const ORDER = ["no", "partial", "yes", "n/a", "unclear"];
const DOCUMENTS = { "schematic.pdf": "Schematic", "pcb.pdf": "PCB", "readme.md": "README", "bom.csv": "BOM", "netlist.csv": "Netlist" };

const $ = (id) => document.getElementById(id);
const params = new URLSearchParams(location.search);
const files = new Map();  // url -> promise of its text
let index, trial, wanted = params.get("show");
let blobUrl;
let netlist, board;  // of the trial shown: promises, or null if it has no such files

// ---- Where files are

function source() {
  const given = { ...(params.has("job") ? {} : PUBLISHED), ...Object.fromEntries(params) };
  if (!given.repo) {
    const base = new URL(`${given.job.replace(/\/+$/, "")}/`, location.href);
    if (base.origin !== location.origin) throw new Error("job must be a folder on this web server, or a folder in a repo");
    return { raw: base.href, page: base.href, report: null };
  }
  const ref = given.ref || "main", job = given.job.replace(/^\/+|\/+$/g, "");
  if (!/^[\w.-]+\/[\w.-]+$/.test(given.repo) || !/^[\w./-]+$/.test(ref) || `${given.repo}/${ref}/${job}`.split("/").includes("..")) {
    throw new Error("the link has an invalid repo, ref or job");
  }
  const github = `https://github.com/${given.repo}`;
  return {
    raw: `https://raw.githubusercontent.com/${given.repo}/${ref}/${escapePath(job)}/`,
    page: `${github}/blob/${ref}/${escapePath(job)}/`,
    report: `${github}/blob/${ref}/${escapePath(job.split("/").slice(0, -2).concat("README.md").join("/"))}`,
  };
}

const escapePath = (path) => path.split("/").map(encodeURIComponent).join("/");
const fileUrl = (path) => at.raw + escapePath(`${trial.trial}/${path}`);
const pageUrl = (path) => at.page + escapePath(`${trial.trial}/${path}`);

async function get(url) {
  const reply = await fetch(url);
  if (!reply.ok) throw new Error(`${decodeURIComponent(url)} could not be loaded (${reply.status})`);
  return reply;
}

function text(url) {
  if (!files.has(url)) {
    const loading = get(url).then((r) => r.text());
    loading.catch(() => files.delete(url));  // so that it can be tried again
    files.set(url, loading);
  }
  return files.get(url);
}

const json = async (url) => JSON.parse(await text(url));

// ---- Building the page

function el(tag, attributes = {}, ...children) {
  const node = document.createElement(tag);
  for (const [name, value] of Object.entries(attributes)) {
    if (name === "class") node.className = value;
    else if (name.startsWith("on")) node.addEventListener(name.slice(2), value);
    else node.setAttribute(name, value);
  }
  node.append(...children.filter((c) => c !== null && c !== undefined));
  return node;
}

const outside = (href, label) => el("a", { href, target: "_blank", rel: "noopener" }, label);
const percent = (value, digits = 0) => (value === null || value === undefined ? "-" : `${(value * 100).toFixed(digits)}%`);
const minutes = (s) => (s < 60 ? `${Math.round(s)} s` : `${Math.round(s / 60)} min`);
const words = (id) => { const t = id.replaceAll("_", " "); return t[0].toUpperCase() + t.slice(1); };

function markdown(source, folder) {
  const holder = el("div", { class: "text" });
  holder.append(DOMPurify.sanitize(marked.parse(source), {
    RETURN_DOM_FRAGMENT: true, FORBID_TAGS: ["style", "form", "input", "button"], FORBID_ATTR: ["style", "id", "name", "class"],
  }));
  // Links in a README are relative to it, not to this page.
  const resolve = (value, base) => { try { return new URL(value, base).href; } catch { return value; } };
  for (const image of holder.querySelectorAll("img[src]")) image.src = resolve(image.getAttribute("src"), fileUrl(folder));
  for (const link of holder.querySelectorAll("a[href]")) {
    link.href = resolve(link.getAttribute("href"), pageUrl(folder));
    link.target = "_blank";
    link.rel = "noopener";
  }
  return holder;
}

function csv(source) {
  const rows = [[""]];
  let quoted = false;
  for (let i = 0; i < source.length; i++) {
    const c = source[i], row = rows.at(-1);
    if (quoted) {
      if (c !== '"') row[row.length - 1] += c;
      else if (source[i + 1] === '"') { row[row.length - 1] += c; i++; } else quoted = false;
    } else if (c === '"') quoted = true;
    else if (c === ",") row.push("");
    else if (c === "\n") rows.push([""]);
    else if (c !== "\r" && c !== "\ufeff") row[row.length - 1] += c;
  }
  return rows.filter((r) => r.length > 1 || r[0]);
}

function table([head, ...rows]) {
  return el("table", {},
    el("thead", {}, el("tr", {}, ...head.map((c) => el("th", {}, c)))),
    el("tbody", {}, ...rows.map((r) => el("tr", {}, ...r.map((c) => el("td", {}, c))))));
}

// ---- The left side: the brief, and what the model delivered

const output = (name) => trial.outputs.find((p) => p.toLowerCase().endsWith(`/${name}`));

function tabs() {
  const found = [{ id: "scoring", label: "Scoring" }];
  if (output("gerbers.zip")) found.push({ id: "board", label: "Board" });
  found.push({ id: "brief", label: "Brief", path: trial.has.includes("brief.md") ? "brief.md" : null });
  for (const [name, label] of Object.entries(DOCUMENTS)) {
    const path = output(name);
    if (path) found.push({ id: name.split(".")[0], label, path });
  }
  if (trial.outputs.length) found.push({ id: "files", label: "Files" });
  if (trial.has.includes("trajectory.md")) found.push({ id: "transcript", label: "Transcript", path: "trajectory.md" });
  return found;
}

const objects = ([head, ...rows]) => rows.map((r) => Object.fromEntries(head.map((name, i) => [name.trim(), r[i] ?? ""])));

async function loadNetlist() {
  if (!output("netlist.csv")) return null;
  const [pads, bom, design] = await Promise.all([
    text(fileUrl(output("netlist.csv"))).then((t) => objects(csv(t))),
    output("bom.csv") ? text(fileUrl(output("bom.csv"))).then((t) => objects(csv(t))) : [],
    output("design.json") ? json(fileUrl(output("design.json"))) : {},
  ]);
  return new Netlist(pads, bom, design);
}

function loadBoard() {
  const load = async () => {
    const zip = get(fileUrl(output("gerbers.zip"))).then((r) => r.arrayBuffer());
    return new Board(await Gerber.read(await zip), (await netlist) || new Netlist([], [], {}));
  };
  board ||= load().catch((error) => { board = null; throw error; });  // so that it can be tried again
  return board;
}

// Go to the board and mark something on it: {pads} or {net}.
async function point(what) {
  await show("board");
  try {
    (await loadBoard()).mark(what);
  } catch { /* show() has put the reason on the page */ }
}

async function contents(tab) {
  if (tab.id === "board") return { node: (await loadBoard()).host, full: true };
  if (tab.id === "files") {
    return { node: el("ul", {}, ...trial.outputs.map((p) => el("li", {}, outside(pageUrl(p), p.split("/output/").at(-1))))) };
  }
  if (!tab.path) {
    const from = trial.source;
    return { node: el("p", { class: "note" }, "The brief for this run isn't saved with the results. ",
      from ? `${from.note} ` : null, from ? outside(from.url, `See ${from.name}`) : null) };
  }
  if (tab.path.endsWith(".pdf")) {
    // GitHub sends PDFs as plain data that can't be framed, so they are handed to the browser's own PDF viewer.
    const data = await (await get(fileUrl(tab.path))).arrayBuffer();
    const bar = el("div", { class: "bar" }, outside(pageUrl(tab.path), "Open the file"));
    const url = URL.createObjectURL(new Blob([data], { type: "application/pdf" }));
    bar.append(el("a", { href: url, download: `${trial.trial}-${tab.path.split("/").at(-1)}` }, "Download"));
    if (navigator.pdfViewerEnabled === false) {
      bar.append(el("span", { class: "note" }, "This browser can't show PDFs in a page."));
      return { node: bar, blobUrl: url };
    }
    const pages = document.createDocumentFragment();
    pages.append(bar, el("iframe", { src: `${url}#navpanes=0&view=FitH`, title: tab.label }));
    return { node: pages, blobUrl: url, full: true };
  }
  const source = await text(fileUrl(tab.path));
  if (tab.path.endsWith(".csv")) return { node: table(csv(source)) };
  const page = markdown(source, tab.path);
  if (tab.id === "transcript") page.classList.add("transcript");
  return { node: page };
}

let shown = 0;  // so that a slow file can't replace one that was asked for later
async function show(id) {
  const all = tabs(), wide = matchMedia("(min-width: 1000px)").matches;
  let tab = all.find((t) => t.id === id) || all[0];
  if (wide && tab.id === "scoring") tab = all[1];
  wanted = tab.id;
  document.body.classList.toggle("scoring", tab.id === "scoring");
  for (const button of $("tabs").children) button.setAttribute("aria-selected", String(button.dataset.tab === tab.id));
  params.set("trial", trial.trial);
  params.set("show", tab.id);
  history.replaceState(null, "", `?${params.toString().replaceAll("%2F", "/")}`);
  if (tab.id === "scoring") return;

  const turn = ++shown, panel = $("document");
  if (tab.id === "board" && panel.querySelector(".board")) return;  // keep the view as it is
  panel.className = "";
  panel.replaceChildren(el("p", { class: "note" }, "Loading"));
  let page;
  try {
    page = await contents(tab);
  } catch (error) {
    page = { node: el("p", { class: "error" }, error.message) };
  }
  if (turn !== shown) {
    if (page.blobUrl) URL.revokeObjectURL(page.blobUrl);
    return;
  }
  if (blobUrl) URL.revokeObjectURL(blobUrl);
  blobUrl = page.blobUrl;
  if (page.full) panel.classList.add("full");
  panel.replaceChildren(page.node);
  panel.scrollTop = 0;
}

// ---- The right side: the scoring

// Each item's commonest answer over the reviews, the lower one if tied, as in report.py. lost: its share of the final score.
function agreed(runs) {
  const found = new Map();
  for (const run of runs) {
    const counted = run.items.filter((i) => i.answer in POINTS).reduce((sum, i) => sum + i.weight, 0);
    for (const item of run.items) {
      if (!found.has(item.id)) found.set(item.id, { id: item.id, weight: item.weight, given: [], lost: 0 });
      const entry = found.get(item.id);
      entry.given.push(item);
      if (item.answer in POINTS) entry.lost += (item.weight * (1 - POINTS[item.answer])) / counted / runs.length;
    }
  }
  for (const entry of found.values()) {
    const votes = (answer) => entry.given.filter((i) => i.answer === answer).length;
    entry.answer = [...new Set(entry.given.map((i) => i.answer))].sort((a, b) => votes(b) - votes(a) || ORDER.indexOf(a) - ORDER.indexOf(b))[0];
    entry.votes = votes(entry.answer);
    entry.chosen = entry.given.find((i) => i.answer === entry.answer);
  }
  return [...found.values()];
}

// Text with each part, pin and net it names as a button that shows it on the board.
function linked(text, on, chip) {
  if (!on) return [text];
  return on.find(text, chip).map((piece) => (typeof piece === "string" ? piece
    : el("button", { type: "button", class: "link", title: "Show on the board", onclick: () => point(piece.net ? { net: piece.net } : { pads: piece.pads }) }, piece.text)));
}

// A button that marks everything a text names, and the pins that its rule is about.
function pointer(text, on, chip, show = []) {
  const pads = on ? [...new Set([...on.pins(show), ...on.find(text, chip).flatMap((piece) => piece.pads || [])])] : [];
  return pads.length ? el("button", { type: "button", class: "point", onclick: () => point({ pads }) }, "Show on board") : null;
}

const answerClass = (answer) => (answer in POINTS ? answer : "none");

function reviewItem(item, rule, on, chip) {
  const others = item.given.filter((i) => i.answer !== item.answer);
  const count = item.given.length;
  return el("li", { class: item.lost ? "" : "full" },
    el("div", { class: "head" }, el("h3", {}, words(item.id)),
      el("span", {}, `weight ${item.weight}${item.lost ? `, lost ${(item.lost * 100).toFixed(1)} points` : ""}`)),
    rule ? el("p", { class: "note" }, rule.rule) : null,
    el("p", {}, el("span", { class: `answer ${answerClass(item.answer)}` }, words(item.answer)),
      item.votes < count ? ` in ${item.votes} of ${count} reviews` : "",
      `${item.chosen.by === "script" ? ", measured by script" : ""}. `, ...linked(item.chosen.evidence, on, chip)),
    pointer(item.chosen.evidence, on, chip, rule?.show),
    others.length ? el("details", {}, el("summary", {}, "The other answers"),
      ...others.map((i) => el("p", {}, el("span", { class: `answer ${answerClass(i.answer)}` }, words(i.answer)), ". ", ...linked(i.evidence, on, chip)))) : null);
}

async function reviewSection(kind, electrical, on) {
  const review = await json(fileUrl(`review-${kind}.json`));
  const rules = await json(fileUrl(`rules-${kind}.json`)).catch(() => null);
  const byId = new Map((rules?.items || []).map((i) => [i.id, i]));
  const items = agreed(review.runs), runs = review.runs.length;
  const capped = electrical?.fatal.some((f) => [kind, "both"].includes(f.review)) && review.score > electrical.cap;
  return el("section", {},
    el("div", { class: "head" }, el("h2", {}, review.title), el("strong", {}, percent(capped ? electrical.cap : review.score, 1))),
    el("p", { class: "note" }, `Checked by ${review.model} against ${review.source}. `,
      runs > 1 ? `The score is the mean of ${runs} reviews: ${review.runs.map((r) => percent(r.score, 1)).join(", ")}. ` : null,
      "Unclear and n/a items don't count.",
      capped ? ` Capped from ${percent(review.score, 1)} by a fatal electrical fault.` : null),
    rules ? null : el("p", { class: "note" }, "The rules for this review aren't saved with the results."),
    el("ul", { class: "items" }, ...items.map((i) => reviewItem(i, byId.get(i.id), on, rules?.pins_of))));
}

async function checksSection(on) {
  const checks = Object.entries(await json(fileUrl("verifier/checks.json")));
  return el("section", {},
    el("div", { class: "head" }, el("h2", {}, "Automatic checks"), el("strong", {}, `${checks.filter(([, c]) => c.passed).length}/${checks.length}`)),
    el("ul", { class: "items" }, ...checks.map(([name, check]) => el("li", { class: check.passed ? "full" : "" },
      el("h3", {}, words(name)),
      el("p", {}, el("span", { class: `answer ${check.passed ? "yes" : "no"}` }, check.passed ? "Pass" : "Fail"), ...(check.detail ? [". ", ...linked(check.detail, on)] : []))))));
}

function electricalSection(electrical, on) {
  const faults = electrical.fatal;
  return el("section", {},
    el("div", { class: "head" }, el("h2", {}, "Electrical checks"), el("strong", {}, faults.length ? `${faults.length} fatal` : "No fatal faults")),
    el("ul", { class: "items" }, ...faults.map((f) => el("li", {}, el("h3", {}, words(f.check)), el("p", {}, ...linked(f.detail, on)), pointer(f.detail, on)))));
}

async function scoring() {
  const of = trial, panel = $("scoring");
  panel.replaceChildren(el("p", { class: "note" }, "Loading"));
  const failed = (error) => el("p", { class: "error" }, error.message);
  const electrical = of.has.includes("electrical.json") ? await json(fileUrl("electrical.json")).catch(() => null) : null;
  const on = output("gerbers.zip") ? await netlist : null;
  if (of !== trial) return;
  const sections = await Promise.all([
    ...of.reviews.map((kind) => reviewSection(kind, electrical, on).catch(failed)),
    ...(electrical ? [electricalSection(electrical, on)] : []),
    ...(of.has.includes("verifier/checks.json") ? [checksSection(on).catch(failed)] : []),
  ]);
  if (of !== trial) return;  // another was picked while this loaded
  const only = el("input", { type: "checkbox", onchange: () => panel.classList.toggle("lost", only.checked) });
  only.checked = panel.classList.contains("lost");
  panel.replaceChildren(el("label", { class: "filter" }, only, " Only show what lost marks"), ...sections);
  panel.scrollTop = 0;
}

// ---- The page

async function pick(name) {
  trial = index.trials.find((t) => t.trial === name) || index.trials[0];
  $("trial").value = trial.trial;
  document.title = `${trial.label} - benchmark viewer`;
  const figure = (label, value) => el("div", {}, el("dt", {}, label), el("dd", {}, value));
  const figures = [];
  if (trial.effort) figures.push(figure("Effort", trial.effort));
  if (trial.agent_s) figures.push(figure("Time", minutes(trial.agent_s)));
  if (trial.cost_usd) figures.push(figure(trial.subscription ? "Cost at API prices" : "Cost", `$${trial.cost_usd.toFixed(2)}`));
  if (trial.error) figures.push(figure("Error", trial.error));
  if (trial.source) figures.push(figure("From", outside(trial.source.url, trial.source.name)));
  $("figures").replaceChildren(...figures);
  $("tabs").replaceChildren(...tabs().map((t) => el("button", { type: "button", role: "tab", "data-tab": t.id, onclick: () => show(t.id) }, t.label)));
  netlist = loadNetlist().catch(() => null);
  board = null;
  $("document").replaceChildren();
  scoring();
  show(wanted);
}

let at;
async function start() {
  try {
    at = source();
    index = await json(`${at.raw}viewer.json`);
  } catch (error) {
    $("document").replaceChildren(el("p", { class: "error" }, error.message));
    return;
  }
  if (at.report) $("report").href = at.report;
  else $("report").hidden = true;
  $("trial").append(...index.trials.map((t) => el("option", { value: t.trial }, `${t.model}, ${t.tools}`)));
  $("trial").addEventListener("change", () => pick($("trial").value));
  matchMedia("(min-width: 1000px)").addEventListener("change", () => show(wanted));
  pick(params.get("trial"));
}

start();
