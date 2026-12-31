// Reads a zip of Gerber and Excellon drill files into shapes to draw, in mm with y upwards.
//
// It covers what PCB tools export: RS-274X with macros, regions, arcs and both polarities, and drill files with decimal
// coordinates. Anything else that would change the picture throws an error, so that copper is never quietly left out.
"use strict";

const Gerber = (() => {
  const TAU = 2 * Math.PI;
  const LIMIT = 64e6;  // bytes in one unpacked file

  // ---- Shapes. A contour is a flat list [x0, y0, x1, y1, ...], always anticlockwise so that overlapping ones add up.

  function anticlockwise(points) {
    let area = 0;
    for (let i = 0, j = points.length - 2; i < points.length; j = i, i += 2) area += points[j] * points[i + 1] - points[i] * points[j + 1];
    if (area >= 0) return points;
    const turned = [];
    for (let i = points.length - 2; i >= 0; i -= 2) turned.push(points[i], points[i + 1]);
    return turned;
  }

  // Points along an arc, without its start. sweep is signed, in radians.
  function arc(cx, cy, radius, from, sweep) {
    const steps = Math.max(2, Math.ceil(Math.abs(sweep) / (TAU / 48))), points = [];
    for (let i = 1; i <= steps; i++) points.push(cx + radius * Math.cos(from + (sweep * i) / steps), cy + radius * Math.sin(from + (sweep * i) / steps));
    return points;
  }

  const circle = (x, y, d) => arc(x, y, d / 2, 0, TAU);
  const box = (x, y, w, h) => [x - w / 2, y - h / 2, x + w / 2, y - h / 2, x + w / 2, y + h / 2, x - w / 2, y + h / 2];

  function turn(points, degrees) {
    if (!degrees) return points;
    const c = Math.cos((degrees * Math.PI) / 180), s = Math.sin((degrees * Math.PI) / 180), out = [];
    for (let i = 0; i < points.length; i += 2) out.push(points[i] * c - points[i + 1] * s, points[i] * s + points[i + 1] * c);
    return out;
  }

  function move(points, x, y) {
    const out = new Array(points.length);
    for (let i = 0; i < points.length; i += 2) { out[i] = points[i] + x; out[i + 1] = points[i + 1] + y; }
    return out;
  }

  function hull(points) {
    const sorted = [];
    for (let i = 0; i < points.length; i += 2) sorted.push([points[i], points[i + 1]]);
    sorted.sort((a, b) => a[0] - b[0] || a[1] - b[1]);
    const half = (list) => {
      const kept = [];
      for (const p of list) {
        while (kept.length > 1) {
          const [a, b] = kept.slice(-2);
          if ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) > 0) break;
          kept.pop();
        }
        kept.push(p);
      }
      return kept.slice(0, -1);
    };
    return [...half(sorted), ...half(sorted.reverse())].flat();
  }

  // ---- Apertures

  // Arithmetic in a macro: numbers, $1, + - x / and brackets.
  function evaluate(text, variables) {
    const tokens = text.match(/\$\d+|\d*\.?\d+|[-+xX/()]/g) || [];
    if (tokens.join("") !== text.replace(/\s/g, "")) throw new Error(`can't read the macro expression ${text}`);
    let at = 0;
    const atom = () => {
      const token = tokens[at++];
      if (token === "-") return -atom();
      if (token === "+") return atom();
      if (token === "(") { const value = sum(); at++; return value; }
      return token?.[0] === "$" ? variables[token.slice(1)] ?? 0 : Number(token);
    };
    const product = () => {
      let value = atom();
      while (/^[xX/]$/.test(tokens[at])) value = tokens[at++] === "/" ? value / atom() : value * atom();
      return value;
    };
    const sum = () => {
      let value = product();
      while (/^[-+]$/.test(tokens[at])) value = tokens[at++] === "-" ? value - product() : value + product();
      return value;
    };
    const value = sum();
    if (!Number.isFinite(value)) throw new Error(`can't work out the macro expression ${text}`);
    return value;
  }

  function polygon(x, y, d, sides, rotation) {
    const points = [];
    for (let i = 0; i < sides; i++) points.push(x + (d / 2) * Math.cos((TAU * i) / sides), y + (d / 2) * Math.sin((TAU * i) / sides));
    return turn(points, rotation);
  }

  function macro(blocks, parameters, scale) {
    const variables = Object.fromEntries(parameters.map((p, i) => [i + 1, p])), contours = [];
    for (const block of blocks) {
      if (/^\s*0(\s|$)/.test(block)) continue;  // a comment
      const assigned = /^\$(\d+)=(.*)$/.exec(block);
      if (assigned) { variables[assigned[1]] = evaluate(assigned[2], variables); continue; }
      const [code, ...rest] = block.split(",").map((part) => evaluate(part, variables));
      if (rest[0] === 0 && code !== 0) throw new Error("macros that cut a hole aren't supported");
      const p = rest.slice(1);
      let points;
      if (code === 1) points = turn(circle(p[1], p[2], p[0]), p[3]);
      else if (code === 4) points = turn(p.slice(1, 1 + 2 * p[0]), p[3 + 2 * p[0]]);
      else if (code === 5) points = polygon(p[1], p[2], p[3], p[0], p[4]);
      else if (code === 20) {
        const [w, x0, y0, x1, y1, r] = p, l = Math.hypot(x1 - x0, y1 - y0);
        if (!l) continue;
        const nx = ((y0 - y1) / l) * (w / 2), ny = ((x1 - x0) / l) * (w / 2);
        points = turn([x0 + nx, y0 + ny, x0 - nx, y0 - ny, x1 - nx, y1 - ny, x1 + nx, y1 + ny], r);
      } else if (code === 21) points = turn(box(p[2], p[3], p[0], p[1]), p[4]);
      else throw new Error(`macro shape ${code} isn't supported`);
      if (points.length >= 6) contours.push(points.map((v) => v * scale));
    }
    return contours;
  }

  function aperture(type, p, macros, scale) {
    if (macros.has(type)) return { contours: macro(macros.get(type), p, scale) };
    const [a, b] = p.map((v) => v * scale);
    if (type === "C") return { round: a, contours: a ? [circle(0, 0, a)] : [] };
    if (type === "R") return { contours: [box(0, 0, a, b)] };
    if (type === "O") {
      const d = Math.min(a, b), x = (a - d) / 2, y = (b - d) / 2;
      return { contours: [hull([...circle(-x, -y, d), ...circle(x, y, d)])] };
    }
    if (type === "P") return { contours: [polygon(0, 0, a, p[1], p[2])] };
    throw new Error(`aperture ${type} isn't defined`);
  }

  // ---- Gerber

  // steps: drawn in order, each adding copper or clearing it. flashes: the pads, for highlighting.
  function gerber(text) {
    const steps = [], flashes = [], macros = new Map(), apertures = new Map();
    let scale, decimals, tool = null, mode = 1, clear = false, rotation = 0, region = null, x = 0, y = 0, ended = false;

    function step() {
      if (steps.at(-1)?.clear !== clear) steps.push({ clear, fills: [], strokes: new Map() });
      return steps.at(-1);
    }

    const fill = (points) => { if (points.length >= 6) step().fills.push(anticlockwise(points)); };

    function flash() {
      const contours = tool.contours.map((c) => anticlockwise(move(turn(c, rotation), x, y)));
      step().fills.push(...contours);
      if (!clear) flashes.push({ x, y, contours });
    }

    function draw(points) {
      if (tool.round === undefined) {  // a pen that isn't round: sweep it along each piece
        for (let i = 0; i + 3 < points.length; i += 2) {
          for (const c of tool.contours) fill(hull([...move(turn(c, rotation), points[i], points[i + 1]), ...move(turn(c, rotation), points[i + 2], points[i + 3])]));
        }
      } else if (points.every((v, i) => v === points[i % 2])) fill(circle(points[0], points[1], tool.round));
      else {
        const { strokes } = step();
        if (!strokes.has(tool.round)) strokes.set(tool.round, []);
        strokes.get(tool.round).push(points);
      }
    }

    function extended(blocks) {
      const [first] = blocks, code = first.slice(0, 2), rest = first.slice(2);
      if (code === "FS") {
        const found = /^LAX(\d)(\d)Y(\d)(\d)$/.exec(rest);
        if (!found || found[2] !== found[4]) throw new Error(`coordinate format ${rest} isn't supported`);
        decimals = 10 ** -Number(found[2]);
      } else if (code === "MO") scale = rest === "IN" ? 25.4 : 1;
      else if (code === "AM") macros.set(rest, blocks.slice(1));
      else if (code === "AD") {
        const found = /^D(\d+)([^,]+)(?:,(.*))?$/.exec(rest);
        if (!found) throw new Error(`can't read the aperture ${first}`);
        apertures.set(Number(found[1]), aperture(found[2], (found[3] || "").split("X").filter(Boolean).map(Number), macros, scale));
      } else if (code === "LP") clear = rest === "C";
      else if (code === "LR") rotation = Number(rest);
      else if (["TF", "TA", "TO", "TD", "IN", "LN"].includes(code) || ["LMN", "IPPOS", "OFA0B0"].includes(first) || (code === "LS" && Number(rest) === 1)) { /* nothing to draw */ }
      else throw new Error(`the command ${first} isn't supported`);
    }

    function word(block) {
      if (/^G0?4/.test(block) || !block) return;
      const parts = [...block.matchAll(/([A-Z])([-+]?\d+)/g)];
      if (parts.map((p) => p[0]).join("") !== block) throw new Error(`can't read ${block.slice(0, 40)}`);
      const given = {};
      for (const [, letter, digits] of parts) {
        const value = Number(digits);
        if (letter === "G") {
          if (value >= 1 && value <= 3) mode = value;
          else if (value === 36) region = [];
          else if (value === 37) { region.forEach(fill); region = null; }
          else if (value === 70 || value === 71) scale = value === 70 ? 25.4 : 1;
          else if (![54, 74, 75, 90].includes(value)) throw new Error(`G${value} isn't supported`);
        } else if (letter === "M") ended ||= value === 2 || value === 0;
        else given[letter] = value;
      }
      if (given.D >= 10) {
        tool = apertures.get(given.D);
        if (!tool) throw new Error(`aperture D${given.D} isn't defined`);
      }
      if (!(given.D < 10) && !("X" in given || "Y" in given)) return;
      const unit = decimals * scale, toX = "X" in given ? given.X * unit : x, toY = "Y" in given ? given.Y * unit : y;
      if (!Number.isFinite(toX + toY)) throw new Error("the units or the coordinate format are missing");
      const from = [x, y];
      [x, y] = [toX, toY];
      if (given.D === 2) { if (region) region.push([x, y]); return; }
      if (given.D === 3) { if (!tool) throw new Error("no aperture was chosen"); flash(); return; }
      if (given.D !== 1) throw new Error("a coordinate has no operation");
      let points = [x, y];
      if (mode !== 1) {
        const cx = from[0] + (given.I || 0) * unit, cy = from[1] + (given.J || 0) * unit;
        const start = Math.atan2(from[1] - cy, from[0] - cx);
        let sweep = Math.atan2(y - cy, x - cx) - start;
        if (mode === 2 && sweep >= -1e-9) sweep -= TAU;
        if (mode === 3 && sweep <= 1e-9) sweep += TAU;
        points = [...arc(cx, cy, Math.hypot(from[0] - cx, from[1] - cy), start, sweep).slice(0, -2), x, y];
      }
      if (region) {
        if (!region.length) region.push(from);
        for (const v of points) region.at(-1).push(v);
      } else {
        if (!tool) throw new Error("no aperture was chosen");
        draw([...from, ...points]);
      }
    }

    // Extended commands are between % signs. Everything else is one block up to each *.
    text.replace(/[\r\n]/g, "").split("%").forEach((part, i) => {
      const blocks = part.split("*");
      blocks.pop();
      if (ended || !blocks.length) return;
      if (i % 2 === 0) blocks.forEach((b) => ended || word(b));
      else if (blocks[0].startsWith("AM")) extended(blocks);
      else blocks.forEach((b) => extended([b]));
    });
    return { steps, flashes };
  }

  // ---- Drill files

  function drill(text) {
    const tools = new Map(), holes = [];
    let scale = 1, tool, header = true;
    let at, down = false;  // a routed slot: G00 goes to its start, M15 lowers the tool, G01 cuts, and M16 or M17 raises it
    const millimetres = (v) => {
      if (!v.includes(".")) throw new Error("drill coordinates without a decimal point aren't supported");
      return Number(v) * scale;
    };
    for (const raw of text.split(/\r?\n/)) {
      const line = raw.trim();
      if (!line || line.startsWith(";")) continue;
      if (line === "%" || line === "M95") { header = false; continue; }
      if (/^(METRIC|INCH)/.test(line)) { scale = line.startsWith("INCH") ? 25.4 : 1; continue; }
      if (line === "M71" || line === "M72") { scale = line === "M72" ? 25.4 : 1; continue; }
      const defined = /^T(\d+).*C([\d.]+)/.exec(line);
      if (defined && header) { tools.set(Number(defined[1]), Number(defined[2]) * scale); continue; }
      if (/^T\d+$/.test(line)) { tool = tools.get(Number(line.slice(1))); continue; }
      const hit = /^X([-+\d.]+)Y([-+\d.]+)(?:G85X([-+\d.]+)Y([-+\d.]+))?$/.exec(line);
      if (hit) {
        const [x, y, x1 = x, y1 = y] = hit.slice(1).filter((v) => v !== undefined).map(millimetres);
        if (!tool) throw new Error("a hole has no drill size");
        holes.push({ x, y, x1, y1, d: tool });
        continue;
      }
      const move = /^G0?([01])(?=[XY])(?:X([-+\d.]+))?(?:Y([-+\d.]+))?$/.exec(line);
      if (move) {
        const from = at;
        at = { x: move[2] ? millimetres(move[2]) : from?.x, y: move[3] ? millimetres(move[3]) : from?.y };
        if (at.x === undefined || at.y === undefined) throw new Error("a routed slot has no start");
        if (move[1] === "0" || !down) continue;
        if (!from) throw new Error("a routed slot has no start");
        if (!tool) throw new Error("a slot has no drill size");
        holes.push({ x: from.x, y: from.y, x1: at.x, y1: at.y, d: tool });
      } else if (line === "M15") down = true;
      else if (line === "M16" || line === "M17") down = false;
      else if (!/^(M48|M30|G90|G05|FMAT|T0?0?$)/.test(line)) throw new Error(`the drill command ${line.slice(0, 40)} isn't supported`);
    }
    const plated = !/TYPE=NPTH|NonPlated/i.test(text);
    return { holes, plated };
  }

  // ---- Which layer a file is, from what it says about itself or, failing that, from its name

  function layer(name, text) {
    const [kind, ...more] = /TF\.FileFunction,([^*]*)\*/.exec(text)?.[1].split(",") || [];
    const low = name.toLowerCase().split("/").at(-1);
    const side = more.includes("Bot") ? "bottom" : more.includes("Top") ? "top" : /\.gb[losp]$|^b[_.]|[-_]b[_.]|bottom/.test(low) ? "bottom" : "top";
    if (kind === "Copper") return { type: "copper", order: Number(more[0].slice(1)) };
    if (kind === "Legend") return { type: "silk", side };
    if (kind === "Soldermask") return { type: "mask", side };
    if (kind === "Profile") return { type: "outline" };
    if (kind) return null;  // paste, drill maps and drawings
    const inner = /\.g(?:l|p)?(\d+)$|in(\d+)[_.]cu/.exec(low);
    if (/\.gtl$|f[_.]cu|top.*copper|copper.*top/.test(low)) return { type: "copper", order: 1 };
    if (/\.gbl$|b[_.]cu|bottom.*copper|copper.*bottom/.test(low)) return { type: "copper", order: 99 };
    if (inner) return { type: "copper", order: 1 + Number(inner[1] || inner[2]) };
    if (/\.g[tb]o$|silk/.test(low)) return { type: "silk", side };
    if (/\.g[tb]s$|[fb][_.]mask/.test(low)) return { type: "mask", side };
    if (/\.gko$|\.gm1$|edge|outline/.test(low)) return { type: "outline" };
    return null;
  }

  // ---- The zip

  async function unzip(buffer) {
    const view = new DataView(buffer), bytes = new Uint8Array(buffer), found = new Map();
    let end = buffer.byteLength - 22;
    while (end >= 0 && view.getUint32(end, true) !== 0x06054b50) end--;
    if (end < 0) throw new Error("the Gerber file isn't a zip");
    let at = view.getUint32(end + 16, true);
    for (let i = view.getUint16(end + 10, true); i > 0; i--) {
      const method = view.getUint16(at + 10, true), packed = view.getUint32(at + 20, true), size = view.getUint32(at + 24, true);
      const names = view.getUint16(at + 28, true), start = view.getUint32(at + 42, true);
      const name = new TextDecoder().decode(bytes.subarray(at + 46, at + 46 + names));
      at += 46 + names + view.getUint16(at + 30, true) + view.getUint16(at + 32, true);
      if (name.endsWith("/")) continue;
      if (size > LIMIT) throw new Error(`${name} is too large`);
      const data = start + 30 + view.getUint16(start + 26, true) + view.getUint16(start + 28, true);
      const body = new Blob([bytes.subarray(data, data + packed)]);
      if (method !== 0 && method !== 8) throw new Error(`${name} is packed in a way that isn't supported`);
      found.set(name, await new Response(method ? body.stream().pipeThrough(new DecompressionStream("deflate-raw")) : body).text());
    }
    return found;
  }

  // {layers: [{name, type, side, order, steps, flashes}], holes, problems}
  async function read(buffer) {
    const layers = [], holes = [], problems = [];
    for (const [name, text] of await unzip(buffer)) {
      try {
        if (/^\s*M48/m.test(text.slice(0, 2000)) && !text.includes("%FS")) {
          const { holes: drilled, plated } = drill(text);
          holes.push(...drilled.map((h) => ({ ...h, plated })));
        } else if (text.includes("%FS")) {
          const about = layer(name, text);
          if (about) layers.push({ name, ...about, ...gerber(text) });
        }
      } catch (error) {
        problems.push(`${name}: ${error.message}`);
      }
    }
    return { layers, holes, problems };
  }

  return { read, gerber, drill, unzip, layer };
})();
