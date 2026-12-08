import path from "node:path";
import { defineConfig, devices } from "@playwright/test";

// Browser end-to-end tests run against the real stack: FastAPI + job worker on a dedicated,
// freshly reset `framevault_e2e` database (services/api/scripts/e2e_server.py), and a
// production build of this app. Nothing is mocked.
const WEB_PORT = 3100;
const API_PORT = 8100;
const apiDir = path.resolve(__dirname, "../../services/api");
const python = path.join(apiDir, ".venv", process.platform === "win32" ? "Scripts/python.exe" : "bin/python");

export default defineConfig({
  testDir: "e2e",
  fullyParallel: false,
  workers: 1,
  retries: 0,
  timeout: 60_000,
  expect: { timeout: 15_000 },
  reporter: [["list"], ["html", { open: "never", outputFolder: "playwright-report" }]],
  use: {
    baseURL: `http://localhost:${WEB_PORT}`,
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
  },
  projects: [{ name: "chromium", use: { ...devices["Desktop Chrome"] } }],
  webServer: [
    {
      command: `"${python}" scripts/e2e_server.py --port ${API_PORT} --origin http://localhost:${WEB_PORT}`,
      cwd: apiDir,
      url: `http://127.0.0.1:${API_PORT}/healthz`,
      timeout: 120_000,
      reuseExistingServer: false,
      stdout: "pipe",
    },
    {
      command: `npm run build && npx next start -p ${WEB_PORT}`,
      url: `http://localhost:${WEB_PORT}/login`,
      env: { FV_API_ORIGIN: `http://127.0.0.1:${API_PORT}`, FV_NEXT_DIST_DIR: ".next-e2e" },
      timeout: 300_000,
      reuseExistingServer: false,
    },
  ],
});
