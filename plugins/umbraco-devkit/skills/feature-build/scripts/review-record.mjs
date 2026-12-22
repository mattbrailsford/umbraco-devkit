#!/usr/bin/env node
// Records a reviewer's verdict together with the exact code it covers, so task-done.mjs can
// refuse to commit a task nobody reviewed, or one that changed after its review.
//
// The reviewer runs it as the last thing it does, in the worktree it reviewed:
//   node review-record.mjs PASS|FAIL [--cwd <dir>]
//
// It writes .umbraco-devkit/review/verdict.json in that worktree: the verdict, and a git tree
// of the working copy (new files included, ignored files left out). It stages nothing: the
// tree is built in a temporary index. Each review overwrites the last one.
//
// Prints one line. Exit 0 recorded, 1 git failed, 2 bad arguments. Node only, no dependencies.

import { execFileSync } from "node:child_process";
import { copyFileSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

function git(cwd, args, env = {}) {
  return execFileSync("git", args, {
    cwd, encoding: "utf8", env: { ...process.env, ...env }, maxBuffer: 64 * 1024 * 1024,
    stdio: ["ignore", "pipe", "pipe"],
  }).trim();
}

const recordFile = (root) => path.join(root, ".umbraco-devkit", "review", "verdict.json");

/** The working copy as a git tree, without touching the real index. */
export function snapshot(root) {
  const dir = mkdtempSync(path.join(tmpdir(), "review-record-"));
  try {
    const index = path.join(dir, "index");
    // Start from the real index: git then rehashes only the files that changed.
    const real = path.resolve(root, git(root, ["rev-parse", "--git-path", "index"]));
    if (existsSync(real)) copyFileSync(real, index);
    git(root, ["add", "-A", "--", ":/"], { GIT_INDEX_FILE: index });
    return git(root, ["write-tree"], { GIT_INDEX_FILE: index });
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
}

export function writeReview(cwd, verdict) {
  const root = git(cwd, ["rev-parse", "--show-toplevel"]);
  const file = recordFile(root);
  mkdirSync(path.dirname(file), { recursive: true });
  const ignore = path.join(root, ".umbraco-devkit", ".gitignore");
  if (!existsSync(ignore)) writeFileSync(ignore, "*\n");
  const record = { verdict, tree: snapshot(root), at: new Date().toISOString() };
  writeFileSync(file, `${JSON.stringify(record, null, 2)}\n`);
  return record;
}

/**
 * Why the working copy can't be committed as reviewed, or "" when it can. `owned` lists the
 * repo-relative paths that may change after a review: the plan's own files.
 */
export function reviewProblem(root, owned) {
  let record;
  try {
    record = JSON.parse(readFileSync(recordFile(root), "utf8"));
  } catch {
    return "no review is recorded in this worktree";
  }
  if (record.verdict !== "PASS") return `the last review recorded here is ${record.verdict}, not PASS`;
  let changed;
  try {
    changed = git(root, ["diff", "--name-only", record.tree, snapshot(root), "--", ":/",
      ...owned.map((p) => `:(exclude,top)${p}`)]).split(/\r?\n/).filter(Boolean);
  } catch {
    return "the recorded review can't be compared with this code";
  }
  if (!changed.length) return "";
  const more = changed.length > 5 ? ` and ${changed.length - 5} more` : "";
  return `code changed since its review: ${changed.slice(0, 5).join(", ")}${more}`;
}

function main(argv) {
  let cwd = process.cwd();
  let verdict;
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === "--cwd" && argv[i + 1]) cwd = argv[++i];
    else if (/^(PASS|FAIL)$/.test(argv[i]) && !verdict) verdict = argv[i];
    else verdict = "?";
  }
  if (!/^(PASS|FAIL)$/.test(verdict || "")) {
    process.stderr.write("review-record: give the verdict, PASS or FAIL\n");
    return 2;
  }
  try {
    const { tree } = writeReview(cwd, verdict);
    process.stdout.write(`Recorded ${verdict} for tree ${tree.slice(0, 7)}.\n`);
    return 0;
  } catch (e) {
    process.stderr.write(`review-record: ${`${e.stderr || e.message}`.trim()}\n`);
    return 1;
  }
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  process.exitCode = main(process.argv.slice(2));
}
