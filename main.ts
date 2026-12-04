// Copy entry.png to $MAKEFUN_OUTPUT_DIR/entry.png after validating it.
// Node 22+, standard library only. No dependencies, no randomness.

import { copyFileSync, existsSync, readFileSync, statSync, mkdirSync } from "node:fs";
import { join } from "node:path";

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

const source = "entry.png";
if (!existsSync(source)) {
  fail("entry.png not found in the current directory");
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
console.log(`copied entry.png (${info.size} bytes, 1024x1024) to ${destination}`);
