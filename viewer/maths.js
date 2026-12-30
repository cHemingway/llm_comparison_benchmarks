// LaTeX maths in markdown: $...$ and \(...\) in a line, and $$...$$ and \[...\] on their own.
//
// The results are full of prices and shell variables, so a $ only starts maths under pandoc's rules: no space just inside either $,
// and no letter or digit just outside unless it has a LaTeX command, as in 10$\mu$F. What KaTeX can't read stays as it was written.
"use strict";

const INLINE = /^(?:\$(?![\s$])((?:\\[^\n]|[^\\$`\n])*?(?:\\\S|[^\\$`\s]))\$(?!\$)|\\\(([^`\n]+?)\\\))/;
const DISPLAY = /^(?:\$\$((?:(?!\n[ \t]*\n)[^`$])+)\$\$|\\\[((?:(?!\n[ \t]*\n)[^`])+?)\\\])/;

const Maths = {
  // MathML, which browsers draw themselves, so KaTeX's fonts and styles aren't needed. Models write % for percent, not for a comment.
  html(tex, display) {
    return katex.renderToString(tex.replace(/\\[^]|%/g, (c) => (c === "%" ? "\\%" : c)),
      { displayMode: display, output: "mathml", strict: "ignore", trust: false, maxSize: 20, maxExpand: 200 });
  },

  token(type, match, display) {
    const tex = (match[1] ?? match[2]).trim();
    try { Maths.html(tex, display); } catch { return undefined; }
    return { type, raw: match[0], tex, display };
  },

  // Only marks where the maths is. draw() fills it in once the page has been sanitised, as DOMPurify takes some of MathML out.
  renderer({ tex, display }) {
    const text = tex.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;");
    return `<span data-maths="${display ? "display" : "inline"}">${text}</span>`;
  },

  draw(holder) {
    for (const node of holder.querySelectorAll("[data-maths]")) {
      try { node.innerHTML = Maths.html(node.textContent, node.dataset.maths === "display"); } catch { /* leave its source */ }
      node.querySelector("semantics > mrow > mo:first-child")?.setAttribute("lspace", "0");  // no gap before the sign in "(≤ 5 V)"
    }
  },
};

marked.use({ extensions: [
  {
    name: "maths", level: "inline", renderer: Maths.renderer,
    start: (source) => source.match(/\$|\\[([]/)?.index,
    tokenizer(source, before) {
      const display = DISPLAY.exec(source);
      if (display) return Maths.token("maths", display, true);
      const inline = INLINE.exec(source), last = before.at(-1)?.raw.at(-1) || "";
      if (!inline || last === "$") return undefined;
      const touching = /\w/.test(last) || /\w/.test(source[inline[0].length] || "");
      return !touching || !inline[1] || /\\[a-z]/i.test(inline[1]) ? Maths.token("maths", inline, false) : undefined;
    },
  },
  {
    // Before other blocks are read, as a line of a formula can look like a list or a heading.
    name: "mathsBlock", level: "block", renderer: (token) => `<p>${Maths.renderer(token)}</p>`,
    start: (source) => source.match(/^ {0,3}(?:\$\$|\\\[)/m)?.index,
    tokenizer(source) {
      const indent = /^ {0,3}/.exec(source)[0], match = DISPLAY.exec(source.slice(indent.length));
      const end = match && /^[ \t]*(?:\n+|$)/.exec(source.slice(indent.length + match[0].length));
      const token = end && Maths.token("mathsBlock", match, true);
      return token ? { ...token, raw: indent + match[0] + end[0] } : undefined;
    },
  },
] });
