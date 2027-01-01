// What each part in a BOM costs: the price used in scoring, and the model's own estimate if its cost.csv has one for the part.
"use strict";

const Prices = (() => {
  const plain = (text) => text.toUpperCase().replace(/[^A-Z0-9]/g, "");
  // How far apart the two can be for the parts of one board. Both must be passed: a model that counts a whole strip of 100 resistors for 5 boards
  // is several times out, over a few cents.
  const APART = 0.2, DOLLARS = 0.2;

  // The different parts, as parts_list() in pcb_checks/cost.py groups them: [{key, name, refs}]
  function group(bom) {
    const parts = new Map();
    for (const row of bom) {
      const key = row.lcsc || row.mpn || row.value || "";
      if (!parts.has(key)) parts.set(key, { key, refs: [] });
      const part = parts.get(key);
      part.name = row.mpn || row.value || "";
      part.refs.push(...(row.ref || "").split(/[,; ]+/).filter(Boolean));
    }
    return [...parts.values()];
  }

  // The refs a line names, with those inside a range such as U3-U5.
  function refsIn(text, known) {
    const found = [];
    for (const [, letters, from, , letters2, to] of text.matchAll(/\b([A-Z]+)(\d+)(\s*[-\u2013]\s*([A-Z]*)(\d+))?\b/g)) {
      const last = to && (!letters2 || letters2 === letters) && to - from < 100 ? Number(to) : Number(from);
      for (let n = Number(from); n <= last; n++) if (known.has(letters + n)) found.push(letters + n);
    }
    return found;
  }

  // The one part that a line of cost.csv is about, or null if it covers several or none. Models word these lines as they like.
  function partOf(item, parts) {
    const byRef = new Map(parts.flatMap((part) => part.refs.map((ref) => [ref, part]))), named = new Set();
    for (const word of item.split(/[\s,;]+/)) {
      const code = plain(word);
      if (code.length < 5 || !/[A-Z]/.test(code) || !/\d/.test(code)) continue;
      const same = parts.filter((part) => [plain(part.key), plain(part.name)].includes(code));
      for (const part of same.length ? same : parts.filter((p) => plain(p.name).startsWith(code))) named.add(part);
    }
    if (!named.size) return null;  // refs alone don't say that the line is a part's price: it may be for fitting it
    for (const ref of refsIn(item, byRef)) named.add(byRef.get(ref));
    return named.size === 1 ? [...named][0] : null;
  }

  // bom and estimate: rows of bom.csv and cost.csv as objects. cost: cost.json, or the same inside total.json. facts: board-facts.json.
  // Gives {boards, total, of: ref -> {scored, model, differs}}, in US$ for one piece. total is the parts of one board.
  function work({ bom, cost, facts, estimate = [] }) {
    const parts = group(bom), of = new Map();
    const boards = Number(Object.keys(cost || {}).map((key) => key.match(/^assembly_for_(\d+)$/)?.[1]).find(Boolean)) || (facts ? 1 : null);
    const lines = new Map((facts?.lines || []).flatMap((line) => line.refs.map((ref) => [ref, line.total_usd])));
    const scored = (part) => cost?.parts?.[`${part.key} ${part.name}`.trim()] ?? lines.get(part.refs[0]);
    const model = new Map();
    for (const { item = "", usd = "" } of estimate) {
      const part = usd.trim() && Number.isFinite(Number(usd)) ? partOf(item, parts) : null;
      if (part) model.set(part, (model.get(part) || 0) + Number(usd));
    }
    for (const part of parts) {
      const ours = scored(part), theirs = model.get(part), count = part.refs.length, gap = Math.abs(ours - theirs);
      const price = { scored: ours === undefined ? null : ours / count, model: theirs === undefined ? null : theirs / count,
        differs: gap > DOLLARS && gap > APART * ours };
      for (const ref of part.refs) of.set(ref, price);
    }
    return { boards, total: cost?.parts_usd ?? facts?.total_usd ?? null, of };
  }

  const dollars = (value) => (value === null || value === undefined ? "-" : `$${value.toFixed(value < 0.1 ? 4 : 2)}`);

  return { work, dollars };
})();
