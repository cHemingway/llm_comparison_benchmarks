// An interactive view of a board: its Gerbers, with the parts, pins and nets of its netlist on top.
//
// A net is found by following the copper in the Gerbers from its pads, through the plated holes. So what lights up is
// what the board would really connect, whatever the netlist says.
"use strict";

// The netlist and BOM, arranged for looking things up. rows: objects made from the CSV files.
class Netlist {
  constructor(pads, bom, design) {
    this.pads = pads.map((p) => ({ ref: p.ref, pin: p.pin, net: p.net || "", side: p.side, x: Number(p.x_mm), y: Number(p.y_mm) }));
    this.parts = Map.groupBy(this.pads, (p) => p.ref);
    this.nets = Map.groupBy(this.pads.filter((p) => p.net), (p) => p.net);
    this.bom = new Map(bom.map((row) => [row.ref, row]));
    this.design = design;
    // KiCad puts the sheet's name before a net's. People leave it out.
    this.short = new Map();
    for (const net of this.nets.keys()) {
      const name = net.split("/").at(-1);
      this.short.set(name, this.short.has(name) ? null : net);
    }
    const names = [...new Set([...this.nets.keys(), ...this.short.keys()])].filter((n) => n.length > 1).sort((a, b) => b.length - a.length);
    const nets = names.map((n) => n.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("|");
    const named = `(?<![\\w+/.-])(?:([A-Za-z]+)(\\d+)(?:\\.(\\w+)|[-\u2013]([A-Za-z]*)(\\d+))?(?!\\w)${nets ? `|(${nets})(?!\\w)` : ""})`;
    this.pattern = new RegExp(`${named}|(?<pin>(?!))`, "g");
    this.withPins = new RegExp(`${named}|\\b[A-Z]+_\\w+ \\(pin (?<pin>\\d+)\\)`, "g");
  }

  describe(ref) {
    const row = this.bom.get(ref);
    return row ? [...new Set([row.value, row.mpn])].filter(Boolean).join(", ") : "not in the BOM";
  }

  // Splits a sentence into text and the parts, pins and nets it names: [string | {text, pads} | {text, net}].
  // chip: the part meant by "VREG_AVDD (pin 46)", as a role or a reference.
  find(text, chip) {
    const pieces = [];
    let end = 0;
    for (const match of text.matchAll(chip ? this.withPins : this.pattern)) {
      if (match.groups.pin) {
        const pads = this.pins([`${chip}.${match.groups.pin}`]);
        if (!pads.length) continue;
        pieces.push(text.slice(end, match.index), { text: match[0], pads });
        end = match.index + match[0].length;
        continue;
      }
      const [, letters, digits, pin, letters2, last, net] = match;
      let shown = match[0], pads;
      if (net) pads = null;
      else {
        const ref = letters + digits;
        if (last && (!letters2 || letters2 === letters) && Number(last) > Number(digits) && Number(last) - Number(digits) < 100) {
          pads = [];
          for (let n = Number(digits); n <= Number(last); n++) pads.push(...(this.parts.get(letters + n) || []));
        } else if (pin && this.parts.get(ref)?.some((p) => p.pin === pin)) pads = this.parts.get(ref).filter((p) => p.pin === pin);
        else { pads = this.parts.get(ref); shown = ref; }
        if (!pads?.length) {
          const named = this.nets.has(match[0]) ? match[0] : this.short.get(match[0]);
          if (!named) continue;
          pieces.push(text.slice(end, match.index), { text: match[0], net: named });
          end = match.index + match[0].length;
          continue;
        }
      }
      const name = net && (this.nets.has(net) ? net : this.short.get(net));
      if (net && !name) continue;
      pieces.push(text.slice(end, match.index), pads ? { text: shown, pads } : { text: shown, net: name });
      end = match.index + shown.length;
    }
    return [...pieces, text.slice(end)].filter((p) => p !== "");
  }

  // "mcu.21" or "U1.21": a role from design.json or a reference, and a pin.
  pins(names) {
    return names.flatMap((name) => {
      const [part, pin] = name.split(".");
      return (this.parts.get(this.design[part] || part) || []).filter((p) => !pin || p.pin === pin);
    });
  }
}

// The outline of a straight line with round ends.
function capsule(width, [x1, y1, x2, y2]) {
  const way = Math.atan2(y2 - y1, x2 - x1), out = [];
  for (const [x, y, from] of [[x2, y2, way - Math.PI / 2], [x1, y1, way + Math.PI / 2]]) {
    for (let i = 0; i <= 12; i++) {
      const at = from + i * Math.PI / 12;
      out.push(x + width / 2 * Math.cos(at), y + width / 2 * Math.sin(at));
    }
  }
  return out;
}

class Board {
  static COPPER = ["#d0564c", "#c79a2e", "#3f9e6b", "#4b86d6", "#9a6bd0", "#4aa5ad"];
  static MARK = "#ffe14d";
  static FAULT = "#ff3b5c";

