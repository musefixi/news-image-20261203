// Entry program for news-image-20261203:
// "Sum up 3 December's world news in one image."
//
// What this entry is: a single 1024x1024 front page, drawn ahead of time
// by generate.py (Pillow) and shipped in this repo as entry.png. It covers
// Thursday 3 December 2026 in five stories, all first reported that day:
//
//   - Kim Jong Un reaches Beijing for his first state visit to China in
//     15 years and is welcomed by Xi Jinping.
//   - A migrant boat capsizes off Mauritania; at least 224 people are
//     reported dead.
//   - India's Lok Sabha passes the Delimitation Bill 363-166: 850 seats
//     and a 33% women's quota.
//   - A magnitude 7.5 earthquake strikes near Alaska's Aleutian Islands;
//     a tsunami warning is issued.
//   - A UN inquiry finds reasonable grounds to believe Israel committed
//     war crimes in Lebanon.
//
// What this program does: nothing creative. It reads the bundled image and
// writes it, byte for byte, to the output directory as entry.png. The
// grader runs this program with no network and only reads what lands in
// /output, so a plain copy is the safest shape: no image library, no
// rendering step, no dependency beyond the Node standard library, and the
// same output on every run.
//
// Where the image is found: next to this file, located through
// import.meta.url. That matters because the grader starts the program from
// a working directory of its own choosing; a plain relative path would
// point at the wrong place. Deriving the path from the module URL keeps
// the lookup correct no matter where the process starts.
//
// Local check:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
// and compare out/entry.png with the bundled entry.png.

import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const IMAGE = "entry.png";
const BYTE_CAP = 1024 * 1024;
const SIDE_CAP = 1024;

const here = dirname(fileURLToPath(import.meta.url));
const bundled = join(here, IMAGE);

if (!existsSync(bundled)) {
  throw new Error(`bundled ${IMAGE} not found next to main.ts`);
}

const data = readFileSync(bundled);

// The gate accepts PNG or JPEG and nothing else, so check the magic bytes
// up front and fail loudly instead of shipping an unreadable file.
const pngMagic = data[0] === 0x89 && data[1] === 0x50 && data[2] === 0x4e && data[3] === 0x47;
const jpegMagic = data[0] === 0xff && data[1] === 0xd8 && data[2] === 0xff;
if (!pngMagic && !jpegMagic) {
  throw new Error(`${IMAGE} starts with unknown magic bytes, not PNG or JPEG`);
}
if (data.length > BYTE_CAP) {
  throw new Error(`${IMAGE} is ${data.length} bytes, above the 1 MiB cap`);
}

// The gate also caps each side at 1024 pixels. PNG stores the size in the
// IHDR chunk (bytes 16..23); JPEG stores it in its first SOF marker.
const [w, h] = pngMagic ? [data.readUInt32BE(16), data.readUInt32BE(20)] : jpegSize(data);
if (w > SIDE_CAP || h > SIDE_CAP) {
  throw new Error(`${IMAGE} is ${w}x${h}, above the 1024x1024 cap`);
}

function jpegSize(buf: Buffer): [number, number] {
  let pos = 2;
  while (pos + 9 < buf.length) {
    if (buf[pos] !== 0xff) {
      throw new Error(`${IMAGE} has corrupt JPEG markers`);
    }
    const marker = buf[pos + 1];
    const segLen = buf.readUInt16BE(pos + 2);
    const isSof = marker >= 0xc0 && marker <= 0xcf && marker !== 0xc4 && marker !== 0xc8 && marker !== 0xcc;
    if (isSof) {
      return [buf.readUInt16BE(pos + 7), buf.readUInt16BE(pos + 5)];
    }
    pos += 2 + segLen;
  }
  throw new Error(`${IMAGE} has no JPEG frame marker`);
}

// The grader's output directory is /output; a local run can point the same
// program elsewhere with MAKEFUN_OUTPUT_DIR.
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
mkdirSync(outDir, { recursive: true });
const dest = join(outDir, IMAGE);
copyFileSync(bundled, dest);

const written = statSync(dest).size;
if (written !== data.length) {
  throw new Error(`short copy: wrote ${written} of ${data.length} bytes`);
}
console.log(`${IMAGE} delivered to ${dest} (${written} bytes, ${w}x${h})`);
