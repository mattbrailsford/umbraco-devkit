#!/usr/bin/env node
// Marks a PR ready and, only when asked, merges it once its checks pass, in one fixed order so
// the run can't skip a step:
//   1. `gh pr ready <n>`, if the PR is still a draft
//   2. with --merge: `gh pr checks <n> --watch`, which waits for the checks to finish
//   3. only if the checks passed (exit 0): `gh pr merge <n> --<method>`. Never --admin.
//
// Usage (from the PR's checkout):
//   node ready-merge.mjs <pr number> [--merge <squash|merge|rebase>] [--no-ready] [--gh <path>] [--cwd <dir>]
//
// --gh is the gh command to run (default `gh`); READY_MERGE_GH, a JSON array such as
// ["python3","fake_gh.py"], replaces it with a command plus arguments. Without --merge, the PR
// is only marked ready. --no-ready stops on a draft instead of readying it, changing nothing.
// Prints one line. Exit 0 done, 1 something stopped it (the line says what, and what was
// already done), 2 bad arguments. Node only, no dependencies.

import { spawnSync } from "node:child_process";

function usage(msg) {
  process.stderr.write(`ready-merge: ${msg}\n`);
  process.exit(2);
}

function parseArgs(argv) {
  const a = { gh: "gh", noReady: false, cwd: process.cwd() };
  for (let i = 0; i < argv.length; i++) {
    const k = argv[i];
    const next = () => {
      if (i + 1 >= argv.length) usage(`${k} needs a value`);
      return argv[++i];
    };
    if (k === "--merge") a.method = next();
    else if (k === "--gh") a.gh = next();
    else if (k === "--no-ready") a.noReady = true;
    else if (k === "--cwd") a.cwd = next();
    else if (k.startsWith("--")) usage(`unknown argument ${k}`);
    else if (a.pr === undefined) a.pr = k;
    else usage(`unexpected argument ${k}`);
  }
  if (!a.pr || !/^[1-9]\d*$/.test(a.pr)) usage("give the PR number");
  if (a.method !== undefined && !["squash", "merge", "rebase"].includes(a.method)) {
    usage("--merge takes squash, merge or rebase");
  }
  if (process.env.READY_MERGE_GH) {
    try {
      a.ghCmd = JSON.parse(process.env.READY_MERGE_GH);
    } catch {
      usage("READY_MERGE_GH must be a JSON array");
    }
    if (!Array.isArray(a.ghCmd) || !a.ghCmd.length) usage("READY_MERGE_GH must be a JSON array");
  } else {
    a.ghCmd = [a.gh];
  }
  return a;
}

const args = parseArgs(process.argv.slice(2));
const label = `PR #${args.pr}`;
const done = [];

function stop(msg) {
  const soFar = done.length ? ` Already done: ${done.join(", ")}.` : " Nothing was changed.";
  process.stdout.write(`${label}: ${msg}.${soFar}\n`);
  process.exit(1);
}

function gh(...cmd) {
  const r = spawnSync(args.ghCmd[0], [...args.ghCmd.slice(1), ...cmd], { cwd: args.cwd, encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] });
  if (r.error) stop(`could not run ${args.ghCmd[0]}: ${r.error.message}`);
  return r;
}

function tail(r) {
  return `${r.stdout || ""}\n${r.stderr || ""}`.trim().split(/\r?\n/).slice(-4).join(" | ");
}

// 1. Ready, if it's a draft.
const view = gh("pr", "view", args.pr, "--json", "isDraft");
if (view.status !== 0) stop(`gh pr view failed: ${tail(view)}`);
let isDraft;
try {
  isDraft = JSON.parse(view.stdout).isDraft;
} catch {
  stop("gh pr view gave no readable answer");
}
if (isDraft && args.noReady) stop("it is still a draft, so it was not touched");
if (isDraft) {
  const ready = gh("pr", "ready", args.pr);
  if (ready.status !== 0) stop(`gh pr ready failed: ${tail(ready)}`);
  done.push("marked ready");
}

if (!args.method) {
  process.stdout.write(`${label}: ${done.length ? done.join(", ") : "already ready"}. Not merged.\n`);
  process.exit(0);
}

// 2. Wait for the checks.
const checks = gh("pr", "checks", args.pr, "--watch");
if (checks.status !== 0 && /no checks reported/i.test(`${checks.stdout}${checks.stderr}`)) {
  stop("no checks reported, so it was not merged");
}
if (checks.status !== 0) stop(`checks did not pass, so it was not merged (${tail(checks)})`);
done.push("checks passed");

// 3. Merge.
const merge = gh("pr", "merge", args.pr, `--${args.method}`);
if (merge.status !== 0) stop(`gh pr merge failed: ${tail(merge)}`);
done.push(`merged (${args.method})`);

process.stdout.write(`${label}: ${done.join(", ")}.\n`);