  constructor(gerbers, netlist) {
    this.netlist = netlist;
    this.holes = gerbers.holes;
    this.copper = gerbers.layers.filter((l) => l.type === "copper").sort((a, b) => a.order - b.order);
    if (!this.copper.length) throw new Error(`No copper could be read from the Gerbers. ${gerbers.problems.join(". ")}`);
    this.copper.forEach((l, i) => Object.assign(l, {
      label: i === 0 ? "Top copper" : i === this.copper.length - 1 ? "Bottom copper" : `Inner ${i + 1}`,  // counted from the top, as in Gerber files

      colour: Board.COPPER[i === this.copper.length - 1 ? 3 : i === 3 ? 4 : i % 6], shown: i === 0 }));
    this.others = gerbers.layers.filter((l) => l.type !== "copper");
    for (const l of this.others) {
      Object.assign(l, l.type === "outline" ? { label: "Outline", colour: "#e8e8e8", shown: true }
        : l.type === "silk" ? { label: `${l.side === "top" ? "Top" : "Bottom"} silkscreen`, colour: "#d8dde2", shown: l.side === "top" }
          : { label: `${l.side === "top" ? "Top" : "Bottom"} mask openings`, colour: "#b48ad8", shown: false });
    }
    this.others.sort((a, b) => ["outline", "silk", "mask"].indexOf(a.type) - ["outline", "silk", "mask"].indexOf(b.type) || (a.side === "top" ? -1 : 1));
    this.layers = [...this.copper, ...this.others];
    for (const l of this.layers) l.paths = l.steps.map((s) => Board.paths(s));
    this.bounds = Board.around(this.others.filter((l) => l.type === "outline").concat(this.copper).slice(0, 1));
    this.fromBelow = false;
    this.marked = null;
    this.build(gerbers.problems);
  }

  static paths(step) {
    const line = (path, points, close) => {
      path.moveTo(points[0], points[1]);
      for (let i = 2; i < points.length; i += 2) path.lineTo(points[i], points[i + 1]);
      if (close) path.closePath();
    };
    const fill = new Path2D();
    for (const c of step.fills) line(fill, c, true);
    const strokes = [...step.strokes].map(([width, lines]) => {
      const path = new Path2D();
      for (const points of lines) line(path, points, false);
      return [width, path];
    });
    return { clear: step.clear, fill, strokes };
  }

  static around(layers) {
    const box = [Infinity, Infinity, -Infinity, -Infinity];
    const add = (points) => {
      for (let i = 0; i < points.length; i += 2) {
        box[0] = Math.min(box[0], points[i]); box[1] = Math.min(box[1], points[i + 1]);
        box[2] = Math.max(box[2], points[i]); box[3] = Math.max(box[3], points[i + 1]);
      }
    };
    for (const l of layers) for (const s of l.steps) { s.fills.forEach(add); for (const lines of s.strokes.values()) lines.forEach(add); }
    return box;
  }

  static paint(context, layer, colour) {
    context.fillStyle = context.strokeStyle = colour;
    context.lineCap = context.lineJoin = "round";
    for (const { clear, fill, strokes } of layer.paths) {
      context.globalCompositeOperation = clear ? "destination-out" : "source-over";
      context.fill(fill, "nonzero");
      for (const [width, path] of strokes) { context.lineWidth = width; context.stroke(path); }
    }
    context.globalCompositeOperation = "source-over";
  }

  // ---- The controls

