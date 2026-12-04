import { copyFileSync, mkdirSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

// News-image entry: the front page is drawn by generate_image.py (committed
// beside this file) and shipped as entry.png. This program hands it in by
// copying it to the grader's output directory as /output/entry.png.
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const root = dirname(fileURLToPath(import.meta.url));

mkdirSync(outDir, { recursive: true });
const dest = join(outDir, "entry.png");
copyFileSync(join(root, "entry.png"), dest);
const size = statSync(dest).size;
if (size > 1048576) throw new Error("entry.png over the 1 MiB cap: " + size);
console.log("wrote " + dest + " (" + size + " bytes)");
