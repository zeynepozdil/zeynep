const fs = require("fs");
const katex = require("/tmp/katex-node/node_modules/katex");

const src = process.argv[2];
const dest = process.argv[3];
let html = fs.readFileSync(src, "utf8");

function decode(tex) {
  return tex.replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&amp;/g, "&");
}

function render(tex, display) {
  try {
    return katex.renderToString(decode(tex), {
      displayMode: display,
      throwOnError: true,
      strict: "ignore",
      output: "html",
    });
  } catch (err) {
    console.error("KaTeX failed:", tex);
    console.error(err.message);
    process.exit(1);
  }
}

html = html.replace(/\\\[([\s\S]*?)\\\]/g, (_, tex) => render(tex, true));
html = html.replace(/\\\(([\s\S]*?)\\\)/g, (_, tex) => render(tex, false));
fs.writeFileSync(dest, html);
const left = (html.match(/\\\(|\\\[/g) || []).length;
if (left) {
  console.error("Unrendered math delimiters left:", left);
  process.exit(1);
}
console.log("rendered", dest);
