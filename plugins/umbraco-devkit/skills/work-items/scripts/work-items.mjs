#!/usr/bin/env node
// Reads the project's `## Work items` setting and the `Part of` lines of a PR body, so a skill
// never reads either by eye.
//
// Commands:
//   read [--claude-md <path>]   the section as JSON: ideas, pitches, followUps, spikes,
//                               whenFeatureCloses
//   part-of <body file | ->     the references on `Part of` lines, one per line, as
//                               owner/name#N, or as written (PREFIX#N) for an item in
//                               another tracker. Prints nothing when there are none.
//
// Rules:
//   - The heading matches case aside. Lines in code blocks and HTML comments don't count.
//   - A line that doesn't match the grammar is ignored, not an error.
//   - `this repo`, and a bare `#N`, become the repo's own owner/name, from `git remote get-url origin`.
//   - Ideas, pitches and follow-ups each take GitHub issues, files in a path, or in chat only.
//     Ideas and pitches also take items in another tracker, named by a prefix (`AB#<id>`).
//     Spikes take draft PRs only.
//   - A `Part of` reference to another tracker is a prefix (a letter, then letters and digits,
//     no `/`), `#`, then a number. Any prefix counts, kept in the case it's written in.
//   - A missing kind gets its default: ideas from the old `Ideas for later live in:` line, then
//     docs/ideas/; pitches and spikes null; follow-ups chat; a closing feature leaves its source open.
//
// Exit 0 done, 1 couldn't answer, 2 bad usage. Node only, no dependencies.

import { execFileSync } from "node:child_process";
import { readFileSync, existsSync } from "node:fs";

function usage(msg) {
  process.stderr.write(`work-items: ${msg}\n`);
  process.exit(2);
}
function fail(msg) {
  process.stderr.write(`work-items: ${msg}\n`);
  process.exit(1);
}

function ownRepo() {
  try {
    const url = execFileSync("git", ["remote", "get-url", "origin"], {
      encoding: "utf8",
      stdio: ["ignore", "pipe", "ignore"],
    }).trim();
    const m = url.match(/github\.com[:/]([^/\s]+)\/([^/\s]+?)(?:\.git)?\/?$/i);
    return m ? `${m[1]}/${m[2]}` : null;
  } catch {
    return null;
  }
}

// Drops fenced code blocks and HTML comments, keeping line breaks so nothing else moves.
function visibleText(text) {
  const noComments = text.replace(/<!--[\s\S]*?-->/g, (c) => c.replace(/[^\n]/g, ""));
  const out = [];
  let fence = null;
  for (const line of noComments.split(/\r?\n/)) {
    const f = line.match(/^\s*(`{3,}|~{3,})/);
    if (fence) {
      if (f && f[1][0] === fence[0] && f[1].length >= fence.length) fence = null;
      continue;
    }
    if (f) {
      fence = f[1];
      continue;
    }
    out.push(line);
  }
  return out;
}

function sectionLines(lines) {
  const start = lines.findIndex((l) => /^##\s+work items\s*#*\s*$/i.test(l));
  if (start < 0) return [];
  const rest = [];
  for (const l of lines.slice(start + 1)) {
    if (/^#{1,2}\s/.test(l)) break;
    rest.push(l);
  }
  return rest;
}

function parseLocation(value, kind, repo) {
  const v = value.trim().replace(/\.$/, "");
  let m;
  if (kind !== "spikes") {
    if (/^in chat only$/i.test(v)) return { in: "chat" };
    if ((m = v.match(/^files in `([^`]+)`$/i))) return { in: "files", path: m[1] };
  }
  if (kind === "ideas" || kind === "pitches") {
    m = v.match(/^items in another tracker, referenced as `([A-Za-z][A-Za-z0-9]*)#<id>`$/i);
    if (m) return { in: "tracker", prefix: m[1] };
  }
  const place = "(this repo|`this repo`|`([^`/\\s]+\\/[^`/\\s]+)`)";
  const head = kind === "spikes" ? "draft PRs" : "GitHub issues";
  const re = new RegExp(`^${head} in ${place} labelled \`([^\`]+)\`$`, "i");
  if ((m = v.match(re))) {
    const r = m[2] || repo;
    if (!r) return undefined;
    return { in: kind === "spikes" ? "prs" : "issues", repo: r, label: m[3] };
  }
  return undefined;
}

function read(claudeMd) {
  if (!existsSync(claudeMd)) fail(`no file at ${claudeMd}`);
  const lines = visibleText(readFileSync(claudeMd, "utf8"));
  const repo = ownRepo();
  const result = {
    ideas: null,
    pitches: null,
    followUps: { in: "chat" },
    spikes: null,
    whenFeatureCloses: "leave",
  };
  const names = { ideas: "ideas", pitches: "pitches", "follow-ups": "followUps", spikes: "spikes" };
  let ideas;
  for (const line of sectionLines(lines)) {
    const m = line.match(/^\s*[-*]\s+([A-Za-z -]+?):\s*(.+?)\s*$/);
    if (!m) continue;
    const label = m[1].toLowerCase();
    if (label === "when a feature closes") {
      if (/^close its pitch or idea$/i.test(m[2].replace(/\.$/, ""))) result.whenFeatureCloses = "close";
      else if (/^leave its pitch or idea open$/i.test(m[2].replace(/\.$/, ""))) result.whenFeatureCloses = "leave";
      continue;
    }
    const key = names[label];
    if (!key) continue;
    const loc = parseLocation(m[2], key, repo);
    if (!loc) continue;
    if (key === "ideas") ideas = loc;
    else result[key] = loc;
  }
  if (!ideas) {
    for (const line of lines) {
      const m = line.match(/^\s*Ideas for later live in:\s*`([^`]+)`/i);
      if (m) {
        ideas = { in: "files", path: m[1] };
        break;
      }
    }
  }
  result.ideas = ideas || { in: "files", path: "docs/ideas/" };
  process.stdout.write(JSON.stringify(result, null, 2) + "\n");
}

function partOf(source) {
  let body;
  try {
    body = readFileSync(source === "-" ? 0 : source, "utf8");
  } catch (e) {
    fail(`can't read ${source}: ${e.message}`);
  }
  const repo = ownRepo();
  const refs = [];
  for (const line of body.split(/\r?\n/)) {
    const t = line.match(/^Part of ([A-Za-z][A-Za-z0-9]*#\d+)\s*$/i);
    if (t) {
      refs.push(t[1]);
      continue;
    }
    const m = line.match(/^Part of (?:([A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+))?#(\d+)\s*$/i);
    if (!m) continue;
    const r = m[1] || repo;
    if (!r) fail("can't tell which repo a bare #N means: no GitHub origin remote");
    refs.push(`${r}#${m[2]}`);
  }
  if (refs.length) process.stdout.write(refs.join("\n") + "\n");
}

const [cmd, ...args] = process.argv.slice(2);
if (cmd === "read") {
  let path = "CLAUDE.md";
  for (let i = 0; i < args.length; i++) {
    if (args[i] === "--claude-md") path = args[++i] ?? usage("--claude-md needs a path");
    else usage(`unknown option ${args[i]}`);
  }
  read(path);
} else if (cmd === "part-of") {
  if (args.length !== 1) usage("part-of needs a body file, or - for stdin");
  partOf(args[0]);
} else {
  usage("commands: read [--claude-md <path>] | part-of <body file | ->");
}
