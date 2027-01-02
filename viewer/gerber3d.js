// A PCB as a solid, drawn from its Gerbers: the outline, and what each side looks like. The parts on it aren't in the Gerbers, so they are missing.
"use strict";

const Gerber3D = (() => {
  const MASK = "#12633a", COPPER = "#1c8450", BARE = "#a8975f", GOLD = "#e2b64e", SILK = "#f2f4f5";
  const LARGEST = 3072;  // pixels along the longest side, which is 19 a mm for a 160 mm board
  const TENTED = 0.5;  // mm: holes smaller than this are vias, which solder mask covers

  // The outline is drawn as separate lines, in any order and direction: join them into closed loops.
  function loops(lines, near = 0.02) {
    const left = lines.map((l) => [...l]), found = [];
    const meet = (x, y, u, v) => Math.hypot(x - u, y - v) < near;
    while (left.length) {
      const loop = left.pop();
      while (!meet(loop[0], loop[1], loop.at(-2), loop.at(-1)) || loop.length < 6) {
        const [x, y] = loop.slice(-2);
        const i = left.findIndex((l) => meet(l[0], l[1], x, y) || meet(l.at(-2), l.at(-1), x, y));
        if (i < 0) throw new Error("the PCB's outline isn't closed");
        const [next] = left.splice(i, 1);
        if (!meet(next[0], next[1], x, y)) {
          for (let k = next.length - 2; k >= 0; k -= 2) loop.push(next[k], next[k + 1]);
        } else loop.push(...next);
      }
      found.push(loop);
    }
    return found;
  }

  // gerbers: from Gerber.read(). Out: {box, loops, top, bottom}, where top and bottom are canvases over the box, both as seen from above.
  function read({ layers, holes }) {
    const outline = layers.find((l) => l.type === "outline");
    const edges = loops((outline?.steps || []).flatMap((s) => [...s.strokes.values()].flat()));
    if (!edges.length) throw new Error("the Gerbers have no outline");
    const x = edges.flatMap((l) => l.filter((_, i) => i % 2 === 0)), y = edges.flatMap((l) => l.filter((_, i) => i % 2));
    const box = [Math.min(...x), Math.min(...y), Math.max(...x), Math.max(...y)];
    const scale = LARGEST / Math.max(box[2] - box[0], box[3] - box[1]);
    for (const l of layers) l.paths ||= l.steps.map((s) => Board.paths(s));
    const copper = layers.filter((l) => l.type === "copper").sort((a, b) => a.order - b.order);

    const sheet = (layer, colour) => {
      const canvas = document.createElement("canvas");
      canvas.width = Math.round((box[2] - box[0]) * scale);
      canvas.height = Math.round((box[3] - box[1]) * scale);
      const context = canvas.getContext("2d");
      context.setTransform(scale, 0, 0, -scale, -box[0] * scale, box[3] * scale);
      if (layer) Board.paint(context, layer, colour);
      return context;
    };
    const over = (context, other) => {  // only where something is drawn already
      context.save();
      context.resetTransform();
      context.globalCompositeOperation = "source-atop";
      context.drawImage(other.canvas, 0, 0);
      context.restore();
    };

    const face = (side) => {
      const context = sheet(), metal = side === "top" ? copper[0] : copper.at(-1), of = (type) => layers.find((l) => l.type === type && l.side === side);
      const edge = Board.paths({ fills: edges, strokes: new Map() }).fill;
      context.fillStyle = MASK;
      context.fill(edge, "evenodd");
      if (metal) over(context, sheet(metal, COPPER));
      if (of("mask")) {
        const open = sheet(of("mask"), BARE);
        if (metal) over(open, sheet(metal, GOLD));
        over(context, open);
      }
      if (of("silk")) over(context, sheet(of("silk"), SILK));
      context.globalCompositeOperation = "destination-out";
      context.lineCap = "round";
      for (const h of holes.filter((h) => h.d >= TENTED)) {
        context.lineWidth = h.d;
        context.beginPath();
        context.moveTo(h.x, h.y);
        context.lineTo(h.x1, h.y1 + 1e-6);  // a line of no length isn't drawn
        context.stroke();
      }
      return context.canvas;
    };
    return { box, loops: edges, top: face("top"), bottom: face("bottom") };
  }

  return { read, loops };
})();
