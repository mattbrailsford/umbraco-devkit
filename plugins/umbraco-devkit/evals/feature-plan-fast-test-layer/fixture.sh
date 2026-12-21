#!/usr/bin/env bash
set -euo pipefail
cat > CLAUDE.md <<'EOF'
# MyCompany.Boards

An Umbraco 17 package (C# plus a Lit backoffice client). Trunk branch: `main`.

## Build & test

- Build: `dotnet build MyCompany.Boards.slnx`, and `npm run build` in `src/MyCompany.Boards/Client`.
- Test: `dotnet test MyCompany.Boards.slnx`.
- Acceptance: `npx playwright test` in `tests/MyCompany.Boards.Tests.Acceptance`, against the
  demo site on https://localhost:44331.

## Feature workflow

Each feature gets a plan folder at `docs/plans/<feature-slug>/`, created on `main`. Closed
plans move to `docs/archive/plans/<feature-slug>/`.
EOF
mkdir -p src/MyCompany.Boards/Client/src/board tests/MyCompany.Boards.Tests.Acceptance/tests
cat > src/MyCompany.Boards/Client/package.json <<'EOF'
{
  "name": "@mycompany/boards",
  "version": "17.0.0",
  "type": "module",
  "scripts": {
    "build": "tsc && vite build",
    "watch": "tsc && vite build --watch"
  },
  "dependencies": {
    "lit": "^3.3.0"
  },
  "devDependencies": {
    "@umbraco-cms/backoffice": "^17.0.0",
    "typescript": "^5.9.2",
    "vite": "^7.1.0"
  }
}
EOF
cat > src/MyCompany.Boards/Client/src/board/board.element.ts <<'EOF'
import { css, customElement, html, property } from '@umbraco-cms/backoffice/external/lit';
import { UmbLitElement } from '@umbraco-cms/backoffice/lit-element';

export interface BoardCard { key: string; title: string; x: number; y: number; }

@customElement('mc-board')
export class McBoardElement extends UmbLitElement {
  @property({ type: Array }) cards: BoardCard[] = [];

  override render() {
    return html`${this.cards.map(
      (c) => html`<uui-card style="left:${c.x}px;top:${c.y}px" .name=${c.title}></uui-card>`,
    )}`;
  }

  static override styles = css`:host { position: relative; display: block; min-height: 600px; }
    uui-card { position: absolute; width: 200px; height: 120px; }`;
}
EOF
cat > tests/MyCompany.Boards.Tests.Acceptance/package.json <<'EOF'
{ "name": "boards-acceptance", "private": true,
  "devDependencies": { "@playwright/test": "^1.56.0", "@umbraco/playwright-testhelpers": "^17.0.0" } }
EOF
cat > tests/MyCompany.Boards.Tests.Acceptance/tests/board.spec.ts <<'EOF'
import { test } from '@umbraco/playwright-testhelpers';
import { expect } from '@playwright/test';

test('board shows its cards', async ({ umbracoUi }) => {
  await umbracoUi.goToBackOffice();
  await umbracoUi.page.getByRole('tab', { name: 'Boards' }).click();
  await expect(umbracoUi.page.locator('mc-board uui-card')).toHaveCount(3);
});
EOF
p=docs/plans/card-layout
mkdir -p $p/mockups
cat > $p/README.md <<'EOF'
# Card layout

Read these in order:

1. [x] [BRIEF.md](./BRIEF.md) — editors can drag cards on a board without them piling up
2. [x] [ARCHITECTURE.md](./ARCHITECTURE.md) — placement rules in the client, saved through the existing board API
3. [x] [SPEC.md](./SPEC.md) — snapping, free spots and "Tidy up"
4. [ ] [STORIES.md](./STORIES.md) — <pending>
5. [ ] [PLAN.md](./PLAN.md) — <pending>
6. [ ] [BUILD-LOG.md](./BUILD-LOG.md) — <pending>

See [DECISION-LOG.md](./DECISION-LOG.md) for why things changed along the way.
EOF
cat > $p/BRIEF.md <<'EOF'
# Card layout: brief

## Problem
Editors drop cards on a board and they land on top of each other, so boards become unreadable.

## Who
Editors who plan campaigns on boards.

## Success
No overlapping cards on any board after release.

## Out of scope
Changing how boards are stored. Resizing cards.
EOF
cat > $p/ARCHITECTURE.md <<'EOF'
# Card layout: architecture

## Frontend
- `src/board/placement.ts`: pure functions `snapToGrid(point)`, `findFreeSpot(cards, point)`
  and `tidyUp(cards)`, all working on plain `{ x, y }` positions and the fixed card size
  (200 × 120).
- `mc-board` (`src/board/board.element.ts`) calls `snapToGrid` and `findFreeSpot` when a card
  is dropped, and `tidyUp` from a new "Tidy up" button in its header.

## Server
No change. Positions are saved through the existing `PUT /boards/{key}` endpoint.
EOF
cat > $p/SPEC.md <<'EOF'
# Card layout: spec

![Board mockup](./mockups/board.png)

## Rules
- **R1** A dropped card snaps to a 20 px grid.
- **R2** A card never overlaps another. When the snapped spot is taken, it goes to the
  nearest free spot, trying right before down, at least 20 px from every other card.
- **R3** "Tidy up" arranges all cards in columns of four, left to right, keeping their order
  by current position (top to bottom, then left to right).
- **R4** Positions are saved after every drop and every tidy-up.

## Frontend components

### Board
A header with the board name and a "Tidy up" button, and the cards below it.
EOF
echo '<!doctype html><title>Board</title>' > $p/mockups/board.html
printf '\x89PNG\r\n\x1a\n' > $p/mockups/board.png
cat > $p/DECISION-LOG.md <<'EOF'
# Decision log
EOF
