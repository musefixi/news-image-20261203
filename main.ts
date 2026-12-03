// news-image-20261203 — entrypoint.
// Regenerates entry.png deterministically and writes it to the output dir.
// All paths are anchored to this file's own location (import.meta.url),
// so the entry works when run from any working directory on a read-only
// filesystem. If python3/Pillow is unavailable, the committed entry.png
// (byte-identical output of generate.py) is copied instead.

import { copyFileSync, existsSync, mkdirSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR || join(here, "out");
const outPath = join(outDir, "entry.png");
const scriptPath = join(here, "generate.py");
const committedPath = join(here, "entry.png");

mkdirSync(outDir, { recursive: true });

let regenerated = false;
try {
  execFileSync("python3", [scriptPath, "--out", outPath], {
    stdio: "inherit",
  });
  regenerated = existsSync(outPath);
} catch {
  regenerated = false;
}

if (!regenerated) {
  if (!existsSync(committedPath)) {
    throw new Error("generate.py failed and no committed entry.png exists");
  }
  copyFileSync(committedPath, outPath);
  console.log("python3 unavailable; copied committed entry.png to", outPath);
} else {
  console.log("entry.png regenerated at", outPath);
}
