#!/usr/bin/env node
// Finishes one feature-build task in a single call, so the session running the build doesn't
// spend a dozen tool calls on bookkeeping after every task:
//
//   1. commits the task's code: every change outside the plan folder, message from stdin
//   2. ticks the task in PLAN.md (`- [ ] **T12**` becomes `- [x] **T12**`)
//   3. adds `- **T12** `<sha>` <verified>` to BUILD-LOG.md
//   4. adds `- **DD-MM-YYYY** <text>` to DECISION-LOG.md for each --decision
//   5. commits the plan folder (tick, logs, screenshots) as `docs: Tick T12 in the plan`,
//      with the trailers of the code commit's message
//   6. pushes, with --push
//
// Usage (from the task's worktree):
//   node task-done.mjs --plan <plan folder> --task T12 --verified "<what was verified>" \
//     [--decision "<one line>"]... [--push] [--cwd <dir>] <<'EOF'
//   <commit message for the task's code>
//   EOF
//
// With nothing to commit outside the plan folder, step 1 is skipped and the log line has no
// SHA. Prints one line on success. Exit 0 done, 1 something stopped it (the line says what,
// and what was already committed), 2 bad arguments. Node only, no dependencies.

import { execFileSync } from "node:child_process";
import { readFileSync, writeFileSync, existsSync, appendFileSync, realpathSync } from "node:fs";
import path from "node:path";

function usage(msg) {
  process.stderr.write(`task-done: ${msg}\n`);
  process.exit(2);
}

function parseArgs(argv) {
  const a = { decisions: [], push: false, cwd: process.cwd() };
  for (let i = 0; i < argv.length; i++) {
    const k = argv[i];
    const next = () => {
      if (i + 1 >= argv.length) usage(`${k} needs a value`);
      return argv[++i];
    };
    if (k === "--plan") a.plan = next();
    else if (k === "--task") a.task = next();
    else if (k === "--verified") a.verified = next();
    else if (k === "--decision") a.decisions.push(next());
    else if (k === "--cwd") a.cwd = next();
    else if (k === "--push") a.push = true;
    else usage(`unknown argument ${k}`);
  }
  if (!a.plan) usage("--plan is required");
  if (!a.task) usage("--task is required");
  if (!a.verified) usage("--verified is required");
  return a;
}

const args = parseArgs(process.argv.slice(2));
const done = [];

function stop(msg) {
  const so_far = done.length ? ` Already done: ${done.join(", ")}.` : " Nothing was committed.";
  process.stdout.write(`${args.task}: ${msg}.${so_far}\n`);
  process.exit(1);
}

function git(...cmd) {
  try {
    return execFileSync("git", cmd, { cwd: args.cwd, encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] }).trim();
  } catch (e) {
    const out = `${e.stdout || ""}\n${e.stderr || ""}`.trim().split(/\r?\n/).slice(-6).join(" | ");
    stop(`git ${cmd[0]} failed: ${out}`);
  }
}

function readStdin() {
  try {
    return readFileSync(0, "utf8");
  } catch {
    return "";
  }
}

const message = readStdin().trim();
if (!message) usage("the task's commit message goes on stdin");

const root = git("rev-parse", "--show-toplevel");
let planDir = path.resolve(args.cwd, args.plan);
if (!existsSync(planDir)) usage(`no plan folder at ${args.plan}`);
// Compare real paths: git prints the resolved root (macOS /var is /private/var).
planDir = realpathSync(planDir);
const planRel = path.relative(realpathSync(root), planDir).split(path.sep).join("/");
if (!planRel || planRel.startsWith("..")) usage(`--plan ${args.plan} is not inside the repo`);
const planFile = path.join(planDir, "PLAN.md");
if (!existsSync(planFile)) usage(`no PLAN.md in ${args.plan}`);

// Find the task's unchecked line before touching git.
const plan = readFileSync(planFile, "utf8");
const eol = plan.includes("\r\n") ? "\r\n" : "\n";
const lines = plan.split(/\r?\n/);
const id = args.task.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
const open = new RegExp(`^(\\s*[-*] )\\[ \\]( \\*\\*${id}\\*\\*)`);
const idx = lines.findIndex((l) => open.test(l));
if (idx < 0) {
  const ticked = new RegExp(`^\\s*[-*] \\[[xX]\\] \\*\\*${id}\\*\\*`);
  stop(lines.some((l) => ticked.test(l)) ? "already ticked in PLAN.md" : "no unchecked `**" + args.task + "**` line in PLAN.md");
}

// 1. The task's code: everything outside the plan folder.
git("add", "-A", "--", ":/", `:(exclude,top)${planRel}`);
let sha = "";
const staged = git("diff", "--cached", "--name-only");
if (staged) {
  execOrStop(["commit", "-q", "-F", "-"], message);
  sha = git("rev-parse", "--short", "HEAD");
  done.push(`code ${sha}`);
}

function execOrStop(cmd, input) {
  try {
    execFileSync("git", cmd, { cwd: args.cwd, input, encoding: "utf8", stdio: ["pipe", "pipe", "pipe"] });
  } catch (e) {
    const out = `${e.stdout || ""}\n${e.stderr || ""}`.trim().split(/\r?\n/).slice(-6).join(" | ");
    stop(`git ${cmd[0]} failed: ${out}`);
  }
}

// 2-4. Tick and log.
lines[idx] = lines[idx].replace(open, "$1[x]$2");
writeFileSync(planFile, lines.join(eol));

function appendLine(file, line) {
  const full = path.join(planDir, file);
  let prefix = "";
  if (existsSync(full)) {
    const text = readFileSync(full, "utf8");
    if (text && !text.endsWith("\n")) prefix = eol;
  }
  appendFileSync(full, `${prefix}${line}${eol}`);
}

appendLine("BUILD-LOG.md", `- **${args.task}**${sha ? ` \`${sha}\`` : ""} ${args.verified.trim()}`);
if (args.decisions.length) {
  const d = new Date();
  const date = `${String(d.getDate()).padStart(2, "0")}-${String(d.getMonth() + 1).padStart(2, "0")}-${d.getFullYear()}`;
  for (const text of args.decisions) appendLine("DECISION-LOG.md", `- **${date}** ${text.trim()}`);
}

// 5. The plan folder, with the code commit's trailers (Co-Authored-By and the like).
const paras = message.split(/\r?\n\s*\r?\n/);
const last = paras[paras.length - 1].split(/\r?\n/);
const trailers = paras.length > 1 && last.every((l) => /^[A-Za-z][A-Za-z-]*: \S/.test(l)) ? last : [];
const docsMessage = [`docs: Tick ${args.task} in the plan`, ...(trailers.length ? ["", ...trailers] : [])].join("\n");
git("add", "-A", "--", `:(top)${planRel}`);
execOrStop(["commit", "-q", "-F", "-"], docsMessage);
const docsSha = git("rev-parse", "--short", "HEAD");
done.push(`plan ${docsSha}`);

// 6. Push.
if (args.push) {
  git("push", "-q");
  done.push("pushed");
}

process.stdout.write(`${args.task}: ${done.join(", ")}.\n`);