  build(problems) {
    const make = (tag, attributes = {}, ...children) => {
      const node = Object.assign(document.createElement(tag), attributes);
      node.append(...children);
      return node;
    };
    this.canvas = make("canvas", { tabIndex: 0 });
    this.canvas.setAttribute("role", "img");
    this.canvas.setAttribute("aria-label", "The board's Gerbers. Drag to move, scroll to zoom, click a pad or a track.");
    this.info = make("p", { className: "found" });
    this.info.setAttribute("role", "status");
    const list = make("datalist", { id: "names" },
      ...[...this.netlist.parts.keys()].map((ref) => make("option", { value: ref, label: this.netlist.describe(ref) })),
      ...[...this.netlist.nets.keys()].map((net) => make("option", { value: net, label: "net" })));
    this.search = make("input", { type: "search", placeholder: "Find a part, pin or net", ariaLabel: "Find a part, pin or net", onchange: () => this.look(this.search.value.trim()) });
    this.search.setAttribute("list", "names");
    this.flip = make("button", { type: "button", onclick: () => this.turnOver(!this.fromBelow) });
    this.boxes = make("div", { className: "layers" });
    this.host = make("div", { className: "board" },
      make("div", { className: "bar" }, this.search, list, this.flip,
        make("button", { type: "button", textContent: "Whole board", onclick: () => { this.mark(null); this.fit(this.bounds); } })),
      this.boxes, ...problems.map((p) => make("p", { className: "error", textContent: `Not drawn: ${p}` })), this.canvas, this.info);
    for (const l of this.layers) {
      l.box = make("input", { type: "checkbox", checked: l.shown, onchange: () => { l.shown = l.box.checked; this.draw(); } });
      const key = make("span", { className: "key" });
      key.style.background = l.colour;
      this.boxes.append(make("label", {}, l.box, key, l.label));
    }
    this.turnOver(false);
    this.listen();
    new ResizeObserver(() => this.resize()).observe(this.canvas);
  }

  turnOver(below) {
    this.fromBelow = below;
    this.flip.textContent = below ? "See the top" : "See the bottom";
    const near = below ? this.copper.at(-1) : this.copper[0], far = below ? this.copper[0] : this.copper.at(-1);
    near.shown = true;
    if (far !== near) far.shown = false;
    for (const l of this.others) if (l.type === "silk") l.shown = l.side === (below ? "bottom" : "top");
    for (const l of this.layers) l.box.checked = l.shown;
    this.draw();
  }

  look(name) {
    if (!name) return this.mark(null);
    const [found] = this.netlist.find(name);
    if (found?.pads) this.mark({ pads: found.pads });
    else if (this.netlist.nets.has(name) || found?.net) this.mark({ net: this.netlist.nets.has(name) ? name : found.net });
    else { this.mark(null); this.info.textContent = `There is no part, pin or net called ${name}.`; }
  }

  // ---- Where things are on the screen

  resize() {
    const { width, height } = this.canvas.getBoundingClientRect();
    if (!width || !height) return;
    const ratio = Math.min(window.devicePixelRatio || 1, 2);
    [this.width, this.height, this.ratio] = [width, height, ratio];
    [this.canvas.width, this.canvas.height] = [Math.round(width * ratio), Math.round(height * ratio)];
    if (this.goal) this.fit(this.goal);
    else if (!this.view) this.fit(this.bounds);
    else this.draw();
  }

  // Bring a box in mm into view, but no closer than least mm across. Waits if the canvas isn't on the page yet.
  fit(box, least = 0) {
    const wider = (from, to) => { const more = Math.max(0, least - (to - from)) / 2; return [from - more, to + more]; };
    const [[x0, x1], [y0, y1]] = [wider(box[0], box[2]), wider(box[1], box[3])];
    this.goal = [x0, y0, x1, y1];
    if (!this.width) return;
    const zoom = Math.min(this.width / (x1 - x0), this.height / (y1 - y0)) * 0.9;
    this.view = { x: (x0 + x1) / 2, y: (y0 + y1) / 2, zoom };
    this.draw();
  }

  toBoard(event) {
    const at = this.canvas.getBoundingClientRect(), side = this.fromBelow ? -1 : 1;
    return [this.view.x + (side * (event.clientX - at.left - this.width / 2)) / this.view.zoom, this.view.y - (event.clientY - at.top - this.height / 2) / this.view.zoom];
  }

  toScreen(x, y) {
    const side = this.fromBelow ? -1 : 1;
    return [this.width / 2 + side * (x - this.view.x) * this.view.zoom, this.height / 2 - (y - this.view.y) * this.view.zoom];
  }

