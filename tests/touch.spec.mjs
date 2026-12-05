// Touch play on phones (run in the mobile-chrome / mobile-safari projects).
import { test, expect } from '@playwright/test';
import { openGame } from './helpers.mjs';

test('tap starts, a quick tap jumps, a tap closes the dialog and resumes a pause', async ({ page }) => {
  await openGame(page);
  const vp = page.viewportSize();
  await page.touchscreen.tap(vp.width / 2, vp.height * 0.6);
  expect(await page.evaluate(() => game.state)).toBe('ski');

  // count jumps through hopClick (the click / quick-tap handler)
  await page.evaluate(() => {
    window.__jumps = 0;
    const original = hopClick;
    hopClick = () => { const before = game.inAir; original(); if (game.inAir > before) window.__jumps++; };
  });
  await page.waitForTimeout(400);
  await page.touchscreen.tap(vp.width / 2, vp.height * 0.7);
  expect(await page.evaluate(() => window.__jumps)).toBe(1);

  await page.evaluate(() => {
    game.lastScore = { course: 'ss', entry: { v: 12.3 } };
    game.scores.ss = [game.lastScore.entry];
    game.showScores = true;
  });
  await page.touchscreen.tap(vp.width / 2, vp.height / 2);
  expect(await page.evaluate(() => game.showScores)).toBe(false);

  await page.evaluate(() => { game.paused = true; });
  await page.touchscreen.tap(vp.width / 2, vp.height / 2);
  expect(await page.evaluate(() => game.paused)).toBe(false);
});
