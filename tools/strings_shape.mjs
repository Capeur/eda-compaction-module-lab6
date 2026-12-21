// Same-shape check for the lab's strings module (compact-1d-strings.js): the en, fr and zh blocks must have
// identical keys at every level and identical {placeholder} sets in every string leaf, so a built copy can
// switch DEFAULT_LANG without a half-translated lab.
//   node tools/strings_shape.mjs <built compact-1d-strings.js>
// The module exports STRINGS ({en, fr, zh}) and DEFAULT_LANG; STRINGS is compared across the three languages.
import { pathToFileURL } from "node:url";
import { resolve } from "node:path";

const mod = await import(pathToFileURL(resolve(process.argv[2])).href);
const S = mod.STRINGS;
const bad = [];
const placeholders = (s) => [...String(s).matchAll(/\{(\w+)\}/g)].map((m) => m[1]).sort().join(",");

function walk(a, b, path) {
  const ka = Object.keys(a), kb = Object.keys(b);
  for (const k of ka) if (!(k in b)) bad.push(`${path}.${k}: missing in the other language`);
  for (const k of kb) if (!(k in a)) bad.push(`${path}.${k}: not in the reference language`);
  for (const k of ka) {
    if (!(k in b)) continue;
    const va = a[k], vb = b[k];
    if (typeof va === "object" && va !== null) {
      if (typeof vb !== "object" || vb === null) { bad.push(`${path}.${k}: object vs ${typeof vb}`); continue; }
      walk(va, vb, `${path}.${k}`);
    } else if (typeof va === "function") {
      if (typeof vb !== "function" || va.length !== vb.length) bad.push(`${path}.${k}: function arity differs`);
    } else if (placeholders(va) !== placeholders(vb)) {
      bad.push(`${path}.${k}: placeholders {${placeholders(va)}} vs {${placeholders(vb)}}`);
    }
  }
}

for (const lang of ["fr", "zh"]) {
  if (!S[lang]) { bad.push(`STRINGS.${lang}: missing`); continue; }
  walk(S.en, S[lang], lang);
}
console.log(bad.length ? bad.join("\n") : "shape ok (en = fr = zh)");
process.exit(bad.length ? 1 : 0);
