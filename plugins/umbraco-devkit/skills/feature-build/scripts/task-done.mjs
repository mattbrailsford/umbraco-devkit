#!/usr/bin/env node
// Finishes one built task in a single call, so the session running the build doesn't spend a
// dozen tool calls on bookkeeping after every task. Two shapes of plan:
//
// A plan folder (feature-build), with --plan <folder> --task T12:
//   1. commits the task's code: every change outside the plan folder, message from stdin
//   2. ticks the task in PLAN.md (`- [ ] **T12**` becomes `- [x] **T12**`)
//   3. adds `- **T12** `<sha>` <verified>` to BUILD-LOG.md
//   4. adds `- **DD-MM-YYYY** <text>` to DECISION-LOG.md for each --decision
//   5. commits the plan folder (tick, logs, screenshots) as `docs: Tick T12 in the plan`
//
// One plan file (change-build's change file, major-upgrade's upgrade file), with
// --file <file.md> --task 3 (the task's place in the file's `## Tasks` checklist):
//   1. commits the task's code: every change outside the file and its `<name>-screens/`
//      folder next to it
//   2. ticks the third checkbox under `## Tasks`
//   3. adds `- Task 3: `<sha>`. <verified>` at the end of `## Log`
//   4. adds `- DD-MM-YYYY: <text>` at the end of `## Decisions` for each --decision
//   5. commits the file and its screens folder as `docs: Tick task 3 in <file name>`
//
// Both commit step 5 with the trailers of the code commit's message, then push with --push.
//
// Before step 1 it checks the gate, and commits nothing when either part fails:
//   - The reviewer passed this exact code: review-record.mjs holds a PASS, and nothing outside
//     the plan changed since. --unreviewed "<reason>" commits anyway and logs the reason.
//   - The pre-review checks (checks/run.mjs) find nothing. --kept "<check> in <path>: <reason>"
//     (or "<check>: <reason>" for a finding with no path) accepts one finding the reviewer
//     agreed to, and logs it. Checks that can't run are logged, not a stop.
// A task with nothing to commit outside the plan has no code to gate, so both are skipped.
//
// Usage (from the task's worktree):
//   node task-done.mjs (--plan <folder> | --file <file.md>) --task <id> \
//     --verified "<what was verified>" [--decision "<one line>"]... [--kept "<check> in <path>: <reason>"]... \
//     [--unreviewed "<reason>"] [--push] [--cwd <dir>] <<'EOF'
//   <commit message for the task's code>
//   EOF
//
// With nothing to commit outside the plan, step 1 is skipped and the log line has no SHA.
// Prints one line on success. Exit 0 done, 1 something stopped it (the line says what, and
// what was already committed), 2 bad arguments. Node only, no dependencies.

import { execFileSync } from "node:child_process";
import { readFileSync, writeFileSync, existsSync, appendFileSync, realpathSync } from "node:fs";
import path from "node:path";
import { reviewProblem } from "./review-record.mjs";

function usage(msg) {
  process.stderr.write(`task-done: ${msg}\n`);
  process.exit(2);
}

function parseKept(text) {
  const m = /^([\w-]+)(?: in (.+?))?: (.*\S)\s*$/s.exec(text);
  if (!m) usage('--kept is "<check> in <path>: <reason>"');
  return { check: m[1], path: m[2], reason: m[3] };
}

function parseArgs(argv) {
  const a = { decisions: [], kept: [], push: false, cwd: process.cwd() };
  for (let i = 0; i < argv.length; i++) {
    const k = argv[i];
    const next = () => {
      if (i + 1 >= argv.length) usage(`${k} needs a value`);
      return argv[++i];
    };
    if (k === "--plan") a.plan = next();
    else if (k === "--file") a.file = next();
    else if (k === "--task") a.task = next();
    else if (k === "--verified") a.verified = next();
    else if (k === "--decision") a.decisions.push(next());
    else if (k === "--kept") a.kept.push(parseKept(next()));
    else if (k === "--unreviewed") a.unreviewed = next().trim() || usage("--unreviewed needs a reason");
    else if (k === "--cwd") a.cwd = next();
    else if (k === "--push") a.push = true;
    else usage(`unknown argument ${k}`);
  }
  if (!a.plan === !a.file) usage("give one of --plan or --file");
  if (!a.task) usage("--task is required");
  if (a.file && !/^[1-9]\d*$/.test(a.task)) usage("with --file, --task is the task's number in the Tasks list");
  if (!a.verified) usage("--verified is required");
  return a;
}

