#!/usr/bin/env node
// Keeps an issue's state label in step with the pull requests that fix it, the one part of
// the label lifecycle that needs no judgment. Read by skills during a session, and run by the
// `issue-sync` GitHub Action the moment a PR merges, so a merge on github.com is handled then,
// not on the next session.
//
// Commands:
//   check [<issue>...] [--all] [--json]   what each issue's state label should be, and why
//   fix <issue>...                        apply what check says (labels, close). Run only on a yes
//   sync-pr <pr>                          fix every issue a merged PR closes (the Action runs this)
//   board [--json]                        open issues counted per state, for issue-backlog
//   sync-release <tag>                    tell each closed issue a release fixed: one Released comment per
//                                         issue, extended as each release ships, plus a release label when
//                                         CLAUDE.md sets `Release labels`. Handles every release tag on
//                                         <tag>'s commit. Never changes a state label or an issue's state.
//                                         <tag> must match CLAUDE.md's `Release tags`
//
// <issue> is N, #N, owner/repo#N or an issue link. <pr> is N or #N (in the tracker repo: --repo, else CLAUDE.md's
// Location), owner/repo#N (a PR in another repo) or a link.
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
// sync-release follows the Work state contract's "Released comment", "Release labels" and
// "Duplicates" (version 1.6): which tag a release is measured from, the single comment and its
// markers, the release label, and when a duplicate comment may be deleted. Every release tag on
// the triggering tag's commit is handled in one run, each measured on its own range. A comment is
// read back after a write and merged if another run changed it; a rerun changes nothing that is
// already there. It adds labels one at a time and never removes one.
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
  const typeLabels = { bug: "bug", enhancement: "enhancement" };
  const typeMapping = line("Type labels");
  if (typeMapping && !/^default\b/i.test(typeMapping)) {
    for (const pair of typeMapping.split(/[,;]/)) {
      const m = pair.match(/`?([\w-]+?)`?\s*(?:→|->)\s*`?([^`\s,;]+)`?/);
      if (m && m[1] in typeLabels) typeLabels[m[1]] = m[2];
    }
  }
  let hold = line("Hold label");
  hold = hold ? hold.replace(/`/g, "").trim() : null;
  if (!hold || /^none\b/i.test(hold)) hold = null;
  let releaseTags = null;
  const rt = (line("Release tags") || "").match(/^`?([^`,]+?)`?\s*,\s*(after|before)\s+deploy\b/i);
  if (rt) releaseTags = { pattern: rt[1].trim(), when: rt[2].toLowerCase() };
  const releaseTagsNone = /^`?none\b/i.test(line("Release tags") || "");
  let releaseLabels = (line("Release labels") || "").replace(/`/g, "").trim();
  if (!releaseLabels || /^none\b/i.test(releaseLabels)) releaseLabels = null;
  return { repo: repoMatch ? repoMatch[1] : null, labels, typeLabels, hold, releaseTags, releaseTagsNone, releaseLabels };
}

// ---------- release tags ----------

const PACKAGE_CLASS = /^[A-Za-z0-9._-]+$/;
const SEMVER = /^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?$/;

// Reads a tag with the `Release tags` pattern (`v{version}`, `{package}@{version}`): { pkg, version },
// pkg "" for a tag with no package. null when it doesn't match, or when it splits into a package and
// a version in more than one way.
export function parseTag(pattern, tag) {
  const parts = pattern.split(/(\{package\}|\{version\})/).filter((p) => p !== "");
  const count = (x) => parts.filter((p) => p === x).length;
  if (count("{version}") !== 1 || count("{package}") > 1) return null;
  const found = new Map();
  const walk = (i, pos, pkg, version) => {
    if (i === parts.length) {
      if (pos === tag.length) found.set(`${pkg}\0${version}`, { pkg, version });
      return;
    }
    const part = parts[i];
    if (part.startsWith("{")) {
      const isPkg = part === "{package}";
      for (let end = pos + 1; end <= tag.length; end++) {
        const s = tag.slice(pos, end);
        if ((isPkg ? PACKAGE_CLASS : SEMVER).test(s)) walk(i + 1, end, isPkg ? s : pkg, isPkg ? version : s);
      }
    } else if (tag.startsWith(part, pos)) walk(i + 1, pos + part.length, pkg, version);
  };
  walk(0, 0, "", null);
  return found.size === 1 ? [...found.values()][0] : null;
}

const releaseName = (pkg, version) => (pkg ? `${pkg} ${version}` : version);

// Compares two versions: numbers first, then a prerelease sorts below its release.
export function compareVersions(a, b) {
  const split = (v) => {
    const m = v.match(/^(\d+)\.(\d+)\.(\d+)(?:-(.*))?$/);
    return m ? { nums: m.slice(1, 4).map(Number), pre: m[4] ?? null } : null;
  };
  const x = split(a), y = split(b);
  if (!x || !y) return a < b ? -1 : a > b ? 1 : 0;
  for (let i = 0; i < 3; i++) if (x.nums[i] !== y.nums[i]) return x.nums[i] - y.nums[i];
  if (x.pre === y.pre) return 0;
  if (x.pre === null) return 1;
  if (y.pre === null) return -1;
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

// Orders release names: no package first, then package as case-sensitive text, then version.
export function compareNames(a, b) {
  const split = (n) => (n.includes(" ") ? [n.slice(0, n.indexOf(" ")), n.slice(n.indexOf(" ") + 1)] : ["", n]);
  const [ap, av] = split(a), [bp, bv] = split(b);
  if (ap !== bp) return ap < bp ? -1 : 1;
  return compareVersions(av, bv);
}

// The release a release is measured from: `releases` is every release tag of the repo, as
// { tag, pkg, version }. Stays inside the target's package. A final release takes the highest earlier
// final; only when the package has none does it take the highest earlier tag of any kind. A prerelease
// takes the highest earlier tag of any kind. "Earlier" is version order. Because a lower version is
// never on a higher line, the highest earlier one is also the highest on the same line when there is
// one, so "the same line first" needs no separate step. null when there is none.
export function previousRelease(releases, target) {
  const earlier = releases.filter((r) => r.pkg === target.pkg && compareVersions(r.version, target.version) < 0);
  const highest = (list) => list.reduce((b, r) => (!b || compareVersions(r.version, b.version) > 0 ? r : b), null);
  if (target.version.includes("-")) return highest(earlier);
  return highest(earlier.filter((r) => !r.version.includes("-"))) || highest(earlier);
}

// ---------- the Released comment ----------

const MARKER = /<!-- released: (.*?) -->/g;
const markersOf = (body) => [...body.matchAll(MARKER)].map((m) => m[1]);

function listNames(names) {
  return names.length < 2 ? names.join("") : `${names.slice(0, -1).join(", ")} and ${names[names.length - 1]}`;
}
const releasedLine = (when, names) => `${when === "before" ? "Releasing" : "Released"} in ${listNames(names)}.`;
const markerRun = (names) => names.map((n) => `<!-- released: ${n} -->`).join("");

export function releasedComment(when, names) {
  const sorted = [...names].sort(compareNames);
  return `${releasedLine(when, sorted)}\n\n${markerRun(sorted)}`;
}

// Edits only the Released line and the markers; any other text stays.
export function extendComment(body, when, names) {
  const sorted = [...names].sort(compareNames);
  let first = true;
  let out = body.replace(MARKER, () => (first ? ((first = false), markerRun(sorted)) : ""));
  const line = /^(Released|Releasing) in .*$/m;
  out = line.test(out) ? out.replace(line, () => releasedLine(when, sorted)) : `${releasedLine(when, sorted)}\n\n${out}`;
  return out;
}

// A comment the contract's "Duplicates" lets a release step delete: its whole body is the text the
// contract writes for exactly its markers, in either word.
export function isExactReleased(body) {
  const names = [...new Set(markersOf(body))];
  if (!names.length) return false;
  const text = body.replace(/\r\n/g, "\n").replace(/\s+$/, "");
  return ["after", "before"].some((w) => text === releasedComment(w, names));
}

// ---------- release labels ----------

const TRACKING_PREFIXES = ["state/", "kind/", "flag/", "size/", "product/", "tag/"];

// Why the `Release labels` pattern can't be used, or null.
export function releaseLabelPatternProblem(pattern, cfg) {
  if (!pattern.includes("{version}")) return "it has no {version}";
  const fixed = pattern.slice(0, pattern.indexOf("{")).toLowerCase();
  const prefixes = [...TRACKING_PREFIXES];
  for (const l of Object.values(cfg.labels)) if (l.includes("/")) prefixes.push(l.slice(0, l.indexOf("/") + 1));
  if (prefixes.some((p) => fixed.startsWith(p.toLowerCase()))) return "it would land in the state or tracking labels";
  if (Object.values(cfg.typeLabels).some((t) => fixed === t.toLowerCase() || fixed === `${t.toLowerCase()}/`)) return "it would land in the type labels";
  return null;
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
// Like gh, but returns null on failure instead of stopping (a comment another run deleted).
function ghMaybe(args, input) {
  try {
    return execFileSync(GH, [...GH_PRE, ...args], { encoding: "utf8", input, stdio: ["pipe", "pipe", "pipe"] });
  } catch {
    return null;
  }
}
// Reads with gh; only a 404 (Not Found) is an answer ("gone"), any other failure stops the run.
function ghRead(args) {
  try {
    return { out: execFileSync(GH, [...GH_PRE, ...args], { encoding: "utf8", stdio: ["pipe", "pipe", "pipe"] }) };
  } catch (e) {
    const err = (e.stderr || e.message || "").toString();
    if (/\b404\b|Not Found/i.test(err)) return { gone: true };
    fail(`gh ${args.slice(0, 2).join(" ")} failed: ${err.trim().split("\n")[0]}`);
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

const jsonLines = (out) => out.split("\n").filter(Boolean).map((l) => JSON.parse(l));

function readIssue(r, n) {
  return JSON.parse(gh(["api", `repos/${r}/issues/${n}`, "--jq", "{state: .state, labels: [.labels[].name]}"]));
}
function readComments(r, n) {
  return jsonLines(gh(["api", `repos/${r}/issues/${n}/comments?per_page=100`, "--paginate", "--jq", ".[] | {id: .id, body: .body}"]));
}

// Makes sure the one Released comment on an issue lists every release in `need` (names), following the
// contract's "Released comment" and "Duplicates". Reads the comments back after each write and merges
// what another run changed; deletes a duplicate only after folding it into the oldest. Returns a summary.
function syncComment(r, n, need, when, dryRun) {
  const did = [];
  let wrote = false;
  for (let round = 0; round < 4; round++) {
    const comments = readComments(r, n);
    const marked = comments.filter((c) => markersOf(c.body).length);
    const found = new Set(marked.flatMap((c) => markersOf(c.body)));
    // Every release this run handles is already on the issue: change nothing.
    if (!wrote && need.every((x) => found.has(x))) return did;
    const target = [...new Set([...found, ...need])];
    if (!marked.length) {
      const body = releasedComment(when, target);
      if (dryRun) return [`would post to ${r}#${n}: ${body.split("\n")[0]}`];
      gh(["issue", "comment", String(n), "-R", r, "--body-file", "-"], body);
      did.push(`posted "${body.split("\n")[0]}"`);
      wrote = true;
      continue;
    }
    const oldest = marked[0];
    const have = new Set(markersOf(oldest.body));
    if (!target.every((x) => have.has(x))) {
      const body = extendComment(oldest.body, when, target);
      if (dryRun) return [`would edit its Released comment: ${body.split("\n")[0]}`];
      gh(["api", "-X", "PATCH", `repos/${r}/issues/comments/${oldest.id}`, "--input", "-"], JSON.stringify({ body }));
      did.push(`edited its Released comment: ${releasedLine(when, [...target].sort(compareNames))}`);
      wrote = true;
      continue;
    }
    // This run wrote, so fold-and-delete duplicates. The oldest is read again before each delete.
    for (const c of marked.slice(1)) {
      if (!isExactReleased(c.body)) continue;
      const fresh = ghMaybe(["api", `repos/${r}/issues/comments/${oldest.id}`, "--jq", "{id: .id, body: .body}"]);
      if (!fresh) continue;
      const kept = new Set(markersOf(JSON.parse(fresh).body));
      if (!markersOf(c.body).every((x) => kept.has(x))) continue;
      if (ghMaybe(["api", "-X", "DELETE", `repos/${r}/issues/comments/${c.id}`]) !== null) did.push("deleted a duplicate comment");
    }
    return did;
  }
  did.push("comments kept changing under it; rerun to finish");
  return did;
}

