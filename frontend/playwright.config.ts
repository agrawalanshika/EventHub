import { defineConfig } from "@playwright/test";
if (!process.env.E2E_PASSWORD)
  throw Error("Run uv run python -m app.browser_test from backend");
const web = "http://127.0.0.1:3191";
export default defineConfig({
  testDir: "e2e",
  timeout: 150000,
  expect: { timeout: 15000 },
  workers: 1,
  reporter: "list",
  use: {
    actionTimeout: 12000,
    baseURL: web,
    channel: "chrome",
    reducedMotion: "reduce",
  },
  webServer: [
    {
      command:
        (process.platform === "win32"
          ? ".venv\\Scripts\\python.exe"
          : ".venv/bin/python") +
        " -m uvicorn app.main:app --host 127.0.0.1 --port 8191 --no-access-log",
      cwd: "../backend",
      url: "http://127.0.0.1:8191/ready",
      timeout: 90000,
    },
    {
      command:
        "node node_modules/next/dist/bin/next start -H 127.0.0.1 -p 3191",
      url: web,
      env: { API_BASE_URL: "http://127.0.0.1:8191/api" },
    },
  ],
});
