import { test, expect } from '@playwright/test';

test('Check authentication and localStorage state', async ({ page }) => {
  await page.goto('http://localhost:3000');
  await page.waitForTimeout(3000);

  // Check for sign in button
  const signInButton = page.getByRole('button', { name: /sign in/i });
  const hasSignInButton = (await signInButton.count()) > 0;
  console.log('Has Sign In button:', hasSignInButton);

  // Check for sign out button
  const signOutButton = page.getByRole('button', { name: /sign out/i });
  const hasSignOutButton = (await signOutButton.count()) > 0;
  console.log('Has Sign Out button:', hasSignOutButton);

  // Check localStorage keys
  const localStorageKeys = await page.evaluate(() => {
    return Object.keys(localStorage);
  });
  console.log('LocalStorage keys:', localStorageKeys);

  // Check all localStorage values
  const localStorageValues = await page.evaluate(() => {
    const values: Record<string, string> = {};
    for (let i = 0; i < localStorage.length; i++) {
      const key = localStorage.key(i);
      if (key) {
        values[key] = localStorage.getItem(key) || '';
      }
    }
    return values;
  });
  console.log('LocalStorage values:', JSON.stringify(localStorageValues, null, 2));

  // Check cookies
  const cookies = await page.context().cookies();
  console.log('Cookies:', JSON.stringify(cookies, null, 2));

  // Check page title
  const title = await page.title();
  console.log('Page title:', title);

  // Check URL
  console.log('Current URL:', page.url());
});
