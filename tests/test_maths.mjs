// Which dollar signs in markdown the viewer reads as LaTeX maths.
//
//     node --test tests/test_maths.mjs
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import vm from "node:vm";

const context = vm.createContext({ console });
for (const name of ["vendor/marked", "vendor/katex", "maths"]) {
  vm.runInContext(readFileSync(new URL(`../viewer/${name}.js`, import.meta.url), "utf8"), context);
}
const { marked, Maths } = vm.runInContext("({ marked, Maths })", context);
const found = (source) => Array.from(marked.parse(source).matchAll(/<span data-maths="(\w+)">([^]*?)<\/span>/g), (m) => [m[1], m[2]]);

test("maths in a line", () => {
  assert.deepEqual(found(String.raw`- **$-66.2\text{ dB}$ at 150 kHz**, low-$V_F$ and ($\ll 1500\text{ V}$)`),
    [["inline", String.raw`-66.2\text{ dB}`], ["inline", "V_F"], ["inline", String.raw`\ll 1500\text{ V}`]]);
  assert.deepEqual(found(String.raw`\(I_1 * R_1\) and \(I_2 * R_2\)`), [["inline", "I_1 * R_1"], ["inline", "I_2 * R_2"]]);
  assert.deepEqual(found(String.raw`$-20\%$ and $x$`), [["inline", String.raw`-20\%`], ["inline", "x"]]);
  assert.deepEqual(found(String.raw`10$\mu$F and 2$,\Omega$`), [["inline", String.raw`\mu`], ["inline", String.raw`,\Omega`]]);
  assert.deepEqual(found("| a |\n|---|\n| $V < 5$ |"), [["inline", "V &lt; 5"]]);
});

test("maths on its own", () => {
  for (const source of ["$$a = b$$", "So\n$$\na\n= b\n- c\n$$\nthen", "\\[\na = b\n\\]", "So $$a = b$$ then"]) {
    assert.deepEqual(found(source).map((m) => m[0]), ["display"], source);
  }
  assert.match(marked.parse("$$\na\n$$\n# After"), /<h1>After/);
});

test("prices, shell variables and code aren't maths", () => {
  for (const source of ["~$0.51 for 50, and $0.30/part", "($0 loading fee), and ($3.00 / 50 = $0.06/board)", "$5-$10", "$5/$10 or US$5 a$", "$PATH:$HOME",
    "`$V_F$`", "```\n$V_F$\n$$a$$\n```", String.raw`\$5 and 6\$`, "$ a $", "costs $5 `x$`"]) assert.deepEqual(found(source), [], source);
  assert.deepEqual(found("$0.51 with $I^2t$, then $0.30"), [["inline", "I^2t"]]);
});

test("what KaTeX can't read stays as it was", () => {
  assert.equal(marked.parse(String.raw`$\nonsense{$ and **b**`).trim(), String.raw`<p>$\nonsense{$ and <strong>b</strong></p>`);
});

test("MathML, with percent signs kept", () => {
  assert.match(Maths.html("5%", false), /<math.*%<\/mi>|<math.*%<\/mo>/);
  assert.doesNotMatch(Maths.html(String.raw`\href{javascript:alert(1)}{x}`, false), /<\w+[^>]*href=/);
});