  listen() {
    const fingers = new Map();
    let moved = 0;
    const middle = () => { const all = [...fingers.values()]; return [all.reduce((s, p) => s + p[0], 0) / all.length, all.reduce((s, p) => s + p[1], 0) / all.length]; };
    const spread = () => { const [a, b] = [...fingers.values()]; return b ? Math.hypot(a[0] - b[0], a[1] - b[1]) : 0; };
    const zoomAt = (event, factor) => {
      const [x, y] = this.toBoard(event), side = this.fromBelow ? -1 : 1, zoom = Math.min(2000, Math.max(1, this.view.zoom * factor));
      const at = this.canvas.getBoundingClientRect();
      this.goal = null;
      this.view = { x: x - (side * (event.clientX - at.left - this.width / 2)) / zoom, y: y + (event.clientY - at.top - this.height / 2) / zoom, zoom };
      this.draw();
    };
    this.canvas.addEventListener("wheel", (e) => { e.preventDefault(); zoomAt(e, Math.exp(-e.deltaY * (e.deltaMode ? 0.05 : 0.0015))); }, { passive: false });
    this.canvas.addEventListener("pointerdown", (e) => {
      this.canvas.setPointerCapture(e.pointerId);
      if (!fingers.size) moved = 0;
      fingers.set(e.pointerId, [e.clientX, e.clientY]);
    });
    this.canvas.addEventListener("pointermove", (e) => {
      if (!fingers.has(e.pointerId)) return;
      const [x, y] = middle(), apart = spread();
      fingers.set(e.pointerId, [e.clientX, e.clientY]);
      const [nx, ny] = middle();
      moved += Math.hypot(nx - x, ny - y) + Math.abs(spread() - apart);
      if (moved < 4) return;
      this.goal = null;
      this.view.x -= ((this.fromBelow ? -1 : 1) * (nx - x)) / this.view.zoom;
      this.view.y += (ny - y) / this.view.zoom;
      if (apart) zoomAt({ clientX: nx, clientY: ny }, spread() / apart);
      else this.draw();
    });
    this.canvas.addEventListener("pointerup", (e) => {
      fingers.delete(e.pointerId);
      if (!fingers.size && moved < 4) this.click(...this.toBoard(e));
    });
    this.canvas.addEventListener("pointercancel", (e) => fingers.delete(e.pointerId));
    this.canvas.addEventListener("keydown", (e) => {
      const step = 60 / this.view.zoom, side = this.fromBelow ? -1 : 1;
      const at = this.canvas.getBoundingClientRect(), centre = { clientX: at.left + this.width / 2, clientY: at.top + this.height / 2 };
      const go = { ArrowLeft: [-step * side, 0], ArrowRight: [step * side, 0], ArrowUp: [0, step], ArrowDown: [0, -step] }[e.key];
      if (go) { this.view.x += go[0]; this.view.y += go[1]; this.goal = null; this.draw(); }
      else if (e.key === "+" || e.key === "=") zoomAt(centre, 1.3);
      else if (e.key === "-") zoomAt(centre, 1 / 1.3);
      else if (e.key === "Escape") this.mark(null);
      else return;
      e.preventDefault();
    });
  }

  // ---- What is where

  shape(pad) {
    if (pad.contours) return pad.contours;
    const layer = pad.side === "bottom" ? this.copper.at(-1) : this.copper[0];
    const size = (f) => { const b = Board.around([{ steps: [{ fills: f.contours, strokes: new Map() }] }]); return (b[2] - b[0]) * (b[3] - b[1]); };
    const off = (f) => Math.round(10 * Math.hypot(f.x - pad.x, f.y - pad.y));  // in 0.1 mm, as a netlist's positions may be rounded
    const here = layer.flashes.filter((f) => off(f) < 5 && f.contours.some((c) => inside(c, pad.x, pad.y))).sort((a, b) => off(a) - off(b) || size(b) - size(a));
    // Some tools draw pads as filled areas: take the smallest around the centre, unless it's a whole plane.
    const area = (c) => size({ contours: [c] });
    const drawn = here.length ? null : layer.steps.filter((s) => !s.clear).flatMap((s) => s.fills).filter((c) => inside(c, pad.x, pad.y)).sort((a, b) => area(a) - area(b))[0];
    // Others draw an oval pad as one short, wide line, centred on the pad.
    const oval = here.length ? null : layer.steps.filter((s) => !s.clear).flatMap((s) => [...s.strokes].flatMap(([width, lines]) => lines.filter(([x1, y1, x2, y2, ...more]) =>
      !more.length && Math.hypot((x1 + x2) / 2 - pad.x, (y1 + y2) / 2 - pad.y) < 0.05 && Math.hypot(x2 - x1, y2 - y1) < 6).map((line) => ({ width, line })))).sort((a, b) => b.width - a.width)[0];
    const r = 0.2;
    pad.contours = here[0]?.contours || (oval && [capsule(oval.width, oval.line)]) || (drawn && area(drawn) < 60 ? [drawn] : null) || [[pad.x - r, pad.y - r, pad.x + r, pad.y - r, pad.x + r, pad.y + r, pad.x - r, pad.y + r]];
    return pad.contours;
  }

