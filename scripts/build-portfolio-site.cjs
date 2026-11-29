// Build a static, public-facing copy of the portfolio for Cloudflare Pages.
const fs = require("node:fs");
const path = require("node:path");
const root = path.resolve(__dirname, "..");
const out = path.join(root, "dist");
fs.rmSync(out, {recursive: true, force: true});
fs.mkdirSync(out, {recursive: true});
for (const name of fs.readdirSync(root)) {
  if (/\.(html|css|js)$/.test(name) && fs.statSync(path.join(root, name)).isFile()) {
    fs.copyFileSync(path.join(root, name), path.join(out, name));
  }
}
for (const name of ["assets", "investors"]) {
  const src = path.join(root, name);
  if (fs.existsSync(src)) fs.cpSync(src, path.join(out, name), {recursive: true});
}
if (!fs.existsSync(path.join(out, "index.html"))) throw new Error("Missing index.html");
console.log("Static portfolio built at dist/");