// Adds each release label the issue lacks, one at a time (adding a label the repo doesn't have yet
// makes it). Names compare ignoring case. Never removes a label.
function syncLabels(r, n, names, dryRun) {
  const did = [];
  const have = new Set(readIssue(r, n).labels.map((l) => l.toLowerCase()));
  for (const name of names) {
    if (have.has(name.toLowerCase())) continue;
    if (dryRun) did.push(`would add label ${name}`);
    else {
      gh(["api", "-X", "POST", `repos/${r}/issues/${n}/labels`, "-f", `labels[]=${name}`]);
      did.push(`added label ${name}`);
    }
  }
  return did;
}

function syncRelease(cfg, repo, tag, dryRun) {
  const say = (m) => process.stdout.write(m + "\n");
  if (cfg.releaseTagsNone) return say("Release tags is none; nothing to do");
  if (!cfg.releaseTags) return say("No `Release tags` line in CLAUDE.md's `## Issue tracker`; nothing to do");
  const { pattern, when } = cfg.releaseTags;
  if (!parseTag(pattern, tag)) return say(`Tag ${tag} doesn't match the Release tags pattern ${pattern}; nothing to do`);
  if (!repo) fail("no repo: pass --repo or add `## Issue tracker` to CLAUDE.md");
  const all = gh(["api", `repos/${repo}/tags?per_page=100`, "--paginate", "--jq", '.[] | .name + "\t" + .commit.sha'])
    .split("\n").filter(Boolean).map((l) => l.split("\t"));
  const releases = all.map(([t, sha]) => ({ tag: t, sha, ...parseTag(pattern, t) })).filter((x) => x.version);
  let trigger = releases.find((x) => x.tag === tag);
  if (!trigger) {
    say(`Tag ${tag} isn't in the repo's tag list yet; handling it alone`);
    trigger = { tag, sha: null, ...parseTag(pattern, tag) };
    releases.push(trigger);
  }
  const sha = trigger.sha;
  // Every release tag on the triggering tag's commit, each measured on its own range.
  const group = releases.filter((x) => x.tag === tag || (sha && x.sha === sha));

  const prIssues = new Map();
  const issuesOf = (pr) => {
    if (!prIssues.has(pr)) {
      const [owner, name] = repo.split("/");
      const p = graphql(PR_Q, { owner, name, n: pr })?.repository?.pullRequest;
      prIssues.set(pr, (p?.closingIssuesReferences.nodes ?? []).map((i) => ({ repo: i.repository.nameWithOwner, n: i.number })));
    }
    return prIssues.get(pr);
  };
  const issues = new Map(); // ref -> { repo, n, names: Set of release names that fixed it }
  const labelFor = new Map(); // release name -> label name, or null
  const packages = [...new Set(releases.map((x) => x.pkg))];
  for (const rel of group) {
    rel.name = releaseName(rel.pkg, rel.version);
    const prev = previousRelease(releases, rel);
    if (!prev) {
      say(`No earlier release tag before ${rel.tag}; nothing to do`);
      continue;
    }
    labelFor.set(rel.name, releaseLabel(cfg, rel, packages, say));
    const found = new Set();
    for (const pr of releasePrs(repo, prev.tag, rel.tag)) for (const i of issuesOf(pr)) found.add(`${i.repo}#${i.n}`);
    for (const ref of found) {
      const [r, n] = [ref.slice(0, ref.indexOf("#")), Number(ref.slice(ref.indexOf("#") + 1))];
      if (!issues.has(ref)) issues.set(ref, { repo: r, n, names: new Set() });
      issues.get(ref).names.add(rel.name);
    }
    say(`${rel.tag}: ${found.size} issue(s) fixed since ${prev.tag}`);
  }
  for (const [ref, { repo: r, n, names }] of issues) {
    const issue = ghRead(["api", `repos/${r}/issues/${n}`, "--jq", "{state: .state, labels: [.labels[].name]}"]);
    if (issue.gone) {
      say(`${ref}: not found, skipped`);
      continue;
    }
    if (JSON.parse(issue.out).state !== "closed") {
      say(`${ref}: still open, skipped`);
      continue;
    }
    const did = [
      ...syncComment(r, n, [...names], when, dryRun),
      ...syncLabels(r, n, [...names].map((x) => labelFor.get(x)).filter(Boolean), dryRun),
    ];
    say(`${ref}: ${did.length ? did.join("; ") : "already told, skipped"}`);
  }
}

// The release label for a release, or null with a line saying why none is written.
function releaseLabel(cfg, rel, packages, say) {
  if (!cfg.releaseLabels) return null;
  const skip = (why) => (say(`Release labels: no release label written for ${rel.tag}: ${why}`), null);
  const problem = releaseLabelPatternProblem(cfg.releaseLabels, cfg);
  if (problem) return skip(`the pattern ${cfg.releaseLabels} is ignored, ${problem}`);
  const hasPackage = cfg.releaseLabels.includes("{package}");
  if (rel.pkg && !hasPackage) return skip("the tag has a package but the pattern has no {package}");
  if (!rel.pkg && hasPackage) return skip("the pattern has {package} but the tag has none");
  if (rel.pkg && packages.some((p) => p !== rel.pkg && p.toLowerCase() === rel.pkg.toLowerCase())) {
    return skip(`another package has the same name ignoring case as ${rel.pkg}`);
  }
  const label = cfg.releaseLabels.split("{package}").join(rel.pkg).split("{version}").join(rel.version);
  if (label.length > 50) return skip(`the label ${label} is over 50 characters`);
  return label;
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
