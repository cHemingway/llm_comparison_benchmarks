// The viewer's Gerber reader, and how it finds parts and nets in a sentence.
//
//     node --test tests/test_board.mjs
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import vm from "node:vm";

const context = vm.createContext({ console });
for (const name of ["gerber", "board", "gerber3d"]) vm.runInContext(readFileSync(new URL(`../viewer/${name}.js`, import.meta.url), "utf8"), context);
const { Gerber, Netlist, Gerber3D } = vm.runInContext("({ Gerber, Netlist, Gerber3D })", context);

const HEAD = "%FSLAX46Y46*%%MOMM*%";
const gerber = (body) => Gerber.gerber(`${HEAD}${body}M02*`);
const size = (c) => {
  const x = c.filter((_, i) => i % 2 === 0), y = c.filter((_, i) => i % 2);
  return [Math.min(...x), Math.min(...y), Math.max(...x), Math.max(...y)].map((v) => Math.round(v * 100) / 100 + 0);
};

test("flashes, and a macro with sums and a rotation", () => {
  const { flashes } = gerber("%AMBOX*0 a comment*$3=$1x2*21,1,$3,$2-0.5,0,0,0*%%ADD10BOX,1X1.5*%%ADD11O,3X1*%D10*X5000000Y1000000D03*%LR90*%D11*X0Y0D03*");
  assert.deepEqual(size(flashes[0].contours[0]), [4, 0.5, 6, 1.5]);
  assert.deepEqual(size(flashes[1].contours[0]), [-0.5, -1.5, 0.5, 1.5]);
});

test("tracks, arcs and areas, some of them cleared", () => {
  const { steps } = gerber("%ADD10C,0.2*%D10*G01*X0Y0D02*X1000000D01*G75*G03*X-1000000Y0I-1000000J0D01*%LPC*%G36*G01*X0Y0D02*Y1000000D01*X1000000D01*X0Y0D01*G37*");
  assert.deepEqual(Array.from(steps, (s) => s.clear), [false, true]);
  const [line, half] = steps[0].strokes.get(0.2);
  assert.deepEqual(Array.from(line), [0, 0, 1, 0]);
  assert.deepEqual(size(Array.from(half)), [-1, 0, 1, 1]);
  assert.equal(steps[1].fills.length, 1);
});

test("what can't be drawn is an error", () => {
  assert.throws(() => gerber("%SRX2Y1I5J0*%"), /isn't supported/);
  assert.throws(() => gerber("%AMRING*1,1,2,0,0*1,0,1,0,0*%%ADD10RING*%"), /cut a hole/);
  assert.throws(() => Gerber.drill("M48\nMETRIC\nT1C0.3\n%\nT1\nX100Y200\n"), /decimal point/);
});

test("slots that are routed, as KiCad can write them", () => {
  const { holes } = Gerber.drill("M48\nMETRIC\nT1C0.6\n%\nG90\nG05\nT1\nX1.0Y1.0\nG00X45.68Y8.18\nM15\nG01X45.68Y7.08\nG01X46.0Y7.08\nM16\nG05\nX2.0Y2.0\nM30\n");
  assert.deepEqual(Array.from(holes, (h) => [h.x, h.y, h.x1, h.y1, h.d]), [[1, 1, 1, 1, 0.6], [45.68, 8.18, 45.68, 7.08, 0.6], [45.68, 7.08, 46, 7.08, 0.6], [2, 2, 2, 2, 0.6]]);
  assert.throws(() => Gerber.drill("M48\nMETRIC\nT1C0.6\n%\nT1\nG00X1.0Y1.0\nM15\nG02X2.0Y2.0A1.0\n"), /isn't supported/);
});

test("drill files in inches, with slots and unplated holes", () => {
  const { holes, plated } = Gerber.drill("M48\nINCH\n;TYPE=NPTH\nT1C0.1\n%\nT1\nX1.0Y2.0\nX0.0Y0.0G85X1.0Y0.0\nM30\n");
  assert.equal(plated, false);
  assert.deepEqual(Array.from(holes, (h) => [h.x, h.y, h.x1, h.d].map((v) => Math.round(v * 100) / 100)), [[25.4, 50.8, 25.4, 2.54], [0, 0, 25.4, 2.54]]);
});

test("names in a sentence", () => {
  const pad = (ref, pin, net) => ({ ref, pin, net, x_mm: "0", y_mm: "0", side: "top" });
  const list = new Netlist([pad("U1", "46", "+3V3"), pad("R4", "1", "+3V3"), pad("R4", "2", "/usb/VBUS"), pad("C7", "1", "GND"), pad("C8", "1", "GND"), pad("C9", "1", "GND")], [], { mcu: "U1" });
  const found = (text, chip) => Array.from(list.find(text, chip)).filter((p) => typeof p !== "string").map((p) => [p.text, p.net || p.pads.map((q) => `${q.ref}.${q.pin}`).join(" ")]);
  assert.deepEqual(found("R4 has both pads on +3V3. R4.2 is on VBUS, C7-C9 aren't, nor is R44."),
    [["R4", "R4.1 R4.2"], ["+3V3", "+3V3"], ["R4.2", "R4.2"], ["VBUS", "/usb/VBUS"], ["C7-C9", "C7.1 C8.1 C9.1"]]);
  assert.deepEqual(found("VREG_AVDD (pin 46) is on +3V3", "mcu"), [["VREG_AVDD (pin 46)", "U1.46"], ["+3V3", "+3V3"]]);
  assert.deepEqual(found("VREG_AVDD (pin 46)"), []);
});

test("layers without attributes are told apart by name", () => {
  const found = (name) => { const l = Gerber.layer(name, ""); return l && [l.type, l.order ?? l.side ?? ""].join(" ").trim(); };
  const names = ["F_Cu.gbr", "board-In2_Cu.gbr", "x/B.Cu.gbr", "a.gtl", "a.g2", "a.gbl", "b-B_Silkscreen.gbr", "a.gto", "F_Mask.gbr", "Edge_Cuts.gbr", "F_Paste.gbr"];
  assert.deepEqual(names.map(found), ["copper 1", "copper 3", "copper 99", "copper 1", "copper 3", "copper 99", "silk bottom", "silk top", "mask top", "outline", null]);
});

test("a PCB's outline, from lines in any order and direction", () => {
  const square = [[0, 0, 9, 0], [0, 9, 0, 0], [9, 9, 9, 0], [9, 9, 0, 9]], round = [[5, 4, 4, 5, 3, 4, 4, 3, 5, 4]];
  const found = Array.from(Gerber3D.loops([...square, ...round]), (l) => Array.from(l));
  assert.deepEqual(found.map(size), [[3, 3, 5, 5], [0, 0, 9, 9]]);
  assert.ok(found.every((l) => l[0] === l.at(-2) && l[1] === l.at(-1)));
  assert.throws(() => Gerber3D.loops(square.slice(1)), /isn't closed/);
});