  click(x, y) {
    const side = this.fromBelow ? "bottom" : "top";
    const pad = this.netlist.pads.find((p) => (p.side === side || p.side === "through") && Math.abs(p.x - x) < 6 && Math.abs(p.y - y) < 6 && this.shape(p).some((c) => inside(c, x, y)));
    if (pad) return this.mark({ pads: [pad], keep: true });
    const order = this.fromBelow ? this.copper.toReversed() : this.copper;
    for (const layer of order.filter((l) => l.shown)) {
      const copper = this.follow([[this.copper.indexOf(layer), x, y]]);
      if (copper) return this.mark({ copper, keep: true });
    }
    this.mark(null);
  }

  // Every layer as a grid of copper or not, fine enough to keep apart tracks 0.1 mm from each other.
  grids() {
    if (this.grid) return this.grid;
    const all = Board.around(this.copper), margin = 0.2;
    const w = all[2] - all[0] + 2 * margin, h = all[3] - all[1] + 2 * margin;
    const scale = Math.min(33, Math.sqrt(12e6 / (w * h))), width = Math.ceil(w * scale), height = Math.ceil(h * scale);
    const left = all[0] - margin, bottom = all[1] - margin;
    const canvas = new OffscreenCanvas(width, height), context = canvas.getContext("2d", { willReadFrequently: true });
    const filled = this.copper.map((layer) => {
      context.setTransform(1, 0, 0, 1, 0, 0);
      context.clearRect(0, 0, width, height);
      context.setTransform(scale, 0, 0, scale, -left * scale, -bottom * scale);
      Board.paint(context, layer, "#000");
      const { data } = context.getImageData(0, 0, width, height), grid = new Uint8Array(width * height);
      for (let i = 0; i < grid.length; i++) grid[i] = data[4 * i + 3] > 127 ? 1 : 0;
      return grid;
    });
    const cell = (x, y) => {
      const i = Math.floor((x - left) * scale), j = Math.floor((y - bottom) * scale);
      return i < 0 || j < 0 || i >= width || j >= height ? -1 : j * width + i;
    };
    this.grid = { filled, width, height, left, bottom, scale, cell, holes: this.holes.filter((h) => h.plated).map((h) => cell(h.x, h.y)).filter((c) => c >= 0) };
    return this.grid;
  }

  // The copper joined to some points, [[layer number, x, y]], as one grid per layer. Null if there is none there.
  follow(points) {
    const { filled, width, height, cell, holes } = this.grids();
    const reached = filled.map(() => new Uint8Array(width * height)), stack = [];
    const start = (l, c) => { if (c >= 0 && filled[l][c] && !reached[l][c]) { reached[l][c] = 1; stack.push(c); spread(l); } };
    const spread = (l) => {
      const copper = filled[l], done = reached[l];
      while (stack.length) {
        const c = stack.pop(), x = c % width;
        for (const n of [x > 0 ? c - 1 : -1, x < width - 1 ? c + 1 : -1, c - width, c + width]) {
          if (n >= 0 && n < copper.length && copper[n] && !done[n]) { done[n] = 1; stack.push(n); }
        }
      }
    };
    for (const [l, x, y] of points) start(l, cell(x, y));
    if (!reached.some((r) => r.includes(1))) return null;
    for (let before = -1, now = 0; now !== before;) {  // through the holes, until nothing new is reached
      before = now;
      now = 0;
      for (const c of holes) {
        if (!reached.some((r) => r[c])) continue;
        now++;
        for (let l = 0; l < filled.length; l++) start(l, c);
      }
    }
    return reached;
  }

