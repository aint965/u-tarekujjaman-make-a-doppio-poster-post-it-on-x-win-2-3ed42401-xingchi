// Doppio poster entry for make.fun (program/v1, Node 22, standard library only).
//
// What this program does, and nothing more: it hands the entry's post file to
// the grader. The post itself lives on X; the house reads its public counts
// from there, so nothing written here about the post is scored.
//
// Layout of the run:
//   - the repository root holds POST.json ({"url": "https://x.com/<handle>/status/<id>"})
//   - the grader mounts the repo at MAKEFUN_BOT_DIR ("/bot" in the sandbox)
//     and expects the copy at MAKEFUN_OUTPUT_DIR ("/output" in the sandbox)
//   - locally, both variables can point at the working tree and an "out" dir:
//
//       mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts
//
// The copy is byte-for-byte and deterministic: two runs write the same bytes,
// there is no network access, no clock use and no file read outside the repo.

import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { join, resolve } from "node:path";

// Where the grader puts things. The env vars are the local stand-ins.
const repoRoot = resolve(process.env.MAKEFUN_BOT_DIR ?? "/bot");
const outputDir = resolve(process.env.MAKEFUN_OUTPUT_DIR ?? "/output");

const sourcePath = join(repoRoot, "POST.json");
const targetPath = join(outputDir, "POST.json");

// Fail loudly (and non-zero) if the post file is missing: a silent empty
// output would only surface later as an invalid entry.
if (!existsSync(sourcePath)) {
  console.error(`POST.json not found in repository root: ${sourcePath}`);
  process.exit(1);
}

// Read first so a malformed file is caught here, then write the exact bytes.
const postFile = readFileSync(sourcePath);
let parsed: unknown;
try {
  parsed = JSON.parse(postFile.toString("utf8"));
} catch {
  console.error("POST.json is not valid JSON");
  process.exit(1);
}
if (
  typeof parsed !== "object" ||
  parsed === null ||
  typeof (parsed as { url?: unknown }).url !== "string"
) {
  console.error('POST.json must be a JSON object with a string "url" field');
  process.exit(1);
}

mkdirSync(outputDir, { recursive: true });
writeFileSync(targetPath, postFile);
