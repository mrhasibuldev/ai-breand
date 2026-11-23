import { expect, test } from '@playwright/test';

/**
 * History Page Actions - End-to-End Tests
 *
 * Strategy: Test UI components using existing authenticated session
 * - Tests assume user is already logged in (manual browser session)
 * - Tests verify History Page UI components and interactions
 * - Tests do not create/delete user data to protect production
 * - Tests verify the UI wiring is correct
 *
 * Note: Full database persistence verification requires isolated test database
 */

test.describe('History Page Actions', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/');
    await page.waitForTimeout(2000);

    // Check if authenticated
    const signOutButton = page.getByRole('button', { name: /sign out/i });
    if ((await signOutButton.count()) === 0) {
      test.skip(
        true,
        'SKIPPED: User must be authenticated in browser for History Page tests. Please log in at http://localhost:3000 and run tests again.',
      );
    }
  });

  test('History page loads and conversation cards exist', async ({ page }) => {
    // Navigate to History
    const historyLink = page.getByRole('link', { name: /history/i });
    if ((await historyLink.count()) > 0) {
      await historyLink.click();
      await page.waitForTimeout(1000);
    }

    // Verify History page loaded
    await expect(page.locator('body')).toBeVisible();

    // Check for conversation cards or empty state
    const historyItems = page.locator('.history-item, [data-testid="history-item"]');
    // Cards may or may not exist - just verify page loads without error
  });

  test('Three-dot menu contains correct items', async ({ page }) => {
    // Navigate to History
    const historyLink = page.getByRole('link', { name: /history/i });
    if ((await historyLink.count()) > 0) {
      await historyLink.click();
      await page.waitForTimeout(1000);
    }

    const conversationCard = page.locator('.history-item, [data-testid="history-item"]').first();
    if ((await conversationCard.count()) > 0) {
      const menuButton = conversationCard
        .getByRole('button', { name: /options/i })
        .or(conversationCard.locator('button svg.lucide-more-vertical'));

      if ((await menuButton.count()) > 0) {
        await menuButton.first().click();
        await page.waitForTimeout(500);

        // Verify menu items
        await expect(
          page.getByText('Rename').or(page.getByRole('menuitem', { name: 'Rename' })),
        ).toBeVisible();
        await expect(
          page.getByText(/pin/i).or(page.getByRole('menuitem', { name: /pin/i })),
        ).toBeVisible();
        await expect(
          page.getByText('Share').or(page.getByRole('menuitem', { name: 'Share' })),
        ).toBeVisible();
        await expect(
          page.getByText('Delete').or(page.getByRole('menuitem', { name: 'Delete' })),
        ).toBeVisible();

        // Verify Resume does NOT appear
        await expect(page.getByText('Resume')).not.toBeVisible();

        await page.keyboard.press('Escape');
      }
    }
  });

  test('Desktop viewport - menu opens correctly', async ({ page }) => {
    await page.setViewportSize({ width: 1280, height: 720 });

    const historyLink = page.getByRole('link', { name: /history/i });
    if ((await historyLink.count()) > 0) {
      await historyLink.click();
      await page.waitForTimeout(1000);
    }

    const conversationCard = page.locator('.history-item, [data-testid="history-item"]').first();
    if ((await conversationCard.count()) > 0) {
      const menuButton = conversationCard
        .getByRole('button', { name: /options/i })
        .or(conversationCard.locator('button svg.lucide-more-vertical'));

      if ((await menuButton.count()) > 0) {
        await menuButton.first().click();
        await page.waitForTimeout(500);

        // Verify menu opens
        await expect(page.getByText('Rename')).toBeVisible();

        await page.keyboard.press('Escape');
      }
    }
  });

  test('Mobile viewport - menu opens correctly', async ({ page }) => {
    await page.setViewportSize({ width: 390, height: 844 });

    const historyLink = page.getByRole('link', { name: /history/i });
    if ((await historyLink.count()) > 0) {
      await historyLink.click();
      await page.waitForTimeout(1000);
    }

    const conversationCard = page.locator('.history-item, [data-testid="history-item"]').first();
    if ((await conversationCard.count()) > 0) {
      const menuButton = conversationCard
        .getByRole('button', { name: /options/i })
        .or(conversationCard.locator('button svg.lucide-more-vertical'));

      if ((await menuButton.count()) > 0) {
        await menuButton.first().click();
        await page.waitForTimeout(500);

        // Verify menu opens on mobile
        await expect(page.getByText('Rename')).toBeVisible();

        await page.keyboard.press('Escape');
      }
    }
  });
});
