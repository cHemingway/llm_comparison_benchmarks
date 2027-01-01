// The BOM tab's prices: matching the scored prices and a model's own estimates to parts.
//
//     node --test tests/test_prices.mjs
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import vm from "node:vm";

const context = vm.createContext({});
vm.runInContext(readFileSync(new URL("../viewer/prices.js", import.meta.url), "utf8"), context);
const Prices = vm.runInContext("Prices", context);

const row = (ref, mpn, lcsc = "") => ({ ref, value: "", mpn, lcsc });
const bom = [row("U1", "NRF5340-QKAA-R", "C3015611"), row("U3", "SKY13370-374LF", "C1"), row("U4", "SKY13370-374LF", "C1"), row("U5", "SKY13370-374LF", "C1"),
  row("U6", "LDL1117S33R", "C2"), row("D1", "SS34", "C3"), row("R1", "0402WGF1002TCE", "C25744"), row("J1", "HDR-1x4")];
const cost = { parts_usd: 11.5, assembly_for_5: {}, parts: { "C3015611 NRF5340-QKAA-R": 7.3, "C1 SKY13370-374LF": 3, "C2 LDL1117S33R": 0.2, "C3 SS34": 0.03, "C25744 0402WGF1002TCE": 0.001, "HDR-1x4 HDR-1x4": 0.3 } };
const work = (...lines) => Prices.work({ bom, cost, estimate: lines.map(([item, usd]) => ({ item, usd })) });
const close = (a, b) => assert.ok(Math.abs(a - b) < 1e-9, `${a} isn't ${b}`);

test("scored prices are for one piece, at the scored quantity", () => {
  const { boards, total, of } = work();
  assert.deepEqual([boards, total], [5, 11.5]);
  close(of.get("U4").scored, 1);
  close(of.get("J1").scored, 0.3);
  assert.equal(of.get("U4").model, null);
  assert.ok(![...of.values()].some((p) => p.differs));
});

test("the multimeter's prices come from board-facts.json", () => {
  const { boards, total, of } = Prices.work({ bom, facts: { total_usd: 3, lines: [{ refs: ["U3", "U4", "U5"], total_usd: 3 }] } });
  assert.deepEqual([boards, total], [1, 3]);
  close(of.get("U5").scored, 1);
  assert.equal(of.get("U1").scored, null);
});

test("an estimate is matched by code, part number, or the start of one", () => {
  const { of } = work(["nRF5340", "7.22"], ["U3-U5 SKY13370 at 15 pieces", "4.50"], ["C25744 0402WGF1002TCE (100 for lot)", "0.02"]);
  close(of.get("U1").model, 7.22);
  close(of.get("U3").model, 1.5);
  assert.deepEqual(["U1", "U3", "R1"].map((r) => of.get(r).differs), [false, true, false]);  // 1.9 cents apart is nothing
});

test("lines for several parts, fees and boards aren't a part's price", () => {
  const { of } = work(["U6 LDL1117 and D1 D2", "0.65"], ["Bare 4-layer PCB (158x158mm JLC04161H-7628)", "7"], ["Fitting U1", "1"], ["other parts", "2"], ["SS34", ""]);
  assert.ok([...of.values()].every((p) => p.model === null));
});
