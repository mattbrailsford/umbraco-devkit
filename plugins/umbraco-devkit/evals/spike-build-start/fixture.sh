#!/usr/bin/env bash
set -euo pipefail
cat > CLAUDE.md <<'MD'
# MyCompany.Flows

An Umbraco 17 package (C# plus a Lit backoffice client) for building automated flows: a
trigger, then a chain of actions. Trunk branch: `main`.

## Work items

- Ideas: GitHub issues in `acme/team` labelled `idea`
- Spikes: draft PRs in this repo labelled `kind/spike`
MD
mkdir -p src/MyCompany.Flows/Runner
cat > src/MyCompany.Flows/Runner/FlowRunner.cs <<'CS'
namespace MyCompany.Flows.Runner;

internal class FlowRunner
{
    private readonly Dictionary<Guid, int> _progress = new();

    public void Run(Guid flowId, IReadOnlyList<Action> steps)
    {
        for (var i = _progress.GetValueOrDefault(flowId); i < steps.Count; i++)
        {
            steps[i]();
            _progress[flowId] = i + 1;
        }
    }
}
CS
git init -q -b main
git remote add origin https://github.com/acme/flows.git
git add -A
git -c user.name=t -c user.email=t@example.com commit -q -m "chore: initial"
