#!/usr/bin/env node
// Keeps an issue's state label in step with the pull requests that fix it, the one part of
// the label lifecycle that needs no judgment. Read by skills during a session, and run by the
// `issue-state` GitHub Action the moment a PR merges, so a merge on github.com is handled then,
// not on the next session.
//
// Commands:
//   check [<issue>...] [--all] [--json]   what each issue's state label should be, and why
//   fix <issue>...                        apply what check says (labels, close). Run only on a yes
//   sync-pr <pr>                          fix every issue a merged PR closes (the Action runs this)
//   board [--json]                        open issues counted per state, for issue-backlog
//   sync-release <tag>                    comment on each closed issue a release fixed (never changes a
//                                         label or state). <tag> must match CLAUDE.md's `Release tags`
//
// <issue> is N, #N, owner/repo#N or an issue link. <pr> is owner/repo#N, N (this repo) or a link.
// Options: --repo owner/repo (the tracker, and for sync-release the repo the tags live in;
//          default: `## Issue tracker`'s Location in CLAUDE.md),
//          --claude-md <path> (default ./CLAUDE.md), --hold <label>, --dry-run (print, don't write).
//
// Rules (issue-labels' "Label lifecycle"; this is the one copy in code):
//   - Only PRs linked to close the issue count; a PR closed without merging is ignored.
//   - No linked PR: no opinion. Triage and investigation states are judgment, not this script's.
//   - Any linked PR open, or merged with the hold label: `in-progress`.
//   - Every linked PR merged, none held: close as completed, no state label.
//   - A closed issue carries no state label.
// Label names come from CLAUDE.md's `## Issue tracker` (`State labels`, `Hold label`), never
// typed here beyond the documented defaults.
//
// Exit 0 done (check: also when labels are out of step), 1 couldn't answer, 2 bad usage.
// Node only, no dependencies; reads and writes GitHub through `gh` (GH_TOKEN works, as for gh).

import { execFileSync } from "node:child_process";
import { readFileSync, existsSync } from "node:fs";

const STATES = ["needs-investigation", "needs-info", "needs-decision", "blocked", "ready", "in-progress"];

function usage(msg) {
  process.stderr.write(`issue-labels: ${msg}\n`);
  process.exit(2);
}
function fail(msg) {
  process.stderr.write(`issue-labels: ${msg}\n`);
  process.exit(1);
}

// ---------- config ----------

