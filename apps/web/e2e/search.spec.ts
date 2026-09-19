import { test, expect } from "@playwright/test";

test("homepage renders and can search by text", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: /Find the interface/i })).toBeVisible();
  await page.getByRole("tab", { name: /Describe UI/i }).click();
  await page.getByLabel("Describe the interface").fill("dark analytics dashboard");
  await page.getByRole("button", { name: /Search interfaces/i }).click();
  await expect(page).toHaveURL(/\/search/, { timeout: 30000 });
});

test("upload validation message", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByText("Drop an image here")).toBeVisible();
});

test("extension queryId deep link renders cached results", async ({ page, request }) => {
  const res = await request.post("http://localhost:8000/api/v1/search/text", {
    data: { query: "dark analytics dashboard", top_k: 5 },
  });
  expect(res.ok()).toBeTruthy();
  const body = await res.json();
  await page.goto(`/search?queryId=${body.query_id}&mode=image`);
  await expect(page.getByText(/Detected:/)).toBeVisible({ timeout: 15000 });
});
