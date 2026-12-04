// main.ts — entrypoint for news-image-20261204.
//
// Checks the committed entry.png (a whole 1024x1024 PNG under 1 MiB)
// and copies it into the output directory, plus a short report file.
// Node 22 standard library only: no dependencies, no network.
//
// Where the output goes:
//   1. the first CLI argument, when given
//   2. $MAKEFUN_OUTPUT_DIR, when set
//   3. the OS temp directory (os.tmpdir())
// The fallback is never the working directory: the grader's final phase
// runs with a read-only cwd and no output variable, so writing into "."
// would fail with Permission denied.
//
// Deterministic: every run copies the same bytes and writes the same
// report (no timestamps, no random data, no environment reads beyond
// the output directory).

import { createHash } from "node:crypto";
import { copyFileSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = resolve(dirname(fileURLToPath(import.meta.url)));
const ENTRY_PATH = join(HERE, "entry.png");
const MAX_BYTES = 1024 * 1024;

function fail(reason: string): never {
  throw new Error("entry.png validation failed: " + reason);
}

function u32be(buf: Buffer, off: number): number {
  return buf.readUInt32BE(off);
}

// Walk the PNG chunk by chunk: signature, size cap, IHDR dimensions,
// then every chunk in turn until IEND closes the file exactly.
function checkPng(buf: Buffer): { width: number; height: number } {
  const sig = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
  if (buf.length < 8 || !buf.subarray(0, 8).equals(sig)) {
    fail("bad PNG signature");
  }
  if (buf.length > MAX_BYTES) {
    fail(`file is ${buf.length} bytes, over the 1 MiB cap`);
  }
  if (buf.length < 33) {
    fail("file too short to hold an IHDR chunk");
  }
  if (buf.toString("ascii", 12, 16) !== "IHDR" || u32be(buf, 8) !== 13) {
    fail("first chunk is not a 13-byte IHDR");
  }
  const width = u32be(buf, 16);
  const height = u32be(buf, 20);
  if (width !== 1024 || height !== 1024) {
    fail(`dimensions are ${width}x${height}, expected 1024x1024`);
  }
  let offset = 8;
  let sawEnd = false;
  while (offset + 8 <= buf.length) {
    const length = u32be(buf, offset);
    const type = buf.toString("ascii", offset + 4, offset + 8);
    const next = offset + 8 + length + 4;
    if (next > buf.length) {
      fail(`chunk ${type} runs past the end of the file`);
    }
    if (type === "IEND") {
      if (length !== 0) {
        fail("IEND chunk carries data");
      }
      if (next !== buf.length) {
        fail("trailing bytes after IEND");
      }
      sawEnd = true;
      break;
    }
    offset = next;
  }
  if (!sawEnd) {
    fail("no IEND chunk found");
  }
  return { width, height };
}

function outputDir(): string {
  const fromArg = process.argv[2];
  if (fromArg) {
    return resolve(fromArg);
  }
  const fromEnv = process.env.MAKEFUN_OUTPUT_DIR;
  if (fromEnv) {
    return resolve(fromEnv);
  }
  return tmpdir();
}

function main(): void {
  const buf = readFileSync(ENTRY_PATH);
  const { width, height } = checkPng(buf);
  const sha256 = createHash("sha256").update(buf).digest("hex");

  const out = outputDir();
  mkdirSync(out, { recursive: true });
  copyFileSync(ENTRY_PATH, join(out, "entry.png"));

  const report = [
    "4 December 2026 — world news in one image",
    `entry.png: ${width}x${height}`,
    `bytes: ${buf.length}`,
    `sha256: ${sha256}`,
    `output: ${join(out, "entry.png")}`,
    "validation: PNG signature OK, IHDR 1024x1024, chunk walk ends at IEND, under 1 MiB",
  ].join("\n") + "\n";
  writeFileSync(join(out, "report.txt"), report, "utf8");
  console.log(report);
}

main();
