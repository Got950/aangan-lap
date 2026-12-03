#!/usr/bin/env node
/* DoD-17: 0 raw hex / rgb() / px-magic outside token files (src/styles/tokens*.css).
   Allowed px: 0px 1px 2px (hairlines). Numbers passed as chart props are not CSS and are not checked. */
import { readdirSync, readFileSync, statSync } from "node:fs";
import { join, relative } from "node:path";

const ROOT = new URL("../src/", import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, "$1");
const TOKEN_FILE = /[\\/]styles[\\/]tokens[^\\/]*\.css$/;
// media queries cannot read var(); only the kit breakpoints (--vc-bp-*, and -1 for max-width) are allowed there
const BP = new Set(["543px","544px","767px","768px","991px","992px","1199px","1200px","1359px","1360px"]);
const RULES = [
  { id: "hex", rx: /(?<![\w&])#[0-9a-fA-F]{3,8}\b/g },
  { id: "rgb", rx: /\b(?:rgba?|hsla?)\(/g },
  { id: "px", rx: /(?<![\w.-])(?!0px|1px|2px)\d+(?:\.\d+)?px\b/g },
];

function* walk(dir) {
  for (const name of readdirSync(dir)) {
    const p = join(dir, name);
    if (statSync(p).isDirectory()) yield* walk(p);
    else if (/\.(css|tsx?|mjs)$/.test(name) && !/\.test\.tsx?$/.test(name)) yield p;
  }
}

let bad = 0;
for (const file of walk(ROOT)) {
  if (TOKEN_FILE.test(file)) continue;
  const lines = readFileSync(file, "utf8").split(/\r?\n/);
  lines.forEach((line, i) => {
    if (/lint-tokens-ignore/.test(line)) return;
    for (const { id, rx } of RULES) {
      for (const m of line.matchAll(rx)) {
        if (id === "px" && /^\s*@media/.test(line) && BP.has(m[0])) continue;
        bad++;
        console.log(`${relative(ROOT, file)}:${i + 1}  ${id}  ${m[0]}`);
      }
    }
  });
}
console.log(`-- ${bad} token violation(s)`);
process.exit(bad ? 1 : 0);
