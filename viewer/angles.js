// Graphs of a direction finder's angle error and antenna gain, from the angle-detail.json that benchmarks/aoa/scoring/angle_detail.py writes.
"use strict";

const Angles = (() => {
  const HEIGHT = 260, LEFT = 40, RIGHT = 14, TOP = 12, BOTTOM = 40;
  const BINS = [1, 2, 5, 10, 15];  // degrees of error where the map changes colour. The scorer gives full marks up to 2 and none from 15.

  function node(tag, attributes = {}, ...children) {
    const made = document.createElementNS("http://www.w3.org/2000/svg", tag);
    for (const [name, value] of Object.entries(attributes)) made.setAttribute(name, value);
    made.append(...children);
    return made;
  }

  const html = (tag, className, ...children) => {
    const made = document.createElement(tag);
    if (className) made.className = className;
    made.append(...children);
    return made;
  };

  // Round steps that cover low to high in about five.
  function ticks(low, high) {
    const step = [1, 2, 5, 10, 20, 50].find((s) => (high - low) / s <= 6) || 100, found = [];
    for (let v = Math.floor(low / step) * step; v < high + step; v += step) found.push(v);
    return found;
  }

  const deg = (v) => `${v.toFixed(1)}°`;
  const dbi = (v) => `${v.toFixed(1).replace("-", "\u2212")} dBi`;

  // One graph against angle. lines: [{name, values, className}]; band: {name, low, high}; top: where the scale stops, if values may go beyond.
  // It is drawn again when its width changes, so that its text stays the same size.
  function graph({ title, theta, lines, band, format, scoredTo, top = Infinity }) {
    const holder = html("div", "plot"), tip = html("div", "tip"), all = [...lines.flatMap((l) => l.values), ...(band ? [...band.low, ...band.high] : [])];
    const marks = ticks(Math.min(...all, Infinity), Math.min(top, Math.max(...all))), low = marks[0], high = marks.at(-1), last = theta.at(-1);
    const legend = html("div", "legend", ...lines.map((l) => html("span", "", html("i", `key ${l.className}`), l.name)), ...(band ? [html("span", "", html("i", "key band"), band.name)] : []));
    let svg, x, chosen = null;
    tip.hidden = true;

    function draw() {
      const width = holder.clientWidth;
      if (!width) return;
      x = (t) => LEFT + (t / last) * (width - LEFT - RIGHT);
      const y = (v) => TOP + (1 - (Math.min(v, high) - low) / (high - low)) * (HEIGHT - TOP - BOTTOM);
      const path = (values, from = theta) => values.map((v, i) => `${i ? "L" : "M"}${x(from[i]).toFixed(1)},${y(v).toFixed(1)}`).join("");
      const next = node("svg", { width, height: HEIGHT, role: "img", tabindex: 0, "aria-label": `${title}. The numbers are in the table below.` });
      if (scoredTo < last) {
        next.append(node("rect", { class: "beyond", x: x(scoredTo), y: TOP, width: x(last) - x(scoredTo), height: HEIGHT - TOP - BOTTOM }),
          node("text", { x: x(scoredTo) + 6, y: TOP + 13 }, "Not scored"));
      }
      for (const v of marks) {
        next.append(node("line", { class: v === low ? "axis" : "grid", x1: LEFT, x2: width - RIGHT, y1: y(v), y2: y(v) }),
          node("text", { x: LEFT - 6, y: y(v) + 4, "text-anchor": "end" }, String(v).replace("-", "\u2212")));
      }
      for (let t = 0; t <= last; t += width < 420 ? 20 : 10) next.append(node("text", { x: x(t), y: HEIGHT - BOTTOM + 16, "text-anchor": "middle" }, `${t}°`));
      next.append(node("text", { x: (LEFT + width - RIGHT) / 2, y: HEIGHT - 6, "text-anchor": "middle" }, "Angle from straight ahead"));
      if (band) next.append(node("path", { class: "band", d: `${path(band.high)}${path([...band.low].reverse(), [...theta].reverse()).replace("M", "L")}Z` }));
      for (const l of lines) next.append(node("path", { class: `line ${l.className}`, d: path(l.values) }));
      next.append(node("line", { class: "cross", y1: TOP, y2: HEIGHT - BOTTOM, visibility: "hidden" }));
      next.addEventListener("pointermove", (event) => {
        const t = ((event.clientX - next.getBoundingClientRect().left - LEFT) / (width - LEFT - RIGHT)) * last;
        point(theta.reduce((best, v, i) => (Math.abs(v - t) < Math.abs(theta[best] - t) ? i : best), 0));
      });
      next.addEventListener("pointerleave", () => point(null));
      next.addEventListener("focus", () => point(chosen ?? 0));
      next.addEventListener("blur", () => point(null));
      next.addEventListener("keydown", (event) => {
        const move = { ArrowLeft: -1, ArrowRight: 1 }[event.key];
        if (!move) return;
        event.preventDefault();
        point(Math.max(0, Math.min(theta.length - 1, (chosen ?? 0) + move)));
      });
      if (svg) svg.replaceWith(next);
      else holder.append(next);
      svg = next;
    }

    function point(i) {
      chosen = i;
      tip.hidden = i === null;
      const cross = svg.querySelector(".cross");
      cross.setAttribute("visibility", i === null ? "hidden" : "visible");
      if (i === null) return;
      cross.setAttribute("x1", x(theta[i]));
      cross.setAttribute("x2", x(theta[i]));
      tip.replaceChildren(html("div", "", `${theta[i]}° from straight ahead`),
        ...lines.map((l) => html("div", "", html("i", `key ${l.className}`), html("strong", "", format(l.values[i])), ` ${l.name}`)),
        ...(band ? [html("div", "", html("i", "key band"), html("strong", "", `${format(band.low[i])} to ${format(band.high[i])}`), ` ${band.name}`)] : []));
      const right = x(theta[i]) > holder.clientWidth / 2;
      tip.style.left = right ? "" : `${x(theta[i]) + 10}px`;
      tip.style.right = right ? `${holder.clientWidth - x(theta[i]) + 10}px` : "";
    }

    holder.append(tip);
    new ResizeObserver(draw).observe(holder);
    return html("figure", "", html("h2", "", title), legend, holder);
  }

  // The mean error in every direction, as if looking down on the board: straight ahead in the middle.
  function map({ theta, phi, error_map: errors, scored_to: scoredTo }) {
    const size = 340, middle = size / 2, step = theta[1] - theta[0], outer = theta.at(-1) + step / 2, turn = phi[1] - phi[0];
    const at = (t, p) => {
      const r = (t / outer) * (middle - 32), a = (p * Math.PI) / 180;
      return `${(middle + r * Math.cos(a)).toFixed(1)},${(middle - r * Math.sin(a)).toFixed(1)}`;
    };
    const radius = (t) => (t / outer) * (middle - 32);
    const svg = node("svg", { viewBox: `0 0 ${size} ${size}`, role: "img", "aria-label": "Mean angle error in each direction" });
    const readout = html("p", "note", "Point at a direction to read its error.");
    theta.forEach((t, i) => phi.forEach((p, j) => {
      if (!i && j) return;  // straight ahead is one direction
      const a = Math.max(0, t - step / 2), b = t + step / 2, from = p - turn / 2, to = p + turn / 2, error = errors[i][j];
      const bin = BINS.filter((limit) => error >= limit).length;
      const shape = i ? node("path", { d: `M${at(a, from)}A${radius(a)},${radius(a)} 0 0 0 ${at(a, to)}L${at(b, to)}A${radius(b)},${radius(b)} 0 0 1 ${at(b, from)}Z` })
        : node("circle", { cx: middle, cy: middle, r: radius(b) });
      shape.setAttribute("class", `cell bin${bin}`);
      const say = `${deg(error)} at ${t}° from straight ahead${i ? `, ${p}° round the board` : ""}`;
      shape.addEventListener("pointerenter", () => { readout.textContent = say; });
      svg.append(shape);
    }));
    svg.append(node("circle", { class: "ring", cx: middle, cy: middle, r: radius(scoredTo) }));
    for (const [text, x, y] of [["0°", size - 16, middle + 4], ["90°", middle, 14], ["180°", 15, middle + 4], ["270°", middle, size - 5]]) {
      svg.append(node("text", { x, y, "text-anchor": "middle" }, text));
    }
    const names = BINS.map((limit, i) => (i ? `${BINS[i - 1]} to ${limit}°` : `Under ${limit}°`)).concat(`${BINS.at(-1)}° or more`);
    return html("figure", "", html("h2", "", "Mean error in each direction"),
      html("p", "note", `Looking down on the board as in the PCB tab, with straight ahead in the middle and ${theta.at(-1)}° at the edge. The dashed ring is ${scoredTo}°, where scoring stops.`),
      html("div", "legend", ...names.map((name, i) => html("span", "", html("i", `key bin${i}`), name))), html("div", "map", svg), readout);
  }

  function rows({ theta, error, gain }) {
    return [["Angle", "Mean error", "90% are below", "Smallest", "Largest", "Mean gain", "Lowest", "Highest"],
      ...theta.map((t, i) => [`${t}°`, ...["mean", "p90", "min", "max"].map((k) => deg(error[k][i])), ...["mean", "min", "max"].map((k) => dbi(gain[k][i]))])];
  }

  // table is viewer.js's own.
  function page(found, table) {
    const { theta, error, gain, scored_to: scoredTo } = found, top = 30;
    const beyond = Math.max(...error.max) > top ? ` The scale stops at ${top}°, but the largest errors go up to ${deg(Math.max(...error.max))}: see the numbers.` : "";
    const numbers = html("details", "more", html("summary", "", "The numbers"), html("div", "scroll", table(rows(found))));
    const antennas = html("details", "more", html("summary", "", "Gain of each antenna"),
      html("p", "note", `Mean over the directions that are scored, up to ${scoredTo}°.`),
      table([["Antenna", "Gain"], ...Object.entries(found.antenna_gain_db).map(([name, value]) => [name, dbi(value)])]));
    return html("div", "graphs",
      html("p", "note", `The scored mean is ${deg(found.mean_error)}, over directions up to ${scoredTo}° from straight ahead. These graphs use the same simulation and signal strength, `
        + `with ${found.packets} simulated packets at each angle: ${found.phi.length} directions round the board, 4 polarisations and 3 channels. `
        + `The score counts any error over 30° as 30°, and these graphs don't.${beyond}`),
      html("p", "note", "The largest error is one packet, and can depend on the simulated noise as much as on the board. The mean and the 90% line are better for comparing boards."),
      graph({ title: "Angle error", theta, scoredTo, top, format: deg, band: { name: "Smallest to largest", low: error.min, high: error.max },
        lines: [{ name: "Mean", values: error.mean, className: "s1" }, { name: "90% are below", values: error.p90, className: "s2" }] }),
      map(found),
      graph({ title: "Antenna gain, dBi", theta, scoredTo, format: dbi, band: { name: "Lowest to highest", low: gain.min, high: gain.max },
        lines: [{ name: "Mean of all antennas and directions", values: gain.mean, className: "s1" }] }),
      html("p", "note", "Gain includes losses in the feed tracks and matching parts, and what is lost to the other antennas. Both polarisations are added together."),
      antennas, numbers);
  }

  // Every board's means on the same graphs. boards: [{label, found}]
  function compare(boards) {
    const { theta, scored_to: scoredTo } = boards[0].found;
    const lines = (of) => boards.map(({ label, found }, i) => ({ name: label, values: of(found), className: `s${i + 1}` }));
    return html("div", "graphs side", graph({ title: "Mean angle error", theta, scoredTo, top: 30, format: deg, lines: lines((f) => f.error.mean) }),
      graph({ title: "Mean antenna gain, dBi", theta, scoredTo, format: dbi, lines: lines((f) => f.gain.mean) }));
  }

  return { page, compare };
})();
