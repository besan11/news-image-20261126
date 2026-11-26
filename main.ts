// Entry program for news-image-20261126 (Node 22, stdlib only).
//
// The submitted image lives in this repo as entry.png. It was drawn on
// this machine by render.py from the checked 26 November 2026 news
// brief documented in NOTES.md. The grader runs this program twice
// with no network, so all it does is place a byte-identical copy of
// that PNG at $MAKEFUN_OUTPUT_DIR/entry.png (falling back to /output)
// after confirming the file really is a PNG.
//
// Run locally with:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const PNG_SIGNATURE = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];

const here = dirname(fileURLToPath(import.meta.url));
const pixels = readFileSync(join(here, "entry.png"));
const signature = [...pixels.subarray(0, PNG_SIGNATURE.length)];
if (signature.join(",") !== PNG_SIGNATURE.join(",")) {
  throw new Error("entry.png does not start with the PNG signature");
}

const targetDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
mkdirSync(targetDir, { recursive: true });
const target = join(targetDir, "entry.png");
writeFileSync(target, pixels);
console.log(`entry.png (${pixels.length} bytes) -> ${target}`);
