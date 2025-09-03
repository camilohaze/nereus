
import { test, expect } from '@playwright/test'

test('UI loads and shows title', async ({ page }) => {
  await page.goto(process.env.BASE_URL || 'http://localhost:5173')
  await expect(page.locator('text=Nereus UI')).toBeVisible()
})
