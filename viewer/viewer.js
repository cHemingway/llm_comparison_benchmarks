// Shows one trial of a benchmark: its brief, what the model delivered, and its scoring against the rules.
//
// ?job=<folder>&trial=<name>                              files on this web server, for testing
// ?repo=<owner>/<name>&ref=<branch>&job=<folder>&trial=   files in a public GitHub repository
//
// This repository's results come from main at /viewer/ and from dev at /dev/viewer/, unless ref says otherwise. For another repository,
// ref is main if left out. With no job the page shows the published one. &show=<tab>&check=<ID> opens a tab and a check.
// The job folder needs viewer.json, which summarise.py writes. Everything loaded is treated as untrusted: text goes in as text, and
// markdown is cleaned by DOMPurify.
"use strict";

const BRANCH = location.pathname.includes("/dev/viewer/") ? "dev" : "main";  // whose viewer this is
const PUBLISHED = { repo: "cHemingway/llm_comparison_benchmarks", job: "benchmarks/multimeter_interface/results/jobs/multimeter_interface-merged" };
const RENAMED = "benchmarks/circuitgen/results/jobs/circuitgen-merged";  // the published job's old folder, in links shared up to 31 December 2026
const POINTS = { yes: 1, partial: 0.5, no: 0 };  // as in pcb_checks/scoring.py
const ORDER = ["no", "partial", "yes", "n/a", "unclear"];
const DOCUMENTS = { "schematic.pdf": "Schematic", "pcb.pdf": "Fabrication", "readme.md": "README", "bom.csv": "BOM", "netlist.csv": "Netlist" };

const ANGLES = "angle-detail.json";  // of a direction finder
const PLACED = "pcb-in-case.json";  // where the PCB is in the STEP file of its case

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
  const ref = given.ref || (given.repo === PUBLISHED.repo ? BRANCH : "main");
  let job = given.job.replace(/^\/+|\/+$/g, "");
  if (given.repo === PUBLISHED.repo && ref === BRANCH && job === RENAMED) {
    job = PUBLISHED.job;
    params.set("job", job);
  }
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
const fileUrl = (path, of = trial) => at.raw + escapePath(`${of.trial}/${path}`);
const pageUrl = (path) => at.page + escapePath(`${trial.trial}/${path}`);

async function get(url, tries = 4) {
  let reply;
  try {
    reply = await fetch(url);
  } catch (error) {  // no answer: Python's web server turns some away when many are asked for at once
    if (tries < 2) throw new Error(`${decodeURIComponent(url)} could not be loaded (${error.message})`);
    await new Promise((done) => setTimeout(done, 300 * (5 - tries)));
    return get(url, tries - 1);
  }
  if (!reply.ok) throw new Error(`${decodeURIComponent(url)} could not be loaded (${reply.status})`);
  const data = await reply.arrayBuffer();
  if (data.byteLength < 1000 && new TextDecoder().decode(data).startsWith(LFS)) {
    if (stored(url) === url) throw new Error(`${decodeURIComponent(url)} is only a Git LFS pointer. Run git lfs pull`);
    return get(stored(url));
  }
  return new Response(data);
}