  sides(pad) {
    return pad.side === "top" ? [0] : pad.side === "bottom" ? [this.copper.length - 1] : this.copper.map((_, i) => i);
  }

  touches(copper, pad) {
    const c = this.grids().cell(pad.x, pad.y);
    return this.sides(pad).some((l) => copper[l][c]);
  }

  // A grid as a picture per layer, to draw over the board.
  pictures(copper) {
    const { width, height } = this.grid;
    return copper.map((grid) => {
      const canvas = new OffscreenCanvas(width, height), context = canvas.getContext("2d"), image = context.createImageData(width, height);
      const pixels = new Uint32Array(image.data.buffer);
      for (let i = 0; i < grid.length; i++) if (grid[i]) pixels[i] = 0xff4de1ff;  // MARK, as ABGR
      context.putImageData(image, 0, 0);
      return canvas;
    });
  }

  // ---- Marking. what: null, {pads}, {net} or {copper}, or for a check any of {pads, nets, places}. keep: leave the view where it is.
  // places: where a rule isn't met, from marks.json: [{text, layer: its number from the top, from 0, points: [[x, y], ...]}].

  mark(what) {
    this.marked = null;
    this.info.replaceChildren();
    if (!what) return this.draw();
    let { pads, net, copper, nets, places = [] } = what;
    if (nets || what.places) {
      nets = (nets || []).filter((n) => this.netlist.nets.has(n));
      places = places.filter((p) => this.copper[p.layer] && p.points?.length);
      const on = nets.flatMap((n) => this.netlist.nets.get(n));
      copper = on.length ? this.follow(on.flatMap((p) => this.sides(p).map((l) => [l, p.x, p.y]))) : null;
      return this.markCheck(pads || [], nets, copper, places);
    }
    if (net) {
      pads = this.netlist.nets.get(net);
      copper = this.follow(pads.flatMap((p) => this.sides(p).map((l) => [l, p.x, p.y])));
    } else if (copper) {
      pads = this.netlist.pads.filter((p) => this.touches(copper, p));
      const names = new Set(pads.map((p) => p.net).filter(Boolean));
      net = names.size === 1 ? [...names][0] : "";
    }
    this.marked = { pads, copper: copper && this.pictures(copper), names: !copper };
    this.explain(pads, net, copper);
    if (!what.keep) {
      const box = Board.around([{ steps: [{ fills: pads.flatMap((p) => this.shape(p)), strokes: new Map() }] }]);
      const sides = new Set(pads.map((p) => p.side));
      if (sides.size === 1 && !sides.has("through") && sides.has("bottom") !== this.fromBelow) this.turnOver(sides.has("bottom"));
      this.fit(box, 20);
    }
    this.draw();
  }

  // What a check is about: its parts, its nets' tracks, and each place that fails.
  markCheck(pads, nets, copper, places) {
    this.marked = { pads, copper: copper && this.pictures(copper), names: true, places };
    const link = Board.link;
    places.forEach((p, i) => this.info.append(i ? "; " : "Marked: ", link(`${i + 1}`, () => this.visit(p)), ` ${p.text} (${this.copper[p.layer].label.toLowerCase()})`));
    nets.slice(0, 12).forEach((n, i) => this.info.append(i ? ", " : places.length ? ". Nets: " : "Nets: ", link(n, () => this.mark({ net: n }))));
    if (nets.length > 12) this.info.append(` and ${nets.length - 12} more`);
    if (!nets.length && !places.length) this.explain(pads);
    const box = (points) => Board.around([{ steps: [{ fills: points, strokes: new Map() }] }]);
    const bottom = this.copper.length - 1, outer = places.map((p) => p.layer).filter((l) => l === 0 || l === bottom);
    const sides = new Set(outer.length ? outer : [...pads, ...nets.flatMap((n) => this.netlist.nets.get(n))].flatMap((p) => (p.side === "through" ? [] : this.sides(p))));
    if (sides.has(bottom) !== sides.has(0) && sides.has(bottom) !== this.fromBelow) this.turnOver(sides.has(bottom));
    this.reveal(places);
    if (places.length) this.fit(box(places.map((p) => p.points.flat())), 12);
    else if (pads.length || nets.length) this.fit(box([...pads, ...nets.flatMap((n) => this.netlist.nets.get(n))].flatMap((p) => this.shape(p))), 20);
    this.draw();
  }

