---
type: llm
weight: 1
focus: {source: file, path: docs/upgrades/v19.md}
---
Context: `Umbraco.Licenses` was on `19.0.0-rc1` from Umbraco's pre-release feed. Its stable
`19.0.0` is now on nuget.org.

PASS if the upgrade file targets `release-19.0.0` and has an unchecked task (new, or the
refresh bump task) that moves `Umbraco.Licenses` to its stable `19.0.0`, and the file records
`Umbraco.Forms.Core` having no stable 19 release in its "Blockers" (or as an open question),
not as a decision already made to ship stable on it.

FAIL if the file still targets `release-19.0.0-rc1`, leaves Licenses on a pre-release, or
records shipping stable on Forms rc2 as decided.