export function readConfig(text) {
  const section = (text.match(/^## Issue tracker\s*\n([\s\S]*?)(?=^## |(?![\s\S]))/m) || [])[1] || "";
  const line = (key) => {
    const m = section.match(new RegExp(`^-\\s*${key}:\\s*(.*)$`, "mi"));
    return m ? m[1].replace(/<!--.*?-->/g, "").trim() : null;
  };
  const location = line("Location") || "";
  const repoMatch = location.match(/([A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+)/);
  const labels = Object.fromEntries(STATES.map((s) => [s, `state/${s}`]));
  const mapping = line("State labels");
  if (mapping && !/^default\b/i.test(mapping)) {
    for (const pair of mapping.split(/[,;]/)) {
      const m = pair.match(/`?([\w-]+?)`?\s*(?:→|->)\s*`?([^`\s,;]+)`?/);
      if (!m) continue;
      const key = m[1].replace(/^state\//, "");
      if (STATES.includes(key)) labels[key] = m[2];
    }
  }
  let hold = line("Hold label");
  hold = hold ? hold.replace(/`/g, "").trim() : null;
  if (!hold || /^none\b/i.test(hold)) hold = null;
  let releaseTags = null;
  const rt = (line("Release tags") || "").match(/^`?([^`,]+?)`?\s*,\s*(after|before)\s+deploy\b/i);
  if (rt) releaseTags = { pattern: rt[1].trim(), when: rt[2].toLowerCase() };
  const releaseTagsNone = /^`?none\b/i.test(line("Release tags") || "");
  return { repo: repoMatch ? repoMatch[1] : null, labels, hold, releaseTags, releaseTagsNone };
}

// ---------- release tags ----------

const VERSION_RE = "(\\d+\\.\\d+\\.\\d+(?:[-+][0-9A-Za-z.-]+)*)";

// `v{version}` -> a regex; every other character is literal. Returns the version, or null.
export function tagVersion(pattern, tag) {
  const re = pattern.split("{version}").map((p) => p.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join(VERSION_RE);
  const m = tag.match(new RegExp(`^${re}$`));
  return m ? m[1] : null;
}

// Compares two versions: numbers first, then a prerelease sorts below its release.
export function compareVersions(a, b) {
  const split = (v) => {
    const [core, ...pre] = v.split(/[-+]/);
    return { nums: core.split(".").map(Number), pre: v.includes("-") ? pre[0] : "" };
  };
  const x = split(a), y = split(b);
  for (let i = 0; i < 3; i++) if (x.nums[i] !== y.nums[i]) return x.nums[i] - y.nums[i];
  if (x.pre === y.pre) return 0;
  if (!x.pre) return 1;
  if (!y.pre) return -1;
  const xp = x.pre.split("."), yp = y.pre.split(".");
  for (let i = 0; i < Math.max(xp.length, yp.length); i++) {
    if (xp[i] === undefined) return -1;
    if (yp[i] === undefined) return 1;
    if (xp[i] === yp[i]) continue;
    const xn = /^\d+$/.test(xp[i]), yn = /^\d+$/.test(yp[i]);
    if (xn && yn) return Number(xp[i]) - Number(yp[i]);
    if (xn !== yn) return xn ? -1 : 1;
    return xp[i] < yp[i] ? -1 : 1;
  }
  return 0;
}

// The highest tag matching the pattern on the same major version, strictly below `version`.
// A final release skips prerelease tags, so issues fixed before an RC still get its comment.
export function previousTag(pattern, tags, version) {
  const major = version.split(".")[0];
  const final = !version.includes("-");
  let best = null;
  for (const t of tags) {
    const v = tagVersion(pattern, t);
    if (!v || v.split(".")[0] !== major || compareVersions(v, version) >= 0) continue;
    if (final && v.includes("-")) continue;
    if (!best || compareVersions(v, best.v) > 0) best = { tag: t, v };
  }
  return best ? best.tag : null;
}

export function releasedComment(when, version) {
  return `${when === "before" ? "Releasing" : "Released"} in ${version}.\n\n<!-- released: ${version} -->`;
}

// ---------- the rule ----------

// issue: { state: "OPEN"|"CLOSED", labels: [names], prs: [{ ref, state: "OPEN"|"CLOSED"|"MERGED", labels: [names] }] }
// returns { label: name|null|undefined, close: bool, why } — label undefined means "no opinion".
export function expected(issue, cfg) {
  const stateLabels = new Set(Object.values(cfg.labels));
  const current = issue.labels.filter((l) => stateLabels.has(l));
  if (issue.state !== "OPEN") {
    return { label: null, close: false, current, why: "closed" };
  }
  const prs = issue.prs.filter((p) => p.state !== "CLOSED");
  if (prs.length === 0) return { label: undefined, close: false, current, why: "no linked PR" };
  const open = prs.filter((p) => p.state === "OPEN");
  if (open.length) {
    return { label: cfg.labels["in-progress"], close: false, current, why: `PR ${open.map((p) => p.ref).join(", ")} open` };
  }
  const held = cfg.hold ? prs.filter((p) => p.labels.includes(cfg.hold)) : [];
  if (held.length) {
    return { label: cfg.labels["in-progress"], close: false, current, why: `PR ${held.map((p) => p.ref).join(", ")} merged but held (${cfg.hold})` };
  }
  return { label: null, close: true, current, why: `PR ${prs.map((p) => p.ref).join(", ")} merged, ready to ship` };
}

export function changes(issue, exp) {
  if (exp.label === undefined) return null;
  const remove = exp.current.filter((l) => l !== exp.label);
  const add = exp.label && !exp.current.includes(exp.label) ? [exp.label] : [];
  if (!remove.length && !add.length && !exp.close) return null;
  return { add, remove, close: exp.close };
}

// ---------- GitHub ----------

// Tests swap gh for a stand-in: ISSUE_LABELS_GH is a JSON array, the command and its first args.
const [GH, ...GH_PRE] = process.env.ISSUE_LABELS_GH ? JSON.parse(process.env.ISSUE_LABELS_GH) : ["gh"];
function gh(args, input) {
  try {
    return execFileSync(GH, [...GH_PRE, ...args], { encoding: "utf8", input, stdio: ["pipe", "pipe", "pipe"] });
  } catch (e) {
    fail(`gh ${args.slice(0, 2).join(" ")} failed: ${(e.stderr || e.message || "").toString().trim().split("\n")[0]}`);
  }
}
function graphql(query, vars) {
  const args = ["api", "graphql", "-f", `query=${query}`];
  for (const [k, v] of Object.entries(vars)) args.push(typeof v === "number" ? "-F" : "-f", `${k}=${v}`);
  return JSON.parse(gh(args)).data;
}

const ISSUE_Q = `query($owner:String!,$name:String!,$n:Int!){repository(owner:$owner,name:$name){issue(number:$n){
 number state labels(first:50){nodes{name}}
 closedByPullRequestsReferences(first:25,includeClosedPrs:true){nodes{number state repository{nameWithOwner} labels(first:30){nodes{name}}}}}}}`;

function fetchIssue(repo, n) {
  const [owner, name] = repo.split("/");
  const issue = graphql(ISSUE_Q, { owner, name, n })?.repository?.issue;
  if (!issue) fail(`${repo}#${n} not found, or it's a pull request`);
  return {
    ref: `${repo}#${n}`,
    repo,
    number: n,
    state: issue.state,
    labels: issue.labels.nodes.map((l) => l.name),
    prs: issue.closedByPullRequestsReferences.nodes.map((p) => ({
      ref: `${p.repository.nameWithOwner}#${p.number}`,
      state: p.state,
      labels: p.labels.nodes.map((l) => l.name),
    })),
  };
}

const PR_Q = `query($owner:String!,$name:String!,$n:Int!){repository(owner:$owner,name:$name){pullRequest(number:$n){
 number state closingIssuesReferences(first:25){nodes{number repository{nameWithOwner}}}}}}`;

const COMMENTS_Q = `query($owner:String!,$name:String!,$n:Int!){repository(owner:$owner,name:$name){issue(number:$n){
 state comments(last:100){nodes{body}}}}}`;

function parseRef(s, defaultRepo) {
  const url = s.match(/github\.com\/([^/]+\/[^/]+)\/(?:issues|pull)\/(\d+)/);
  if (url) return { repo: url[1], n: Number(url[2]) };
  const full = s.match(/^([^#\s]+\/[^#\s]+)#(\d+)$/);
  if (full) return { repo: full[1], n: Number(full[2]) };
  const bare = s.match(/^#?(\d+)$/);
  if (bare && defaultRepo) return { repo: defaultRepo, n: Number(bare[1]) };
  usage(`can't read "${s}" as an issue or PR`);
}

// ---------- commands ----------

function describe(issue, exp, ch) {
  if (exp.label === undefined) return `${issue.ref}: no linked PR, nothing to check`;
  if (!ch) return `${issue.ref}: ok (${exp.why})`;
  const parts = [];
  if (ch.remove.length) parts.push(`remove ${ch.remove.join(", ")}`);
  if (ch.add.length) parts.push(`add ${ch.add.join(", ")}`);
  if (ch.close) parts.push("close as completed");
  return `${issue.ref}: out of step (${exp.why}): ${parts.join(", ")}`;
}

function apply(issue, ch, dryRun) {
  const args = ["issue", "edit", String(issue.number), "-R", issue.repo];
  for (const l of ch.add) args.push("--add-label", l);
  for (const l of ch.remove) args.push("--remove-label", l);
  const calls = [];
  if (ch.add.length || ch.remove.length) calls.push(args);
  if (ch.close) calls.push(["issue", "close", String(issue.number), "-R", issue.repo, "--reason", "completed"]);
  for (const c of calls) {
    if (dryRun) process.stdout.write(`would run: gh ${c.join(" ")}\n`);
    else gh(c);
  }
}

function openIssues(repo) {
  const out = gh(["issue", "list", "-R", repo, "--state", "open", "--limit", "1000", "--json", "number"]);
  return JSON.parse(out).map((i) => i.number);
}

// The PRs merged between two tags: the compare's commits, then each commit's merged PRs.
function releasePrs(repo, prev, tag) {
  const shas = gh(["api", `repos/${repo}/compare/${prev}...${tag}?per_page=100`, "--paginate", "--jq", ".commits[].sha"])
    .split("\n").filter(Boolean);
  const prs = new Set();
  for (const sha of shas) {
    const out = gh(["api", `repos/${repo}/commits/${sha}/pulls`, "--jq", ".[] | select(.merged_at != null) | .number"]);
    for (const n of out.split("\n").filter(Boolean)) prs.add(Number(n));
  }
  return [...prs];
}

function syncRelease(cfg, repo, tag, dryRun) {
  const say = (m) => process.stdout.write(m + "\n");
  if (cfg.releaseTagsNone) return say("Release tags is none; nothing to do");
  if (!cfg.releaseTags) return say("No `Release tags` line in CLAUDE.md's `## Issue tracker`; nothing to do");
  const { pattern, when } = cfg.releaseTags;
  const version = tagVersion(pattern, tag);
  if (!version) return say(`Tag ${tag} doesn't match the Release tags pattern ${pattern}; nothing to do`);
  if (!repo) fail("no repo: pass --repo or add `## Issue tracker` to CLAUDE.md");
  const tags = gh(["api", `repos/${repo}/tags?per_page=100`, "--paginate", "--jq", ".[].name"]).split("\n").filter(Boolean);
  const prev = previousTag(pattern, tags, version);
  if (!prev) return say(`No earlier release tag on the ${version.split(".")[0]}.x line; nothing to do`);

  const issues = new Map();
  for (const n of releasePrs(repo, prev, tag)) {
    const p = graphql(PR_Q, { owner: repo.split("/")[0], name: repo.split("/")[1], n })?.repository?.pullRequest;
    for (const i of p?.closingIssuesReferences.nodes ?? []) {
      issues.set(`${i.repository.nameWithOwner}#${i.number}`, { repo: i.repository.nameWithOwner, n: i.number });
    }
  }
  say(`${tag}: ${issues.size} issue(s) fixed since ${prev}`);
  const body = releasedComment(when, version);
  const marker = `<!-- released: ${version} -->`;
  for (const [ref, { repo: r, n }] of issues) {
    const issue = graphql(COMMENTS_Q, { owner: r.split("/")[0], name: r.split("/")[1], n })?.repository?.issue;
    if (!issue) say(`${ref}: not found, skipped`);
    else if (issue.state === "OPEN") say(`${ref}: still open, skipped`);
    else if (issue.comments.nodes.some((c) => c.body.includes(marker))) say(`${ref}: already told, skipped`);
    else if (dryRun) say(`would post to ${ref}: ${body.split("\n")[0]}`);
    else {
      gh(["issue", "comment", String(n), "-R", r, "--body-file", "-"], body);
      say(`${ref}: posted "${body.split("\n")[0]}"`);
    }
  }
}

function board(cfg, repo, json) {
  const L = cfg.labels;
  const count = (q) =>
    JSON.parse(gh(["api", "-X", "GET", "search/issues", "-f", `q=repo:${repo} is:issue is:open ${q}`, "-f", "per_page=1"])).total_count;
  const lab = (l) => `label:"${l}"`;
  const rows = {
    "To triage": count(Object.values(L).map((l) => `-${lab(l)}`).join(" ")),
    "Needs decision": count(lab(L["needs-decision"])),
    "Needs investigation": count(lab(L["needs-investigation"])),
    Waiting: count(`label:"${L["needs-info"]}","${L.blocked}"`),
    Ready: count(lab(L.ready)),
    "In progress": count(lab(L["in-progress"])),
  };
  if (json) process.stdout.write(JSON.stringify({ repo, rows }) + "\n");
  else for (const [k, v] of Object.entries(rows)) process.stdout.write(`${k}: ${v}\n`);
}

function main(argv) {
  const opts = { json: false, all: false, dryRun: false, repo: null, claudeMd: "CLAUDE.md", hold: undefined };
  const rest = [];
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === "--json") opts.json = true;
    else if (a === "--all") opts.all = true;
    else if (a === "--dry-run") opts.dryRun = true;
    else if (a === "--repo") opts.repo = argv[++i];
    else if (a === "--claude-md") opts.claudeMd = argv[++i];
    else if (a === "--hold") opts.hold = argv[++i];
    else if (a.startsWith("--")) usage(`unknown option ${a}`);
    else rest.push(a);
  }
  const [cmd, ...args] = rest;
  if (!cmd) usage("give a command: check, fix, sync-pr, sync-release or board");
  const cfg = existsSync(opts.claudeMd) ? readConfig(readFileSync(opts.claudeMd, "utf8")) : readConfig("");
  if (opts.hold !== undefined) cfg.hold = opts.hold && opts.hold !== "none" ? opts.hold : null;
  const repo = opts.repo || cfg.repo;

  if (cmd === "board") {
    if (!repo) fail("no tracker repo: pass --repo or add `## Issue tracker` to CLAUDE.md");
    return board(cfg, repo, opts.json);
  }

  if (cmd === "sync-release") {
    if (args.length !== 1) usage("sync-release takes one tag");
    return syncRelease(cfg, repo, args[0], opts.dryRun);
  }

  let refs;
  if (cmd === "sync-pr") {
    if (args.length !== 1) usage("sync-pr takes one PR");
    const pr = parseRef(args[0], repo);
    const [owner, name] = pr.repo.split("/");
    const p = graphql(PR_Q, { owner, name, n: pr.n })?.repository?.pullRequest;
    if (!p) fail(`${pr.repo}#${pr.n} not found`);
    if (p.state !== "MERGED") {
      process.stdout.write(`${pr.repo}#${pr.n} isn't merged; nothing to do\n`);
      return;
    }
    refs = p.closingIssuesReferences.nodes.map((i) => ({ repo: i.repository.nameWithOwner, n: i.number }));
    if (!refs.length) {
      process.stdout.write(`${pr.repo}#${pr.n} closes no issue; nothing to do\n`);
      return;
    }
  } else if (cmd === "check" || cmd === "fix") {
    if (opts.all) {
      if (!repo) fail("no tracker repo: pass --repo or add `## Issue tracker` to CLAUDE.md");
      refs = openIssues(repo).map((n) => ({ repo, n }));
    } else {
      if (!args.length) usage(`${cmd} needs at least one issue, or --all`);
      refs = args.map((a) => parseRef(a, repo));
    }
  } else usage(`unknown command ${cmd}`);

  const results = [];
  for (const r of refs) {
    const issue = fetchIssue(r.repo, r.n);
    const exp = expected(issue, cfg);
    const ch = changes(issue, exp);
    results.push({ issue: issue.ref, state: issue.state, current: exp.current, expected: exp.label === undefined ? "no opinion" : exp.label, close: exp.close, why: exp.why, change: ch });
    if (cmd !== "check" && ch) apply(issue, ch, opts.dryRun);
    if (!opts.json) {
      const line = describe(issue, exp, ch);
      process.stdout.write((cmd !== "check" && ch ? line.replace("out of step", opts.dryRun ? "would fix" : "fixed") : line) + "\n");
    }
  }
  if (opts.json) process.stdout.write(JSON.stringify(results) + "\n");
}

if (process.argv[1]?.endsWith("issue-labels.mjs")) {
  main(process.argv.slice(2));
}
