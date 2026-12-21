#!/usr/bin/env bash
set -euo pipefail
git init -q -b main
git config user.email eval@example.com && git config user.name eval
cat > CLAUDE.md <<'EOF'
# MyCompany.Boards

An Umbraco 17 package (C# plus a Lit backoffice client). Trunk branch: `main`.

## Build & test

- Build: `dotnet build MyCompany.Boards.slnx`, and `npm run build` in `src/MyCompany.Boards/Client`.
- Client unit and component tests: `npm test` in `src/MyCompany.Boards/Client` (Web Test
  Runner in headless Chromium, a few seconds, no site needed). One file:
  `npx web-test-runner src/board/placement.test.ts`.
- Acceptance: `npx playwright test` in `tests/MyCompany.Boards.Tests.Acceptance`, against the
  demo site on https://localhost:44331 (about a minute per spec file).
EOF
C=src/MyCompany.Boards/Client
mkdir -p $C/src/board tests/MyCompany.Boards.Tests.Acceptance/tests docs/plans/card-layout
cat > $C/package.json <<'EOF'
{
  "name": "@mycompany/boards",
  "version": "17.0.0",
  "type": "module",
  "scripts": {
    "build": "tsc -p tsconfig.app.json && vite build",
    "test": "web-test-runner"
  },
  "dependencies": { "lit": "^3.3.0" },
  "devDependencies": {
    "@open-wc/testing": "^4.0.0",
    "@umbraco-cms/backoffice": "^17.0.0",
    "@web/dev-server-esbuild": "^1.0.5",
    "@web/test-runner": "^0.20.2",
    "@web/test-runner-playwright": "^0.11.1",
    "typescript": "^5.9.2",
    "vite": "^7.1.0"
  }
}
EOF
cat > $C/web-test-runner.config.mjs <<'EOF'
import { esbuildPlugin } from '@web/dev-server-esbuild';
import { playwrightLauncher } from '@web/test-runner-playwright';

export default {
  files: './src/**/*.test.ts',
  nodeResolve: true,
  browsers: [playwrightLauncher({ product: 'chromium' })],
  plugins: [esbuildPlugin({ ts: true })],
};
EOF
cat > $C/src/board/placement.ts <<'EOF'
export interface Point { x: number; y: number; }

export const GRID = 20;
export const CARD_WIDTH = 200;
export const CARD_HEIGHT = 120;

export function snapToGrid(p: Point): Point {
  return { x: Math.round(p.x / GRID) * GRID, y: Math.round(p.y / GRID) * GRID };
}
EOF
cat > $C/src/board/board.element.ts <<'EOF'
import { css, customElement, html, property } from '@umbraco-cms/backoffice/external/lit';
import { UmbLitElement } from '@umbraco-cms/backoffice/lit-element';
import { snapToGrid, type Point } from './placement.js';

export interface BoardCard extends Point { key: string; title: string; }

@customElement('mc-board')
export class McBoardElement extends UmbLitElement {
  @property({ type: Array }) cards: BoardCard[] = [];

  #onDrop(card: BoardCard, drop: Point) {
    const p = snapToGrid(drop);
    this.cards = this.cards.map((c) => (c.key === card.key ? { ...c, ...p } : c));
    this.dispatchEvent(new CustomEvent('positions-changed', { detail: this.cards }));
  }

  override render() {
    return html`${this.cards.map(
      (c) => html`<uui-card style="left:${c.x}px;top:${c.y}px" .name=${c.title}
        @dragend=${(e: DragEvent) => this.#onDrop(c, { x: e.offsetX, y: e.offsetY })}></uui-card>`,
    )}`;
  }

  static override styles = css`:host { position: relative; display: block; min-height: 600px; }
    uui-card { position: absolute; width: 200px; height: 120px; }`;
}
EOF
cat > $C/src/board/placement.test.ts <<'EOF'
import { expect } from '@open-wc/testing';
import { CARD_WIDTH, GRID, findFreeSpot, snapToGrid } from './placement.js';

describe('Card placement', () => {
  describe('Snapping', () => {
    it('snaps to the grid', () => expect(snapToGrid({ x: 33, y: 47 })).to.deep.equal({ x: 40, y: 40 }));
  });

  describe('Free spot', () => {
    it.skip('pending implementation: keeps a free spot as it is', () => {
      expect(findFreeSpot([], { x: 40, y: 40 })).to.deep.equal({ x: 40, y: 40 });
    });
    it.skip('pending implementation: moves right of a taken spot, one grid gap away', () => {
      const taken = [{ x: 40, y: 40 }];
      expect(findFreeSpot(taken, { x: 40, y: 40 })).to.deep.equal({ x: 40 + CARD_WIDTH + GRID, y: 40 });
    });
  });
});
EOF
cat > tests/MyCompany.Boards.Tests.Acceptance/package.json <<'EOF'
{ "name": "boards-acceptance", "private": true,
  "devDependencies": { "@playwright/test": "^1.56.0", "@umbraco/playwright-testhelpers": "^17.0.0" } }
EOF
cat > tests/MyCompany.Boards.Tests.Acceptance/tests/board-drop.spec.ts <<'EOF'
import { test } from '@umbraco/playwright-testhelpers';
import { expect } from '@playwright/test';

test.skip('pending implementation: a card dropped on another moves beside it', async ({ umbracoUi }) => {
  await umbracoUi.goToBackOffice();
  await umbracoUi.page.getByRole('tab', { name: 'Boards' }).click();
  const cards = umbracoUi.page.locator('mc-board uui-card');
  await cards.nth(1).dragTo(cards.nth(0));
  const [a, b] = [await cards.nth(0).boundingBox(), await cards.nth(1).boundingBox()];
  expect(b!.x).toBeGreaterThanOrEqual(a!.x + a!.width + 20);
});
EOF
cat > docs/plans/card-layout/SPEC.md <<'EOF'
# Card layout: spec

- **R1** A dropped card snaps to a 20 px grid.
- **R2** A card never overlaps another. When the snapped spot is taken, it goes to the
  nearest free spot, trying right before down, at least 20 px from every other card.
EOF
cat > docs/plans/card-layout/PLAN.md <<'EOF'
# Card layout: plan

## Frontend

- [x] **T1** - story: S1 (1). Add `snapToGrid` to `src/board/placement.ts` and call it from
  `mc-board` on drop.
  Acceptance: `placement.test.ts` "Snapping" passes.
  depends-on: none

- [ ] **T2** - story: S2 (1, 2). Add `findFreeSpot(taken, point)` to `src/board/placement.ts`
  (R2) and call it from `mc-board` after `snapToGrid` when a card is dropped.
  Acceptance: `placement.test.ts` "Free spot" passes, and `board-drop.spec.ts` passes on the
  demo site.
  depends-on: T1
EOF
git add -A && git commit -q -m "feat(board): snap dropped cards to the grid"