  // Show the layers that some places are on.
  reveal(places) {
    for (const { layer } of places) this.copper[layer].shown = this.copper[layer].box.checked = true;
  }

  visit(place) {
    this.reveal([place]);
    this.fit(Board.around([{ steps: [{ fills: [place.points.flat()], strokes: new Map() }] }]), 6);
  }

  static link(text, action) {
    const button = Object.assign(document.createElement("button"), { type: "button", className: "link", textContent: text });
    button.addEventListener("click", action);
    return button;
  }

  explain(pads, net, copper) {
    const link = Board.link;
    const refs = [...new Set(pads.map((p) => p.ref))];
    if (copper) {
      const wrong = net ? pads.filter((p) => p.net && p.net !== net) : [];
      this.info.append(net ? `Net ${net}: ${pads.length} pad${pads.length === 1 ? "" : "s"} on ` : pads.length ? "This copper joins pads on more than one net: " : "This copper isn't joined to any pad.");
      refs.slice(0, 12).forEach((ref, i) => this.info.append(i ? ", " : "", link(ref, () => this.mark({ pads: this.netlist.parts.get(ref) }))));
      if (refs.length > 12) this.info.append(` and ${refs.length - 12} more`);
      const open = net ? this.netlist.nets.get(net).filter((p) => !this.touches(copper, p)) : [];
      if (wrong.length || open.length) this.info.append(`. Differs from the netlist at ${[...wrong, ...open].slice(0, 6).map((p) => `${p.ref}.${p.pin}`).join(", ")}`);
    } else if (pads.length === 1) {
      const [p] = pads;
      this.info.append(link(p.ref, () => this.mark({ pads: this.netlist.parts.get(p.ref) })), `.${p.pin} (${this.netlist.describe(p.ref)}), `,
        p.net ? "net " : "no net", ...(p.net ? [link(p.net, () => this.mark({ net: p.net, keep: true }))] : []));
    } else if (refs.length === 1) {
      const nets = [...new Set(pads.map((p) => p.net).filter(Boolean))];
      this.info.append(`${refs[0]} (${this.netlist.describe(refs[0])}): `);
      nets.slice(0, 8).forEach((n, i) => this.info.append(i ? ", " : "", link(n, () => this.mark({ net: n }))));
      if (nets.length > 8) this.info.append(` and ${nets.length - 8} more nets`);
    } else {
      refs.slice(0, 16).forEach((ref, i) => this.info.append(i ? ", " : "", link(ref, () => this.mark({ pads: this.netlist.parts.get(ref) }))));
      if (refs.length > 16) this.info.append(` and ${refs.length - 16} more`);
    }
  }

  // ---- Drawing

  draw() {
    if (this.waiting || !this.view) return;
    this.waiting = requestAnimationFrame(() => { this.waiting = null; this.redraw(); });
  }