// A file in Git LFS is a short pointer at its usual address, and GitHub has the file itself at another.
const LFS = "version https://git-lfs.github.com/spec/";
const stored = (url) => url.replace(/^https:\/\/raw\.githubusercontent\.com\//, "https://media.githubusercontent.com/media/");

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
const words = (id) => { const t = id.replaceAll("_", " ").replace("usbc", "USB-C").replace("wifi", "Wi-Fi").replace("dcdc", "DC/DC")
    .replace(/\b(usb|swd|avdd|3v3|vdd|vregh|dec|hfxo|lfxo|rf|nc|cc|dc|vna)\b/g, (w) => w.toUpperCase()); return t[0].toUpperCase() + t.slice(1); };

function markdown(source, folder, options) {
  const holder = el("div", { class: "text" });
  holder.append(DOMPurify.sanitize(marked.parse(source, options), {
    RETURN_DOM_FRAGMENT: true, FORBID_TAGS: ["style", "form", "input", "button"], FORBID_ATTR: ["style", "id", "name", "class"],
  }));
  Maths.draw(holder);
  // Links in a README are relative to it, not to this page.
  const resolve = (value, base) => { try { return new URL(value, base).href; } catch { return value; } };
  for (const image of holder.querySelectorAll("img[src]")) {
    image.addEventListener("error", () => { image.src = stored(image.src); }, { once: true });
    image.src = resolve(image.getAttribute("src"), fileUrl(folder));
  }
  for (const link of holder.querySelectorAll("a[href]")) {
    link.href = resolve(link.getAttribute("href"), pageUrl(folder));
    link.target = "_blank";
    link.rel = "noopener";
  }
  return holder;
}

// The transcript keeps a model's reasoning as plain text, but models write it as markdown, often with maths. Tags in it are shown, not used.
function formatReasoning(page, folder) {
  const renderer = new marked.Renderer();
  renderer.html = ({ text }) => text.replaceAll("&", "&amp;").replaceAll("<", "&lt;");
  for (const summary of page.querySelectorAll("details > summary")) {
    const block = summary.nextElementSibling;
    if (summary.textContent.trim() !== "Reasoning" || block?.tagName !== "PRE") continue;
    const reasoning = markdown(block.textContent, folder, { breaks: true, renderer });
    reasoning.className = "reasoning";
    block.replaceWith(reasoning);
  }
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

const models = () => trial.outputs.filter((p) => /\.(step|stp)$/i.test(p));

// The PCB for a STEP file of its case, if the trial says where it goes.
async function inside(path) {
  if (!trial.has.includes(PLACED) || !output("gerbers.zip")) return null;
  const at = await json(fileUrl(PLACED));
  if (at.model !== path) return null;
  const zip = await (await get(fileUrl(output("gerbers.zip")))).arrayBuffer();
  return { ...Gerber3D.read(await Gerber.read(zip)), at };
}

// A STEP file in 3D, with a choice if there are more.
async function solid(path = models()[0]) {
  const holder = el("div", { class: "board" }), bytes = await (await get(fileUrl(path))).arrayBuffer();
  let problem;
  const [meshes, pcb] = await Promise.all([Solid.read(bytes), inside(path).catch((error) => { problem = error; })]);
  const view = new Solid(meshes, pcb);
  if (problem) view.bar.after(el("p", { class: "error" }, `The PCB isn't shown: ${problem.message}`));
  view.bar.append(outside(pageUrl(path), "Open the file"));
  if (models().length > 1) {
    const pick = el("select", { "aria-label": "Which model", onchange: async () => {
      const turn = shown;
      let next;
      try { next = await solid(pick.value); } catch (error) { next = el("p", { class: "error" }, error.message); }
      if (turn === shown) holder.replaceChildren(next);
    } }, ...models().map((p) => el("option", { value: p }, p.split("/output/").at(-1))));
    pick.value = path;
    view.bar.prepend(pick);
  }
  holder.append(view.host);
  return holder;
}

function tabs() {
  const found = [{ id: "scoring", label: "Scoring" }];
  if (index.trials.length > 1) found.push({ id: "compare", label: "Compare boards" });
  const documents = Object.entries(DOCUMENTS).map(([name, label]) => ({ id: name.split(".")[0], label, path: output(name) })).filter((d) => d.path);
  // The ids are in links that people have shared, so they stay when a label changes: board is PCB, and pcb is Fabrication.
  if (output("gerbers.zip")) found.push({ id: "board", label: "PCB" });
  found.push(...documents.filter((d) => d.id === "schematic"));
  if (models().length) found.push({ id: "3d", label: "3D" });
  if (trial.has.includes(ANGLES)) found.push({ id: "angles", label: "Angle error" });
  found.push({ id: "brief", label: "Brief", path: trial.has.includes("brief.md") ? "brief.md" : null });
  found.push(...documents.filter((d) => d.id !== "schematic"));
  if (trial.outputs.length) found.push({ id: "files", label: "Files" });
  if (trial.has.includes("trajectory.md")) found.push({ id: "transcript", label: "Transcript", path: "trajectory.md" });
  return found;
}

// The BOM with what each part costs. A part is red if the model's own estimate is far from the price used in scoring.
async function bomPage(path) {
  const [head, ...rows] = csv(await text(fileUrl(path)));
  const optional = (name) => (trial.has.includes(name) ? json(fileUrl(name)).catch(() => null) : null);
  const [cost, facts, whole, estimate] = await Promise.all([optional("cost.json"), optional("board-facts.json"), optional("total.json"),
    output("cost.csv") ? text(fileUrl(output("cost.csv"))).then((t) => objects(csv(t))).catch(() => []) : []]);
  const { boards, total, of } = Prices.work({ bom: objects([head, ...rows]), cost: cost || whole?.cost, facts, estimate });
  const found = rows.map((r) => of.get(r[head.findIndex((name) => name.trim() === "ref")]?.split(/[,; ]+/)[0]));
  if (!found.some((p) => p && (p.scored !== null || p.model !== null))) return table([head, ...rows]);
  const estimated = found.some((p) => p && p.model !== null), number = boards === 1 ? "one board" : `${boards} boards`;
  const after = head.findIndex((name) => name.trim() === "value") + 1 || head.length;  // early on, as footprints are long enough to push it out of view
  const priced = (cells, extra) => [...cells.slice(0, after), ...extra.slice(0, estimated ? 2 : 1), ...cells.slice(after)];
  const page = table([priced(head, [`Price Each${boards ? ` @${boards}` : ""}`, "Model's estimate"]),
    ...rows.map((r, i) => priced(head.map((_, c) => r[c] ?? ""), [Prices.dollars(found[i]?.scored), Prices.dollars(found[i]?.model)]))]);
  page.classList.add("bom");
  [...page.tBodies[0].rows].forEach((line, i) => line.classList.toggle("differs", Boolean(found[i]?.differs)));
  return el("div", {}, el("p", {}, total === null ? "" : `Parts for each board: $${total.toFixed(2)}. `,
    el("span", { class: "note" }, `Prices are the ones used in scoring, mostly LCSC's${boards ? `, buying for ${number}` : ""}. `,
      estimated ? "Red: the model's own estimate is more than 20% and $0.20 a board away." : "The model gave no estimate for single parts.")), page);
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

// Go to the board and mark something on it: {pads}, {net}, or {pads, nets, places}.
async function point(what) {
  await show("board");
  try {
    (await loadBoard()).mark(what);
  } catch { /* show() has put the reason on the page */ }
}

async function contents(tab) {
  if (tab.id === "board") return { node: (await loadBoard()).host, full: true };
  if (tab.id === "3d") return { node: await solid(), full: true };
  if (tab.id === "angles") return { node: Angles.page(await json(fileUrl(ANGLES)), table) };
  if (tab.id === "compare") {
    focus ??= params.get("check");  // the check that was being read
    return { node: await comparison() };
  }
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
  if (tab.id === "bom") return { node: await bomPage(tab.path) };
  const source = await text(fileUrl(tab.path));
  if (tab.path.endsWith(".csv")) return { node: table(csv(source)) };
  const page = markdown(source, tab.path);
  if (tab.id === "transcript") {
    page.classList.add("transcript");
    formatReasoning(page, tab.path);
  }
  return { node: page };
}

const wide = () => matchMedia("(min-width: 1000px)").matches;
const address = () => history.replaceState(null, "", `?${params.toString().replaceAll("%2F", "/")}`);

let shown = 0;  // so that a slow file can't replace one that was asked for later
async function show(id) {
  const all = tabs();
  let tab = all.find((t) => t.id === id) || all[0];
  if (wide() && tab.id === "scoring") tab = all.find((t) => !["scoring", "compare"].includes(t.id));
  wanted = tab.id;
  document.body.classList.toggle("scoring", tab.id === "scoring");
  document.body.classList.toggle("comparing", tab.id === "compare");
  for (const button of $("tabs").children) button.setAttribute("aria-selected", String(button.dataset.tab === tab.id));
  params.set("trial", trial.trial);
  params.set("show", tab.id);
  address();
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
  if (tab.id === "compare") settle(panel);
}

// ---- The scoring, for one board and for all of them

// Checks opened for one board and in the comparison, and groups closed. They are kept when another board is picked.
const opened = new Set(), compared = new Set(), closed = new Set();
let focus = params.get("check");  // the check to go to once it's on the page: its ID, or its key if it has none

// Each item's commonest answer over the reviews, the lower one if tied, as in report.py. lost: its share of the final score.
function agreed(runs, together) {
  const found = new Map();
  for (const run of runs) {
    const counted = run.items.filter((i) => i.answer in POINTS).reduce((sum, i) => sum + i.weight, 0);
    for (const item of run.items) {
      if (!found.has(item.id)) found.set(item.id, { id: item.id, weight: item.weight, given: [], lost: 0 });
      const entry = found.get(item.id);
      entry.given.push({ ...item, model: run.model });
      if (item.answer in POINTS) entry.lost += (item.weight * (1 - POINTS[item.answer])) / counted / runs.length;
    }
  }
  if (together) {  // each item's marks are averaged first, then weighted: as in pcb_checks/checklist.py
    const marks = [...found.values()].map((entry) => [entry, entry.given.filter((i) => i.answer in POINTS).map((i) => POINTS[i.answer])]).filter(([, m]) => m.length);
    const counted = marks.reduce((sum, [entry]) => sum + entry.weight, 0);
    for (const [entry, m] of marks) entry.lost = (entry.weight * (1 - m.reduce((a, b) => a + b) / m.length)) / counted;
  }
  for (const entry of found.values()) {
    const votes = (answer) => entry.given.filter((i) => i.answer === answer).length;
    entry.answer = [...new Set(entry.given.map((i) => i.answer))].sort((a, b) => votes(b) - votes(a) || ORDER.indexOf(a) - ORDER.indexOf(b))[0];
    entry.votes = votes(entry.answer);
    entry.chosen = entry.given.find((i) => i.answer === entry.answer);
  }
  return [...found.values()];
}

// Everything a board was scored on, in one shape: groups of checks, each with an answer, its evidence and the rule behind it.
async function reviewGroup(of, kind, electrical) {
  const review = await json(fileUrl(`review-${kind}.json`, of));
  const rules = await json(fileUrl(`rules-${kind}.json`, of)).catch(() => null);
  const marks = of.has.includes("marks.json") ? (await json(fileUrl("marks.json", of)).catch(() => ({})))[kind] || {} : {};
  const byId = new Map((rules?.items || []).map((i) => [i.id, i])), runs = review.runs;
  const name = (id) => [byId.get(id)?.ref, words(id)].filter(Boolean).join(" ");
  const capped = electrical?.fatal.some((f) => [kind, "both"].includes(f.review)) && review.score > electrical.cap;
  return {
    id: kind, title: review.title, score: percent(capped ? electrical.cap : review.score, 1), chip: rules?.pins_of,
    warning: [capped ? `Capped from ${percent(review.score, 1)} by a fatal electrical fault.` : null,
      review.fatal?.length ? `Fatal, so the whole board fails: ${review.fatal.map(name).join(", ")}.` : null,
      review.settle && !review.final ? `Not final. The reviewers disagree, so a person has to decide: ${Object.keys(review.settle).map(name).join(", ")}.` : null,
    ].filter(Boolean).join(" ") || null,
    how: `Checked by ${review.model} against ${review.source}. `
      + (review.settle ? `Each reviewer answered what the script couldn't, and each check's marks are the mean of theirs. ` : runs.length > 1 ? `The score is the mean of ${runs.length} reviews: ${runs.map((r) => percent(r.score, 1)).join(", ")}. ` : "")
      + "Unclear and n/a items don't count. The number beside a check is how many points it took off the score." + (rules ? "" : " The rules for this review aren't saved with the results."),
    checks: agreed(runs, Boolean(review.settle)).map((item) => {
      const rule = byId.get(item.id);
      return {
        key: `${kind}.${item.id}`, ref: rule?.ref, name: words(item.id), answer: item.answer, label: words(item.answer), evidence: item.chosen.evidence, headline: of.headlines?.[kind]?.[item.id],
        lost: item.lost, bad: item.lost > 0, weight: item.weight, rule: rule?.rule, page: rule?.page, show: rule?.show, marks: marks[item.id],
        basis: [{ script: "measured by script", person: "decided by a person" }[item.chosen.by] || (item.votes < runs.length && item.chosen.model), item.votes < runs.length ? `${item.votes} of ${runs.length} reviews` : null].filter(Boolean).join(", "),
        others: item.given.filter((i) => i.answer !== item.answer),
      };
    }),
  };
}

async function checksGroup(of) {
  const checks = Object.entries(await json(fileUrl(of.checks || "verifier/checks.json", of)));
  return {
    id: "checks", title: "Automatic checks", score: `${checks.filter(([, c]) => c.passed).length}/${checks.length}`,
    checks: checks.map(([name, check], i) => ({
      key: `checks.${name}`, ref: `A${i + 1}`, name: words(name), answer: check.passed ? "yes" : "no", label: check.passed ? "Pass" : "Fail",
      evidence: check.detail, bad: !check.passed,
    })),
  };
}

const electricalGroup = (electrical) => ({
  id: "electrical", title: "Electrical checks", score: electrical.fatal.length ? `${electrical.fatal.length} fatal` : "No fatal faults",
  checks: [...Map.groupBy(electrical.fatal, (f) => f.check)].map(([name, faults]) => ({
    key: `electrical.${name}`, name: words(name), answer: "no", label: "Fatal", evidence: faults.map((f) => f.detail).join("; "), bad: true,
  })),
});

// The board's total and the figures behind it, if the benchmark makes one.
function resultGroup({ total, failed, without_failing, figures }) {
  return {
    id: "result", title: "Total", score: total === null ? "Not final" : percent(total, 1), figures, checks: [],
    warning: failed.length ? `The board fails: ${failed.join(", ").replaceAll("_", " ")}.${without_failing ? ` Its marks alone would give ${percent(without_failing, 1)}.` : ""}` : null,
  };
}

async function scored(of) {
  const electrical = of.has.includes("electrical.json") ? await json(fileUrl("electrical.json", of)).catch(() => null) : null;
  const failed = (error) => ({ error: error.message });
  return Promise.all([
    ...(of.result ? [resultGroup(of.result)] : []),
    ...of.reviews.map((kind) => reviewGroup(of, kind, electrical).catch(failed)),
    ...(electrical ? [electricalGroup(electrical)] : []),
    ...(of.has.includes("verifier/checks.json") ? [checksGroup(of).catch(failed)] : []),
  ]);
}

// Reviewers cite datasheets as markdown links. The rest of what they write is plain text, so only links are read, and only to the web.
const LINK = /\[([^[\]]+)\]\((https?:\/\/(?:[^\s()]|\([^\s()]*\))+)\)/g;

// Text with its links, and each part, pin and net it names as a button that shows it on the board, if there is one.
function linked(text, on, chip) {
  const pieces = [];
  let end = 0;
  for (const match of text.matchAll(LINK)) {
    pieces.push(...named(text.slice(end, match.index), on, chip), outside(match[2], match[1]));
    end = match.index + match[0].length;
  }
  return [...pieces, ...named(text.slice(end), on, chip)];
}

function named(text, on, chip) {
  if (!on) return [text];
  return on.find(text, chip).map((piece) => (typeof piece === "string" ? piece
    : el("button", { type: "button", class: "link", title: "Show on the board", onclick: () => point(piece.net ? { net: piece.net } : { pads: piece.pads }) }, piece.text)));
}

// A button that marks everything a text names, the pins that its rule is about, and the nets and places that its check recorded.
function pointer(text, on, chip, { show = [], marks } = {}) {
  if (!on) return null;
  const pieces = on.find(text.replace(LINK, "$1"), chip), pads = [...new Set([...on.pins(show), ...pieces.flatMap((piece) => piece.pads || [])])];
  const small = (net) => (on.nets.get(net)?.length || 99) <= 25;  // the tracks of a supply or ground would cover the board
  const nets = [...new Set(marks?.nets.length ? marks.nets : pieces.map((piece) => piece.net).filter((net) => net && small(net)))], places = marks?.at || [];
  if (!pads.length && !nets.length && !places.length) return null;
  return el("button", { type: "button", class: "small point", onclick: () => point(nets.length || places.length ? { pads, nets, places } : { pads }) },
    places.length ? `Show on board (${places.length} marked)` : "Show on board");
}

// A result beside its goal, as in "4.6–5.0 A / 4.5–5.1 A", or whatever there is of them.
const against = ({ value, goal }) => [value, goal].filter(Boolean).join(" / ");
const headline = (check) => (check.headline ? el("span", { class: "headline", title: "Result / goal" }, against(check.headline)) : null);

const answerClass = (answer) => (answer in POINTS ? answer : "none");
const answerText = (check) => el("span", { class: `answer ${answerClass(check.answer)}` }, check.label);

function ruleText(check) {
  if (!check.rule) return null;
  return el("details", { class: "more" }, el("summary", {}, "The rule"), el("p", {}, check.rule),
    el("p", { class: "note" }, `Weight ${check.weight}${check.page ? `, page ${check.page} of the reference` : ""}. ID in the results files: ${check.key.split(".").slice(1).join(".")}.`));
}

// Keep what is open, and put the last check opened in the address, so that a link can be shared.
function remember(check, open, where = opened) {
  const code = check.ref || check.key;
  if (open) {
    where.add(check.key);
    params.set("check", code);
  } else {
    where.delete(check.key);
    if (params.get("check") === code) params.delete("check");
  }
  address();
}

const isFocus = (check) => focus !== null && [check.ref, check.key].includes(focus);

function checkRow(check, on, chip) {
  const row = el("details", { "data-key": check.key },
    el("summary", {}, el("span", { class: "ref" }, check.ref || ""), el("span", { class: "what" }, el("span", { class: "name" }, check.name), headline(check)), answerText(check),
      el("span", { class: "lost-points", title: "Points lost" }, check.lost ? `-${(check.lost * 100).toFixed(1)}` : "")),
    el("div", { class: "body" },
      el("p", {}, ...(check.evidence ? linked(check.evidence, on, chip) : ["No details were recorded."]), check.basis ? el("span", { class: "note" }, ` (${check.basis})`) : null),
      el("div", { class: "actions" }, pointer(check.evidence || "", on, chip, check),
        index.trials.length > 1 ? el("button", { type: "button", class: "small", onclick: () => compare(check) }, "Compare boards") : null),
      ruleText(check),
      check.others?.length ? el("details", { class: "more" }, el("summary", {}, "The other answers"),
        ...check.others.map((i) => el("p", {}, el("span", { class: `answer ${answerClass(i.answer)}` }, words(i.answer)), i.model ? ` (${i.model})` : "", ". ", ...linked(i.evidence, on, chip)))) : null));
  row.open = opened.has(check.key);
  row.addEventListener("toggle", () => { if (row.open !== opened.has(check.key)) remember(check, row.open); });
  return el("li", { class: check.bad ? "" : "full" }, row);
}

function groupSection(group, on) {
  if (group.error) return el("p", { class: "error" }, group.error);
  const section = el("details", { class: "group" },
    el("summary", { class: "head" }, el("h2", {}, group.title), el("strong", {}, group.score)),
    group.warning ? el("p", { class: "error" }, group.warning) : null,
    group.how ? el("details", { class: "more" }, el("summary", {}, "How this was scored"), el("p", {}, group.how)) : null,
    group.figures ? el("dl", { class: "figures" }, ...group.figures.map((f) => el("div", {}, el("dt", {}, f.name), el("dd", {}, f.value, f.goal ? el("span", { class: "headline", title: "Full marks at this" }, ` / ${f.goal}`) : null)))) : null,
    group.checks.length ? el("ul", { class: "items" }, ...group.checks.map((c) => checkRow(c, on, group.chip))) : null);
  section.open = !closed.has(group.id);
  section.addEventListener("toggle", () => (section.open ? closed.delete(group.id) : closed.add(group.id)));
  return section;
}

// Open all the checks in a list, or close them if they all are.
function openAll(rows) {
  const button = el("button", { type: "button", class: "small" });
  const allOpen = () => rows().every((r) => r.open);
  const update = () => { button.textContent = rows().length && allOpen() ? "Close all" : "Open all"; };
  button.addEventListener("click", () => { 
    const open = !allOpen();
    for (const r of rows()) {
      if (open) opened.add(r.dataset.key);
      else opened.delete(r.dataset.key);
      r.open = open;
    }
    update();
  });
  return { button, update };
}

async function scoring() {
  const of = trial, panel = $("scoring"), top = panel.scrollTop;
  panel.replaceChildren(el("p", { class: "note" }, "Loading"));
  const on = output("gerbers.zip") ? await netlist : null;
  const groups = await scored(of);
  if (of !== trial) return;  // another was picked while this loaded
  const target = groups.flatMap((g) => g.checks || []).find(isFocus);
  if (target) {
    opened.add(target.key);
    closed.delete(groups.find((g) => g.checks?.includes(target)).id);
    if (!target.bad) panel.classList.remove("lost");
  }
  const only = el("input", { type: "checkbox", onchange: () => panel.classList.toggle("lost", only.checked) });
  only.checked = panel.classList.contains("lost");
  const sections = groups.map((g) => groupSection(g, on));
  const all = openAll(() => [...panel.querySelectorAll("details[data-key]")]);
  const body = el("div", {}, el("div", { class: "filter" }, el("label", {}, only, " Only show what lost marks"), all.button), ...sections);
  body.addEventListener("toggle", all.update, true);
  panel.replaceChildren(body);
  all.update();
  panel.scrollTop = top;  // the same checks, so that boards can be compared in place
  if (!target || wanted === "compare") return;
  focus = null;
  const row = panel.querySelector(`[data-key="${CSS.escape(target.key)}"]`);
  row.scrollIntoView({ block: "center" });
  if (wanted === "board") row.querySelector(".point")?.click();
}

// ---- Every board side by side

function compare(check) {
  compared.add(check.key);
  focus = check.key;
  params.set("check", check.ref || check.key);
  show("compare");
}

// Open one board at a check, with what the check is about marked on it.
function openBoard(name, check) {
  opened.add(check.key);
  focus = check.key;
  wanted = wide() ? "board" : "scoring";
  pick(name);
}

async function comparison() {
  const boards = index.trials, all = await Promise.all(boards.map(scored));
  const groups = new Map();  // id -> {title, scores, checks: key -> {check, answers}}, with an answer or undefined for each board
  all.forEach((found, b) => found.forEach((group) => {
    if (group.error) return;
    if (!groups.has(group.id)) groups.set(group.id, { title: group.title, scores: [], figures: new Map(), checks: new Map() });
    const into = groups.get(group.id);
    into.scores[b] = group.score;
    for (const figure of group.figures || []) {
      if (!into.figures.has(figure.name)) into.figures.set(figure.name, []);
      into.figures.get(figure.name)[b] = against(figure);
    }
    for (const check of group.checks) {
      if (!into.checks.has(check.key)) into.checks.set(check.key, { check, answers: [] });
      into.checks.get(check.key).answers[b] = check;
    }
  }));

  // Shown on a phone, where there is no room for a column each.
  const perBoard = (values) => el("ul", { class: "each" }, ...boards.map((t, b) => el("li", {}, el("span", {}, t.label), " ", values[b] || "-")));
  const width = boards.length + 1, holder = el("div", { class: "compare" });
  const figureRow = (name, values) => el("tr", {}, el("th", { scope: "row" }, name, perBoard(values)),
    ...boards.map((t, b) => el("td", { class: "cell", "data-board": t.trial }, values[b] || "-")));
  const bodies = [el("tbody", {}, figureRow("Time", boards.map((t) => t.agent_s && minutes(t.agent_s))),
    figureRow("API cost", boards.map((t) => t.cost_usd && `$${t.cost_usd.toFixed(2)}`)))];
  for (const { title, scores, figures, checks } of groups.values()) {
    const body = el("tbody", {}, el("tr", { class: "title" }, el("th", { scope: "rowgroup" }, title, perBoard(scores)),
      ...boards.map((t, b) => el("td", { class: "cell", "data-board": t.trial }, scores[b] || "-"))));
    for (const [name, values] of figures) body.append(figureRow(name, values));
    for (const { check, answers } of checks.values()) body.append(...compareRow(check, answers, boards, width));
    bodies.push(body);
  }
  const only = el("input", { type: "checkbox", onchange: () => holder.classList.toggle("lost", only.checked) });
  const measured = (await Promise.all(boards.map(async (of) => ({ label: of.label, found: of.has.includes(ANGLES) ? await json(fileUrl(ANGLES, of)).catch(() => null) : null }))))
    .filter((b) => b.found);
  if (measured.length > 1) holder.append(Angles.compare(measured));
  const errors = all.flatMap((found, b) => found.filter((g) => g.error).map((g) => el("p", { class: "error" }, `${boards[b].label}: ${g.error}`)));
  holder.append(el("div", { class: "filter" }, el("label", {}, only, " Only show checks that a board lost marks on")), ...errors,
    el("table", {}, el("thead", {}, el("tr", {}, el("th", { scope: "col" }, "Check"),
      ...boards.map((t) => el("th", { scope: "col", class: "cell", "data-board": t.trial }, t.label)))), ...bodies));
  return holder;
}

function compareRow(check, answers, boards, width) {
  const given = boards.map((board, b) => ({ board, answer: answers[b] })).filter((g) => g.answer);
  const labels = [...new Set(given.toSorted((x, y) => ORDER.indexOf(x.answer.answer) - ORDER.indexOf(y.answer.answer)).map((g) => g.answer.label))];
  const groups = labels.map((label) => given.filter((g) => g.answer.label === label));
  const button = el("button", { type: "button", class: "open" }, el("span", { class: "ref" }, check.ref || ""), el("span", { class: "name" }, check.name),
    el("span", { class: "counts" }, ...groups.map((g) => el("span", { class: `answer ${answerClass(g[0].answer.answer)}` }, `${g.length} ${g[0].answer.label.toLowerCase()}`))));
  const full = given.some((g) => g.answer.bad) ? "" : "full";
  const row = el("tr", { class: `check ${full}`, "data-key": check.key }, el("th", { scope: "row" }, button),
    ...boards.map((t, b) => el("td", { class: "cell", "data-board": t.trial }, ...(answers[b] ? [answerText(answers[b]), headline(answers[b])] : ["-"]))));
  const why = el("tr", { class: `why ${full}` });
  const set = (open) => {
    if (open && !why.firstChild) {
      why.append(el("td", { colspan: width }, ruleText(check), ...groups.flatMap((group) => group.map(({ board, answer }) => el("div", { class: "reason" },
        answerText(answer),
        el("div", {}, el("button", { type: "button", class: "link", title: "Open this board at this check", onclick: () => openBoard(board.trial, answer) }, board.label), headline(answer)),
        el("p", {}, ...linked(answer.evidence || "No details were recorded."), answer.basis ? el("span", { class: "note" }, ` (${answer.basis})`) : null))))));
    }
    why.hidden = !open;
    button.setAttribute("aria-expanded", String(open));
  };
  set(compared.has(check.key) || isFocus(check));
  row.addEventListener("click", () => {
    remember(check, why.hidden, compared);
    set(why.hidden);
  });
  return [row, why];
}

// After the comparison is on the page: mark the board that is picked, and go to the check that was asked for.
function settle(panel) {
  for (const cell of panel.querySelectorAll("[data-board]")) cell.classList.toggle("picked", cell.dataset.board === trial.trial);
  if (focus === null) return;
  const row = [...panel.querySelectorAll("tr.check")].find((r) => r.dataset.key === focus || r.querySelector(".ref").textContent === focus);
  focus = null;
  if (!row) return;
  compared.add(row.dataset.key);
  row.scrollIntoView({ block: "center" });
}

// ---- The page

async function pick(name) {
  trial = index.trials.find((t) => t.trial === name) || index.trials[0];
  $("trial").value = trial.trial;
  document.title = `${trial.label} - benchmark viewer`;
  const figure = (label, value) => el("div", {}, el("dt", {}, label), el("dd", {}, value));
  const figures = [];
  if (trial.effort) figures.push(figure("Effort", trial.effort));
  if (trial.tools) figures.push(figure("Tools", trial.tools));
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

// A link from when there was one viewer has ref=dev in it: dev's results need dev's viewer.
const moved = location.hostname.endsWith(".github.io") && BRANCH === "main" && params.get("repo") === PUBLISHED.repo && params.get("ref") === "dev";

let at;
async function start() {
  if (moved) {
    location.replace(location.href.replace("/viewer/", "/dev/viewer/"));
    return;
  }
  try {
    at = source();
    index = await json(`${at.raw}viewer.json`);
  } catch (error) {
    $("document").replaceChildren(el("p", { class: "error" }, error.message));
    return;
  }
  if (at.report) $("report").href = at.report;
  else $("report").hidden = true;
  $("trial").append(...index.trials.map((t) => el("option", { value: t.trial }, t.label)));
  $("trial").addEventListener("change", () => pick($("trial").value));
  matchMedia("(min-width: 1000px)").addEventListener("change", () => show(wanted));
  pick(params.get("trial"));
}

start();
