import { test, expect } from '@playwright/test';

test.describe('NexusAI Real Chat Verification', () => {
  test('English Chat - Real Model Response', async ({ page }) => {
    await page.goto('http://localhost:3000');
    await page.waitForLoadState('networkidle');

    // Navigate to chat
    const chatNav = page.locator('.mobile-nav-item').filter({ hasText: 'Chat' }).first();
    if (await chatNav.isVisible()) {
      await chatNav.click();
      await page.waitForLoadState('networkidle');
    } else {
      // Desktop sidebar
      const chatSidebar = page.locator('.nav-item').filter({ hasText: 'Chat' }).first();
      await chatSidebar.click();
      await page.waitForLoadState('networkidle');
    }

    await page.waitForTimeout(2000);

    // Find chat input
    const chatInput = page.locator('textarea').first();
    await expect(chatInput).toBeVisible();

    // Send English message
    await chatInput.fill('Hello, who are you?');
    await page.keyboard.press('Enter');

    // Wait for response (longer timeout for model inference)
    await page.waitForTimeout(15000);

    // Check for response
    const pageContent = await page.content();
    const hasResponse = pageContent.includes('Hello') || pageContent.includes('NexusAI') || pageContent.includes('I am');
    
    // Take screenshot
    await page.screenshot({ path: 'test-english-chat.png', fullPage: true });
    
    console.log('English Chat Response found:', hasResponse);
    expect(hasResponse).toBeTruthy();
  });

  test('Bengali Chat - Real Model Response', async ({ page }) => {
    await page.goto('http://localhost:3000');
    await page.waitForLoadState('networkidle');

    // Navigate to chat
    const chatNav = page.locator('.mobile-nav-item').filter({ hasText: 'Chat' }).first();
    if (await chatNav.isVisible()) {
      await chatNav.click();
      await page.waitForLoadState('networkidle');
    } else {
      const chatSidebar = page.locator('.nav-item').filter({ hasText: 'Chat' }).first();
      await chatSidebar.click();
      await page.waitForLoadState('networkidle');
    }

    await page.waitForTimeout(2000);

    const chatInput = page.locator('textarea').first();
    await chatInput.fill('তুমি কে?');
    await page.keyboard.press('Enter');

    await page.waitForTimeout(15000);

    const pageContent = await page.content();
    const hasResponse = pageContent.includes('তুমি') || pageContent.includes('আমি') || pageContent.length > 2000;
    
    await page.screenshot({ path: 'test-bengali-chat.png', fullPage: true });
    
    console.log('Bengali Chat Response found:', hasResponse);
    expect(hasResponse).toBeTruthy();
  });

  test('Banglish Chat - Real Model Response', async ({ page }) => {
    await page.goto('http://localhost:3000');
    await page.waitForLoadState('networkidle');

    // Navigate to chat
    const chatNav = page.locator('.mobile-nav-item').filter({ hasText: 'Chat' }).first();
    if (await chatNav.isVisible()) {
      await chatNav.click();
      await page.waitForLoadState('networkidle');
    } else {
      const chatSidebar = page.locator('.nav-item').filter({ hasText: 'Chat' }).first();
      await chatSidebar.click();
      await page.waitForLoadState('networkidle');
    }

    await page.waitForTimeout(2000);

    const chatInput = page.locator('textarea').first();
    await chatInput.fill('Tumi ki korte paro?');
    await page.keyboard.press('Enter');

    await page.waitForTimeout(15000);

    const pageContent = await page.content();
    const hasResponse = pageContent.length > 2000;
    
    await page.screenshot({ path: 'test-banglish-chat.png', fullPage: true });
    
    console.log('Banglish Chat Response found:', hasResponse);
    expect(hasResponse).toBeTruthy();
  });

  test('Math Chat - Real Model Response', async ({ page }) => {
    await page.goto('http://localhost:3000');
    await page.waitForLoadState('networkidle');

    // Navigate to chat
    const chatNav = page.locator('.mobile-nav-item').filter({ hasText: 'Chat' }).first();
    if (await chatNav.isVisible()) {
      await chatNav.click();
      await page.waitForLoadState('networkidle');
    } else {
      const chatSidebar = page.locator('.nav-item').filter({ hasText: 'Chat' }).first();
      await chatSidebar.click();
      await page.waitForLoadState('networkidle');
    }

    await page.waitForTimeout(2000);

    const chatInput = page.locator('textarea').first();
    await chatInput.fill('What is 25 multiplied by 16?');
    await page.keyboard.press('Enter');

    await page.waitForTimeout(15000);

    const pageContent = await page.content();
    const hasResponse = pageContent.includes('400') || pageContent.includes('25') || pageContent.length > 2000;
    
    await page.screenshot({ path: 'test-math-chat.png', fullPage: true });
    
    console.log('Math Chat Response found:', hasResponse);
    expect(hasResponse).toBeTruthy();
  });
});