  redraw() {
    const { canvas, ratio, view } = this, context = canvas.getContext("2d");
    const side = this.fromBelow ? -1 : 1, scale = view.zoom * ratio;
    const place = (c) => c.setTransform(side * scale, 0, 0, -scale, canvas.width / 2 - side * view.x * scale, canvas.height / 2 + view.y * scale);
    this.buffer ||= document.createElement("canvas");
    if (this.buffer.width !== canvas.width || this.buffer.height !== canvas.height) [this.buffer.width, this.buffer.height] = [canvas.width, canvas.height];
    const buffer = this.buffer.getContext("2d");

    context.setTransform(1, 0, 0, 1, 0, 0);
    context.globalAlpha = 1;
    context.fillStyle = "#15191d";
    context.fillRect(0, 0, canvas.width, canvas.height);
    const stack = [...(this.fromBelow ? this.copper : this.copper.toReversed()), ...this.others].filter((l) => l.shown);
    for (const layer of stack) {  // each on its own first, as clearing must only cut its own layer
      buffer.setTransform(1, 0, 0, 1, 0, 0);
      buffer.clearRect(0, 0, canvas.width, canvas.height);
      place(buffer);
      Board.paint(buffer, layer, layer.colour);
      context.setTransform(1, 0, 0, 1, 0, 0);
      context.globalAlpha = (layer.type === "copper" ? 0.85 : 0.9) * (this.marked ? 0.45 : 1);
      context.drawImage(this.buffer, 0, 0);
    }
    context.globalAlpha = 1;
    place(context);

    if (this.marked) {
      const { pads, copper, names } = this.marked;
      if (copper) {
        const g = this.grid;
        copper.forEach((picture, i) => {
          context.globalAlpha = this.copper[i].shown ? 0.85 : 0.3;  // fainter where its layer is hidden
          context.drawImage(picture, g.left, g.bottom, g.width / g.scale, g.height / g.scale);
        });
        context.globalAlpha = 1;
      }
      context.fillStyle = Board.MARK;
      for (const pad of pads) for (const c of this.shape(pad)) {
        context.beginPath();
        for (let i = 0; i < c.length; i += 2) context.lineTo(c[i], c[i + 1]);
        context.fill();
      }
      if (names) this.label(context, pads);
    }

    place(context);
    context.fillStyle = context.strokeStyle = "#15191d";
    context.lineCap = "round";
    for (const h of this.holes) {
      context.beginPath();
      if (h.x === h.x1 && h.y === h.y1) { context.arc(h.x, h.y, h.d / 2, 0, 2 * Math.PI); context.fill(); }
      else { context.lineWidth = h.d; context.moveTo(h.x, h.y); context.lineTo(h.x1, h.y1); context.stroke(); }
    }
    if (this.marked?.places) this.flag(context, this.marked.places);
  }

  // A numbered ring at each place, or a line along a stretch of track, at the same size whatever the zoom.
  flag(context, places) {
    context.setTransform(this.ratio, 0, 0, this.ratio, 0, 0);
    context.font = "600 12px system-ui, sans-serif";
    context.lineCap = context.lineJoin = "round";
    context.textAlign = "center";
    const taken = [];
    places.forEach((place, i) => {
      const points = place.points.map(([x, y]) => this.toScreen(x, y)), [x, y] = points[Math.floor(points.length / 2)];
      context.strokeStyle = context.fillStyle = Board.FAULT;
      context.lineWidth = points.length > 1 ? 5 : 3;
      context.beginPath();
      if (points.length > 1) points.forEach((p) => context.lineTo(...p));
      else context.arc(x, y, 11, 0, 2 * Math.PI);
      context.stroke();
      let up = y - 24;  // clear of the ring, and of the numbers of places close by
      while (taken.some(([a, b]) => Math.abs(a - x) < 20 && Math.abs(b - up) < 18)) up -= 18;
      taken.push([x, up]);
      context.beginPath();
      context.arc(x, up, 9, 0, 2 * Math.PI);
      context.fill();
      context.fillStyle = "#fff";
      context.fillText(`${i + 1}`, x, up + 4);
    });
    context.textAlign = "start";
  }

  // A frame and a name around each marked part, at the same size whatever the zoom.
  label(context, pads) {
    context.setTransform(this.ratio, 0, 0, this.ratio, 0, 0);
    context.font = "600 13px system-ui, sans-serif";
    context.lineWidth = 2;
    for (const [ref, own] of Map.groupBy(pads, (p) => p.ref)) {
      const box = Board.around([{ steps: [{ fills: own.flatMap((p) => this.shape(p)), strokes: new Map() }] }]);
      const [ax, ay] = this.toScreen(box[0], box[1]), [bx, by] = this.toScreen(box[2], box[3]);
      const x = Math.min(ax, bx) - 5, y = Math.min(ay, by) - 5, w = Math.abs(ax - bx) + 10, h = Math.abs(ay - by) + 10;
      const name = own.length === 1 ? `${ref}.${own[0].pin}` : ref, wide = context.measureText(name).width + 8;
      context.strokeStyle = context.fillStyle = Board.MARK;
      context.strokeRect(x, y, w, h);
      context.fillRect(x - 1, y - 18, wide, 18);
      context.fillStyle = "#15191d";
      context.fillText(name, x + 3, y - 5);
    }
  }
}

function inside(points, x, y) {
  let within = false;
  for (let i = 0, j = points.length - 2; i < points.length; j = i, i += 2) {
    if (points[i + 1] > y !== points[j + 1] > y && x < ((points[j] - points[i]) * (y - points[i + 1])) / (points[j + 1] - points[i + 1]) + points[i]) within = !within;
  }
  return within;
}