const args = parseArgs(process.argv.slice(2));
const label = args.file ? `Task ${args.task}` : args.task;
const done = [];

function stop(msg) {
  const soFar = done.length ? ` Already done: ${done.join(", ")}.` : " Nothing was committed.";
  process.stdout.write(`${label}: ${msg}.${soFar}\n`);
  process.exit(1);
}

function gitError(cmd, e) {
  const out = `${e.stdout || ""}\n${e.stderr || ""}`.trim().split(/\r?\n/).slice(-6).join(" | ");
  stop(`git ${cmd[0]} failed: ${out}`);
}

function git(...cmd) {
  try {
    return execFileSync("git", cmd, { cwd: args.cwd, encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] }).trim();
  } catch (e) {
    gitError(cmd, e);
  }
}

function commit(message) {
  const cmd = ["commit", "-q", "-F", "-"];
  try {
    execFileSync("git", cmd, { cwd: args.cwd, input: message, encoding: "utf8", stdio: ["pipe", "pipe", "pipe"] });
  } catch (e) {
    gitError(cmd, e);
  }
  return git("rev-parse", "--short", "HEAD");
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

// Resolve the plan's paths. Compare real paths: git prints the resolved root (macOS /var is
// /private/var), and the native call expands Windows short names (RUNNER~1).
const root = realpathSync.native(git("rev-parse", "--show-toplevel"));
const given = path.resolve(args.cwd, args.plan || args.file);
if (!existsSync(given)) usage(`nothing at ${args.plan || args.file}`);
const target = realpathSync.native(given);
const rel = (p) => path.relative(root, p).split(path.sep).join("/");
if (!rel(target) || rel(target).startsWith("..")) usage(`${args.plan || args.file} is not inside the repo`);

let checklist, owned, docsTitle;
if (args.plan) {
  checklist = path.join(target, "PLAN.md");
  if (!existsSync(checklist)) usage(`no PLAN.md in ${args.plan}`);
  owned = [rel(target)];
  docsTitle = `docs: Tick ${args.task} in the plan`;
} else {
  checklist = target;
  const screens = target.replace(/\.md$/i, "") + "-screens";
  owned = [rel(target), rel(screens)];
  docsTitle = `docs: Tick task ${args.task} in ${path.basename(target)}`;
}

const text = readFileSync(checklist, "utf8");
const eol = text.includes("\r\n") ? "\r\n" : "\n";
const lines = text.split(/\r?\n/);
const box = /^(\s*[-*] )\[( |x|X)\]/;

// The section a heading opens: [index of the heading, index after its last line].
function section(name) {
  const start = lines.findIndex((l) => new RegExp(`^##\\s+${name}\\s*$`, "i").test(l));
  if (start < 0) return null;
  let end = lines.findIndex((l, i) => i > start && /^#{1,2}\s/.test(l));
  if (end < 0) end = lines.length;
  return [start, end];
}

// Find the task's unchecked line before touching git.
let idx;
const where = args.file ? path.basename(checklist) : "PLAN.md";
if (args.plan) {
  const id = args.task.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  const own = new RegExp(`^\\s*[-*] \\[( |x|X)\\] \\*\\*${id}\\*\\*`);
  idx = lines.findIndex((l) => own.test(l));
  if (idx < 0) stop(`no \`**${args.task}**\` task in ${where}`);
} else {
  const tasks = section("Tasks");
  if (!tasks) stop(`no \`## Tasks\` section in ${where}`);
  const boxes = [];
  for (let i = tasks[0] + 1; i < tasks[1]; i++) if (box.test(lines[i])) boxes.push(i);
  idx = boxes[Number(args.task) - 1];
  if (idx === undefined) stop(`${where} has ${boxes.length} tasks, not ${args.task}`);
}
if (lines[idx].match(box)[2] !== " ") stop(`already ticked in ${where}`);

// The gate: this code passed review, and the pre-review checks are clean.
const outsidePlan = [":/", ...owned.map((p) => `:(exclude,top)${p}`)];
const notes = [];
if (git("status", "--porcelain", "--", ...outsidePlan)) {
  if (args.unreviewed) notes.push(`Committed without a review: ${args.unreviewed}`);
  else {
    const problem = reviewProblem(root, owned);
    if (problem) stop(`${problem}. Send it to the reviewer, which records its verdict. Only if the user said to skip the review, pass --unreviewed "<reason>"`);
  }
  await gateChecks();
}

async function gateChecks() {
  let checks, findings;
  try {
    checks = await import("../../../checks/run.mjs");
    findings = await checks.runChecks({ cwd: root });
  } catch (e) {
    notes.push(`Pre-review checks couldn't run: ${String(e.message).split(/\r?\n/)[0]}`);
    return;
  }
  const inPlan = (p) => p && owned.some((o) => p === o || p.startsWith(`${o}/`));
  const open = [];
  for (const f of findings) {
    // Step 1 adds new files itself, so one git doesn't track yet is no problem here.
    if (f.check === "untracked" || inPlan(f.path)) continue;
    const kept = args.kept.find((k) => k.check === f.check && k.path === f.path);
    if (!kept) open.push(checks.format(f));
    else if (!kept.logged) {
      kept.logged = true;
      notes.push(`Kept ${kept.check}${kept.path ? ` in ${kept.path}` : ""}: ${kept.reason}`);
    }
  }
  if (open.length) stop(`the pre-review checks found ${open.length}: ${open.join(" | ")}. Fix them, or pass --kept for one the reviewer accepted`);
}
const verified = [args.verified.trim(), ...notes].join(" · ");

// 1. The task's code: everything outside the plan.
git("add", "-A", "--", ...outsidePlan);
let sha = "";
if (git("diff", "--cached", "--name-only")) {
  sha = commit(message);
  done.push(`code ${sha}`);
}

// 2-4. Tick and log.
lines[idx] = lines[idx].replace(box, "$1[x]");
const d = new Date();
const date = `${String(d.getDate()).padStart(2, "0")}-${String(d.getMonth() + 1).padStart(2, "0")}-${d.getFullYear()}`;

function appendLine(file, line) {
  const full = path.join(target, file);
  let prefix = "";
  if (existsSync(full)) {
    const existing = readFileSync(full, "utf8");
    if (existing && !existing.endsWith("\n")) prefix = eol;
  }
  appendFileSync(full, `${prefix}${line}${eol}`);
}

// Add lines at the end of a section, after its last non-blank line; add the section at the
// end of the file if it's missing.
function addToSection(name, newLines) {
  let s = section(name);
  if (!s) {
    while (lines.length && lines[lines.length - 1] === "") lines.pop();
    lines.push("", `## ${name}`);
    s = [lines.length - 1, lines.length];
  }
  let at = s[1];
  while (at - 1 > s[0] && lines[at - 1].trim() === "") at--;
  // A list needs a blank line after a heading or a paragraph, or Markdown runs them together.
  const gap = /^\s*[-*] /.test(lines[at - 1]) ? [] : [""];
  lines.splice(at, 0, ...gap, ...newLines);
}

if (args.plan) {
  writeFileSync(checklist, lines.join(eol));
  appendLine("BUILD-LOG.md", `- **${args.task}**${sha ? ` \`${sha}\`` : ""} ${verified}`);
  for (const t of args.decisions) appendLine("DECISION-LOG.md", `- **${date}** ${t.trim()}`);
} else {
  if (args.decisions.length) addToSection("Decisions", args.decisions.map((t) => `- ${date}: ${t.trim()}`));
  addToSection("Log", [`- Task ${args.task}:${sha ? ` \`${sha}\`.` : ""} ${verified}`]);
  while (lines.length && lines[lines.length - 1] === "") lines.pop();
  writeFileSync(checklist, lines.join(eol) + eol);
}

// 5. The plan, with the code commit's trailers (Co-Authored-By and the like).
const paras = message.split(/\r?\n\s*\r?\n/);
const last = paras[paras.length - 1].split(/\r?\n/);
const trailers = paras.length > 1 && last.every((l) => /^[A-Za-z][A-Za-z-]*: \S/.test(l)) ? last : [];
git("add", "-A", "--", ...owned.filter((p) => existsSync(path.join(root, p))).map((p) => `:(top)${p}`));
const docsSha = commit([docsTitle, ...(trailers.length ? ["", ...trailers] : [])].join("\n"));
done.push(`plan ${docsSha}`);

// 6. Push.
if (args.push) {
  git("push", "-q");
  done.push("pushed");
}

process.stdout.write(`${label}: ${done.join(", ")}.\n`);
