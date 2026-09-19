import { defineConfig, devices } from "@playwright/test";
import path from "path";

export default defineConfig({
  testDir: "./e2e",
  use: { baseURL: "http://localhost:3000", trace: "on-first-retry" },
  projects: [{ name: "chromium", use: { ...devices["Desktop Chrome"] } }],
  webServer: [
    {
      // Demo API (mock AI, seeded index). Same invocation as `pnpm dev:api`.
      command: "python -m uvicorn app.main:app --port 8000 --app-dir apps/api",
      port: 8000,
      reuseExistingServer: true,
      cwd: path.resolve(__dirname, "../.."),
    },
    { command: "npm run dev", port: 3000, reuseExistingServer: true, cwd: __dirname },
  ],
});
