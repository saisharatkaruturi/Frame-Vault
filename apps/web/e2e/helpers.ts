import path from "node:path";
import AxeBuilder from "@axe-core/playwright";
import { expect, type Page } from "@playwright/test";

export const PASSWORD = "a very long test password";
export const fixture = (name: string) => path.join(__dirname, ".fixtures", name);

export function uniqueEmail(tag: string): string {
  return `${tag}.${Date.now()}.${Math.random().toString(36).slice(2, 8)}@example.com`;
}

export async function register(page: Page, name = "Asha Writer", email = uniqueEmail("writer")): Promise<string> {
  await page.goto("/register");
  await page.getByLabel("Your name").fill(name);
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password").fill(PASSWORD);
  await page.getByRole("button", { name: "Create account" }).click();
  await expect(page).toHaveURL(/\/projects$/);
  return email;
}

export async function createProject(page: Page, title: string, language = "Telugu"): Promise<string> {
  await page.goto("/projects/new");
  await page.getByRole("textbox", { name: "Title", exact: true }).fill(title);
  await page.getByLabel("Story language").selectOption({ label: language });
  await page.getByRole("button", { name: "Create project" }).click();
  await expect(page).toHaveURL(/\/projects\/[0-9a-f-]+\/story$/);
  return page.url().match(/projects\/([0-9a-f-]+)/)![1];
}

export async function upload(page: Page, file: string) {
  await page.locator('input[type="file"]').filter({ visible: true }).setInputFiles(fixture(file));
}

/** WCAG 2.2 A/AA checks with axe-core. Any violation fails the test, with a readable summary. */
export async function expectAccessible(page: Page, label: string) {
  const results = await new AxeBuilder({ page })
    .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"])
    .analyze();
  const summary = results.violations.map((v) =>
    `${v.id} (${v.impact}): ${v.help}\n  ${v.nodes.map((n) => n.target.join(" ")).join("\n  ")}`);
  expect(summary, `accessibility violations on ${label}`).toEqual([]);
}
