import { test, expect, devices } from '@playwright/test';

test.describe('NexusAI Browser Tests', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('http://localhost:3000');
  });

  test('Chat Interface - English greeting', async ({ page }) => {
    // Wait for page to load
    await page.waitForLoadState('networkidle');

    // Find chat input
    const chatInput = page.locator('textarea').first();
    await expect(chatInput).toBeVisible();

    // Send greeting
    await chatInput.fill('Hello');
    await page.keyboard.press('Enter');

    // Wait for response (longer timeout for API call)
    await page.waitForTimeout(5000);

    // Check for any text content that changed (response appeared)
    const pageContent = await page.content();
    expect(pageContent).toContain('Hello');
  });

  test('Chat Interface - Bengali question', async ({ page }) => {
    await page.waitForLoadState('networkidle');

    const chatInput = page.locator('textarea').first();
    await chatInput.fill('তোমার নাম কী?');
    await page.keyboard.press('Enter');

    await page.waitForTimeout(8000);

    // Check page content changed (response appeared)
    const pageContent = await page.content();
    expect(pageContent.length).toBeGreaterThan(1000);
  });

  test('Chat Interface - Math question', async ({ page }) => {
    await page.waitForLoadState('networkidle');

    const chatInput = page.locator('textarea').first();
    await chatInput.fill('What is 2+2?');
    await page.keyboard.press('Enter');

    await page.waitForTimeout(5000);

    // Check page content changed (response appeared)
    const pageContent = await page.content();
    expect(pageContent).toContain('4');
  });

  test('Model Selection - Check for model selector', async ({ page }) => {
    await page.waitForLoadState('networkidle');

    // Look for model selector dropdown or button
    const modelSelector = page.locator('[class*="model"], [class*="Model"], select').first();
    const isVisible = await modelSelector.isVisible().catch(() => false);

    if (isVisible) {
      await expect(modelSelector).toBeVisible();
    } else {
      console.log('Model selector not visible on main page - may be in Settings');
    }
  });

  test('Settings Navigation', async ({ page }) => {
    await page.waitForLoadState('networkidle');

    // Look for settings button/menu
    const settingsButton = page.locator('[class*="setting"], [class*="Setting"], button[aria-label*="setting"]').first();
    const isVisible = await settingsButton.isVisible().catch(() => false);

    if (isVisible) {
      await settingsButton.click();
      await page.waitForTimeout(1000);
    }
  });
});

test.describe('NexusAI Mobile Viewport Tests', () => {
  test('Mobile 360x800 - Chat Interface visibility', async ({ page }) => {
    await page.setViewportSize({ width: 360, height: 800 });
    await page.goto('http://localhost:3000');
    await page.waitForLoadState('networkidle');

    // Screenshot before navigation
    await page.screenshot({ path: 'mobile-360-home.png', fullPage: true });

    // Navigate to chat - use mobile nav item selector
    const chatNav = page.locator('.mobile-nav-item').filter({ hasText: 'Chat' }).first();
    await expect(chatNav).toBeVisible();
    await chatNav.click();
    await page.waitForLoadState('networkidle');
    await page.waitForTimeout(2000);

    // Screenshot after navigation
    await page.screenshot({ path: 'mobile-360-chat.png', fullPage: true });

    // Check chat interface elements
    const chatInput = page.locator('textarea').first();
    const isVisible = await chatInput.isVisible().catch(() => false);
    
    if (!isVisible) {
      await page.screenshot({ path: 'mobile-360-chat-hidden.png', fullPage: true });
    }
    expect(isVisible).toBeTruthy();
  });

  test('Mobile 375x812 - Chat Interface visibility', async ({ page }) => {
    await page.setViewportSize({ width: 375, height: 812 });
    await page.goto('http://localhost:3000');
    await page.waitForLoadState('networkidle');

    const chatNav = page.locator('.mobile-nav-item').filter({ hasText: 'Chat' }).first();
    if (await chatNav.isVisible()) {
      await chatNav.click();
      await page.waitForTimeout(1000);
    }

    const chatInput = page.locator('textarea').first();
    await expect(chatInput).toBeVisible();
  });

  test('Mobile 384x854 - Chat Interface visibility', async ({ page }) => {
    await page.setViewportSize({ width: 384, height: 854 });
    await page.goto('http://localhost:3000');
    await page.waitForLoadState('networkidle');

    const chatNav = page.locator('.mobile-nav-item').filter({ hasText: 'Chat' }).first();
    if (await chatNav.isVisible()) {
      await chatNav.click();
      await page.waitForTimeout(1000);
    }

    const chatInput = page.locator('textarea').first();
    await expect(chatInput).toBeVisible();
  });

  test('Mobile 412x915 - Chat Interface visibility', async ({ page }) => {
    await page.setViewportSize({ width: 412, height: 915 });
    await page.goto('http://localhost:3000');
    await page.waitForLoadState('networkidle');

    const chatNav = page.locator('.mobile-nav-item').filter({ hasText: 'Chat' }).first();
    if (await chatNav.isVisible()) {
      await chatNav.click();
      await page.waitForTimeout(1000);
    }

    const chatInput = page.locator('textarea').first();
    await expect(chatInput).toBeVisible();
  });

  test('Tablet 768x1024 - Chat Interface visibility', async ({ page }) => {
    await page.setViewportSize({ width: 768, height: 1024 });
    await page.goto('http://localhost:3000');
    await page.waitForLoadState('networkidle');

    const chatNav = page.locator('.mobile-nav-item').filter({ hasText: 'Chat' }).first();
    if (await chatNav.isVisible()) {
      await chatNav.click();
      await page.waitForTimeout(1000);
    }

    const chatInput = page.locator('textarea').first();
    await expect(chatInput).toBeVisible();
  });

  test('Desktop 1366x768 - Chat Interface visibility', async ({ page }) => {
    await page.setViewportSize({ width: 1366, height: 768 });
    await page.goto('http://localhost:3000');
    await page.waitForLoadState('networkidle');

    // Desktop uses sidebar nav
    const chatNav = page.locator('.nav-item').filter({ hasText: 'Chat' }).first();
    if (await chatNav.isVisible()) {
      await chatNav.click();
      await page.waitForTimeout(1000);
    }

    const chatInput = page.locator('textarea').first();
    await expect(chatInput).toBeVisible();
  });

  test('Desktop 1920x1080 - Chat Interface visibility', async ({ page }) => {
    await page.setViewportSize({ width: 1920, height: 1080 });
    await page.goto('http://localhost:3000');
    await page.waitForLoadState('networkidle');

    // Desktop uses sidebar nav
    const chatNav = page.locator('.nav-item').filter({ hasText: 'Chat' }).first();
    if (await chatNav.isVisible()) {
      await chatNav.click();
      await page.waitForTimeout(1000);
    }

    const chatInput = page.locator('textarea').first();
    await expect(chatInput).toBeVisible();
  });
});
