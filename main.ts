// Copy entry.png to $MAKEFUN_OUTPUT_DIR/entry.png after validating it.
// Node 22+, standard library only. No dependencies, no randomness.

import { chmodSync, copyFileSync, existsSync, readFileSync, statSync, mkdirSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

const MAX_BYTES = 1024 * 1024; // 1 MiB
const PNG_SIGNATURE = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

function fail(message: string): never {
  console.error(`error: ${message}`);
  process.exit(1);
}

function readPngDimensions(data: Buffer): { width: number; height: number } {
  if (data.length < 33 || !data.subarray(0, 8).equals(PNG_SIGNATURE)) {
    fail("entry.png is not a valid PNG file");
  }
  // Layout after the 8-byte signature: chunk length (4) + "IHDR" (4)
  // + width (4, BE) + height (4, BE).
  const chunkType = data.subarray(12, 16).toString("ascii");
  if (chunkType !== "IHDR") {
    fail("entry.png has no IHDR chunk");
  }
  return {
    width: data.readUInt32BE(16),
    height: data.readUInt32BE(20),
  };
}

// Resolve entry.png from the program's own location, not the working
// directory: the grader runs `node /bot/main.ts` from cwd `/`, where a bare
// relative path names no file. Prefer MAKEFUN_BOT_DIR when the grader sets
// it, otherwise use import.meta.url (the directory containing main.ts).
const botDir = process.env.MAKEFUN_BOT_DIR;
const source = botDir
  ? join(botDir, "entry.png")
  : fileURLToPath(new URL("./entry.png", import.meta.url));
if (!existsSync(source)) {
  fail(`entry.png not found at ${source}`);
}

const info = statSync(source);
if (info.size > MAX_BYTES) {
  fail(`entry.png is ${info.size} bytes, over the 1 MiB limit`);
}

const bytes = readFileSync(source);
const { width, height } = readPngDimensions(bytes);
if (width !== 1024 || height !== 1024) {
  fail(`entry.png is ${width}x${height}, expected 1024x1024`);
}

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? ".";
mkdirSync(outDir, { recursive: true });
const destination = join(outDir, "entry.png");
copyFileSync(source, destination);
chmodSync(destination, 0o644); // readable by any user (incl. the grader)
console.log(`copied entry.png (${info.size} bytes, 1024x1024) to ${destination}`);
