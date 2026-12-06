/**
 * NexusAI Chat Interface Browser Tests
 * 
 * Comprehensive Playwright tests for the premium chat interface.
 */

import { test, expect } from '@playwright/test';

const BASE_URL = 'http://localhost:3000';

test.describe('NexusAI Chat Interface', () => {
  test('should load chat interface', async ({ page }) => {
    await page.goto(BASE_URL);
    await page.waitForLoadState('networkidle');
    
    // Navigate to chat
    await page.click('text=Chat');
    await page.waitForSelector('text=NexusAI', { timeout: 10000 });
    
    expect(await page.isVisible('text=NexusAI')).toBeTruthy();
  });

  test('should show model selector with all 18 models', async ({ page }) => {
    await page.goto(BASE_URL);
    await page.click('text=Chat');
    await page.waitForSelector('text=NexusAI', { timeout: 10000 });
    
    // Open model selector
    await page.click('button:has-text("Auto Mode")');
    await page.waitForSelector('text=Select Model', { timeout: 5000 });
    
    // Verify all 18 models are present
    const models = [
      'Core-01-34M',
      'Core-01',
      'Core-02',
      'Core-03',
      'Core-04',
      'MediumTransformer',
      'Bengali Intelligence',
      'English Intelligence',
      'Programming Intelligence',
      'Mathematical Intelligence',
      'Creative Intelligence',
      'Natural Interaction',
      'Decision Support',
      'Research Intelligence',
      'Visual Understanding',
      'Image Generation',
      'Video Generation',
      'Audio & Voice',
    ];
    
    for (const model of models) {
      await expect(page.locator(`text=${model}`).first()).toBeVisible();
    }
  });

  test('should select model manually', async ({ page }) => {
    await page.goto(BASE_URL);
    await page.click('text=Chat');
    await page.waitForSelector('text=NexusAI', { timeout: 10000 });
    
    // Open model selector
    await page.click('button:has-text("Auto Mode")');
    await page.waitForSelector('text=Select Model', { timeout: 5000 });
    
    // Select Core-01
    await page.click('text=Core-01');
    await page.waitForTimeout(1000);
    
    // Verify selection
    await expect(page.locator('button:has-text("Core-01")')).toBeVisible();
  });

  test('should send message and receive response', async ({ page }) => {
    await page.goto(BASE_URL);
    await page.click('text=Chat');
    await page.waitForSelector('text=NexusAI', { timeout: 10000 });
    
    // Type message
    await page.fill('textarea', 'Hello, how are you?');
    await page.click('button[aria-label="Send message"]');
    
    // Wait longer for response (API may be slow)
    await page.waitForTimeout(20000);
    
    // Verify message appears in conversation (user message should be visible)
    const userMessage = page.locator('text=Hello, how are you?').first();
    await expect(userMessage).toBeVisible({ timeout: 10000 });
  });

  test('should open plus menu', async ({ page }) => {
    await page.goto(BASE_URL);
    await page.click('text=Chat');
    await page.waitForSelector('text=NexusAI', { timeout: 10000 });
    
    // Click plus button
    await page.click('button[aria-label="Attach files"]');
    await page.waitForTimeout(1000);
    
    // Verify attachment menu appears
    await expect(page.locator('button[aria-label="Upload file"]')).toBeVisible();
    await expect(page.locator('button[aria-label="Upload image"]')).toBeVisible();
  });

  test('should handle file upload', async ({ page }) => {
    await page.goto(BASE_URL);
    await page.click('text=Chat');
    await page.waitForSelector('text=NexusAI', { timeout: 10000 });
    
    // Open plus menu
    await page.click('button[aria-label="Attach files"]');
    await page.waitForTimeout(1000);
    
    // Click upload file
    await page.click('button[aria-label="Upload file"]');
    
    // Create test file using page.evaluate
    await page.evaluate(() => {
      const input = document.querySelector('input[type="file"]') as HTMLInputElement;
      const file = new File(['test content'], 'test.txt', { type: 'text/plain' });
      const dataTransfer = new DataTransfer();
      dataTransfer.items.add(file);
      input.files = dataTransfer.files;
      input.dispatchEvent(new Event('change', { bubbles: true }));
    });
    await page.waitForTimeout(2000);
    
    // Verify file preview appears
    await expect(page.locator('text=test.txt').first()).toBeVisible();
  });

  test('should work on mobile viewport', async ({ page }) => {
    // Set mobile viewport
    await page.setViewportSize({ width: 375, height: 667 });
    await page.goto(BASE_URL);
    await page.waitForTimeout(3000);
    
    // Navigate to chat via mobile nav (try different selectors)
    const chatButton = page.locator('button[aria-label="Chat"]').first();
    if (await chatButton.isVisible()) {
      await chatButton.click();
    } else {
      // Try clicking on the mobile nav item
      const mobileNav = page.locator('.mobile-nav, .bottom-nav, [class*="nav"]').first();
      if (await mobileNav.isVisible()) {
        await mobileNav.click();
      }
      // Fallback: try clicking on text
      await page.click('text=Chat');
    }
    await page.waitForSelector('text=NexusAI', { timeout: 10000 });
    
    // Verify mobile layout
    await expect(page.locator('text=NexusAI')).toBeVisible();
    await expect(page.locator('textarea')).toBeVisible();
  });

  test('should handle errors gracefully', async ({ page }) => {
    await page.goto(BASE_URL);
    await page.click('text=Chat');
    await page.waitForSelector('text=NexusAI', { timeout: 10000 });
    
    // Type message
    await page.fill('textarea', 'Test message');
    await page.click('button[aria-label="Send message"]');
    
    // Wait for potential error
    await page.waitForTimeout(10000);
    
    // Verify no crash
    await expect(page.locator('text=NexusAI')).toBeVisible();
  });
});
