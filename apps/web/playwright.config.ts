import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "./tests/e2e",
  timeout: 30_000,
  use: {
    baseURL: "http://127.0.0.1:3000",
    headless: true
  },
  webServer: {
    command: "cmd /c \"if exist .next rmdir /s /q .next && npm run build && npm run start -- --hostname 127.0.0.1 --port 3000\"",
    url: "http://127.0.0.1:3000",
    reuseExistingServer: true,
    timeout: 180_000
  }
});
