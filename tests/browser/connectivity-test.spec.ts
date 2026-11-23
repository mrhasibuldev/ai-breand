import { test, expect } from '@playwright/test';

test('Simple connectivity test', async ({ page }) => {
  console.log('Starting connectivity test...');
  console.log('Base URL:', process.env.BASE_URL || 'http://localhost:3000');

  try {
    await page.goto('http://localhost:3000', { timeout: 10000 });
    console.log('Successfully navigated to localhost:3000');

    const title = await page.title();
    console.log('Page title:', title);

    expect(page.url()).toContain('localhost:3000');
    console.log('Test passed');
  } catch (error) {
    console.error('Test failed with error:', error);
    throw error;
  }
});
