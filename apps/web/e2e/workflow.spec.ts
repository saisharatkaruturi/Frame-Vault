import { expect, test, type Locator, type Page } from "@playwright/test";
import { createProject, expectAccessible, PASSWORD, register, upload, uniqueEmail } from "./helpers";

const extractedBadge = (page: Page, file: string) =>
  page.getByRole("region", { name: file }).locator(".badge", { hasText: /^Extracted$/ });

/** Press Tab until the target has focus (fails after 25 presses): keyboard-only navigation. */
async function tabTo(page: Page, target: Locator) {
  for (let i = 0; i < 25; i++) {
    if (await target.evaluate((el) => el === document.activeElement)) return;
    await page.keyboard.press("Tab");
  }
  await expect(target).toBeFocused();
}

const TELUGU = "రాము వర్షంలో స్టేషన్‌కి పరుగెత్తాడు.";

test("signed-out visitors are sent to sign in and returned afterwards", async ({ page }) => {
  const email = await register(page, "Returning Writer");
  await page.getByRole("button", { name: "Sign out" }).click();
  await expect(page).toHaveURL(/\/login$/);

  await page.goto("/projects/new");
  await expect(page).toHaveURL(/\/login\?next=%2Fprojects%2Fnew$/);
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password").fill("wrong password, clearly");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByRole("alert").filter({ hasText: "Email or password is incorrect" })).toBeVisible();

  await page.getByLabel("Password").fill(PASSWORD);
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page).toHaveURL(/\/projects\/new$/);
  await expect(page.getByRole("heading", { name: "New project" })).toBeVisible();
});

test("registration explains problems", async ({ page }) => {
  const email = await register(page);
  await page.getByRole("button", { name: "Sign out" }).click();

  await page.goto("/register");
  await page.getByLabel("Your name").fill("Someone");
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password").fill("short");
  await page.getByRole("button", { name: "Create account" }).click();
  await expect(page.getByText("Use at least 12 characters.")).toBeVisible();

  await page.getByLabel("Password").fill(PASSWORD);
  await page.getByRole("button", { name: "Create account" }).click();
  await expect(page.getByRole("alert").filter({ hasText: "An account with this email already exists" })).toBeVisible();
});

test("story workflow: create project, upload DOCX, watch extraction, read the text", async ({ page }) => {
  await register(page);
  await expect(page.getByRole("heading", { name: "Create your first project" })).toBeVisible();
  await expectAccessible(page, "empty dashboard");

  const projectId = await createProject(page, "The Last Train");
  await expect(page.getByRole("navigation", { name: "Project" }).getByRole("heading")).toHaveText("The Last Train");
  await expect(page.getByText("No story uploaded yet.")).toBeVisible();

  await upload(page, "the-last-train.docx");
  await expect(page.getByText("“the-last-train.docx” uploaded. Text extraction has started.")).toBeVisible();
  // The worker picks the job up; the page polls until the extraction finishes.
  await expect(extractedBadge(page, "the-last-train.docx")).toBeVisible();

  const blocks = page.getByRole("list", { name: "Extracted blocks" });
  await expect(blocks.getByRole("listitem")).toHaveCount(12);
  await expect(blocks.getByRole("listitem").first()).toContainText("The Last Train");
  await expect(blocks.getByRole("listitem").first()).toContainText("Heading");
  await expect(page.getByText("Word and text files have no fixed pages, so locations are paragraph numbers."))
    .toBeVisible();
  const telugu = blocks.getByText(TELUGU);
  await expect(telugu).toBeVisible();
  await expect(telugu).toHaveAttribute("lang", "te");
  await expect(blocks.getByText("Café au lait".normalize("NFC"))).toBeVisible();
  await expectAccessible(page, "story with extracted text");

  // The overview reflects the finished upload.
  await page.getByRole("link", { name: "Overview" }).click();
  await expect(page).toHaveURL(new RegExp(`/projects/${projectId}$`));
  await expect(page.getByRole("list", { name: "Pipeline" }).getByText("Done")).toBeVisible();
  await expectAccessible(page, "project overview");
  await page.getByRole("link", { name: "Review extracted text" }).click();
  await expect(page.getByRole("list", { name: "Extracted blocks" }).getByRole("listitem")).toHaveCount(12);

  // The dashboard lists the project.
  await page.getByRole("link", { name: "← All projects" }).click();
  await expect(page.getByRole("link", { name: /The Last Train/ })).toBeVisible();
  await expectAccessible(page, "dashboard with a project");
});

test("PDF keeps page numbers and plain text is accepted", async ({ page }) => {
  await register(page);
  await createProject(page, "Formats", "English");

  await upload(page, "the-last-train.pdf");
  const blocks = page.getByRole("list", { name: "Extracted blocks" });
  await expect(page.getByText("Locations are PDF page numbers.")).toBeVisible();
  await expect(blocks.getByText("Sita waited at the far end of the line.")).toBeVisible();
  await expect(blocks.getByRole("listitem").filter({ hasText: "Sita waited" }).getByText("Page 2")).toBeAttached();

  await upload(page, "story.txt");
  await expect(page.getByText("“story.txt” uploaded. Text extraction has started.")).toBeVisible();
  await expect(extractedBadge(page, "story.txt")).toBeVisible();
  await expect(blocks.getByText(TELUGU)).toBeVisible();

  // Both uploads are listed; switching back shows the PDF again.
  const uploads = page.getByRole("region", { name: "All uploads" });
  await uploads.getByRole("button", { name: /the-last-train\.pdf/ }).click();
  await expect(page.getByText("Locations are PDF page numbers.")).toBeVisible();
});

test("unsafe and unreadable files get clear, honest messages", async ({ page }) => {
  await register(page);
  await createProject(page, "Safety", "English");

  await upload(page, "macro-enabled.docx");
  await expect(page.getByRole("alert").filter({ hasText: "Macro-enabled documents are not accepted" })).toBeVisible();
  await expect(page.getByText("No story uploaded yet.")).toBeVisible(); // nothing was stored
  await expectAccessible(page, "upload rejected");

  await upload(page, "scanned.pdf");
  const panel = page.getByRole("region", { name: "scanned.pdf" });
  await expect(panel.getByText("Needs attention")).toBeVisible();
  await expect(panel).toContainText("Text recognition (OCR) is not available yet");
  // Retrying cannot help an image-only PDF, so it is not offered; the message says what to do instead.
  await expect(panel.getByRole("button", { name: "Retry extraction" })).toHaveCount(0);
  await expect(panel).toContainText("Upload a DOCX, a text PDF or a .txt version instead.");
});

test("a duplicate upload reuses the stored original", async ({ page }) => {
  await register(page);
  await createProject(page, "Twice", "English");
  await upload(page, "story.txt");
  await expect(extractedBadge(page, "story.txt")).toBeVisible();
  await upload(page, "story.txt");
  await expect(page.getByText("is identical to a file already in this project")).toBeVisible();
});

test("project settings can be changed, and deleting needs the typed title", async ({ page }) => {
  await register(page);
  await createProject(page, "Working Title", "English");
  await page.getByRole("link", { name: "Settings" }).click();
  await expectAccessible(page, "project settings");

  await page.getByRole("textbox", { name: "Title", exact: true }).fill("Final Title");
  await page.getByRole("radio", { name: "Indian (base)" }).check();
  await page.getByRole("button", { name: "Save changes" }).click();
  await expect(page.getByText("Settings saved.")).toBeVisible();
  await expect(page.getByRole("navigation", { name: "Project" }).getByRole("heading")).toHaveText("Final Title");

  const del = page.getByRole("button", { name: "Delete project" });
  await expect(del).toBeDisabled();
  await page.getByLabel(/Type the project title to confirm/).fill("Final Titl");
  await expect(del).toBeDisabled();
  await page.getByLabel(/Type the project title to confirm/).fill("Final Title");
  await del.click();
  await expect(page).toHaveURL(/\/projects$/);
  await expect(page.getByRole("heading", { name: "Create your first project" })).toBeVisible();
});

test("keyboard only: sign up, create a project and reach the story page", async ({ page }) => {
  await page.goto("/register");
  await expectAccessible(page, "registration");
  // Focus starts at the top of the document; tab into the form.
  await page.keyboard.press("Tab");
  await expect(page.getByLabel("Your name")).toBeFocused();
  await page.keyboard.type("Keyboard Writer");
  await page.keyboard.press("Tab");
  await page.keyboard.type(uniqueEmail("keys"));
  await page.keyboard.press("Tab");
  await page.keyboard.type(PASSWORD);
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL(/\/projects$/);

  // On a fresh page load the first Tab reaches the skip link.
  await page.reload();
  await expect(page.getByRole("heading", { name: "Create your first project" })).toBeVisible();
  await page.keyboard.press("Tab");
  await expect(page.getByRole("link", { name: "Skip to content" })).toBeFocused();
  await tabTo(page, page.getByRole("link", { name: "New project" }).first());
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL(/\/projects\/new$/);
  await expectAccessible(page, "new project form");
  await tabTo(page, page.getByRole("textbox", { name: "Title", exact: true }));
  await page.keyboard.type("Typed Without A Mouse");
  await page.keyboard.press("Enter"); // submits the form
  await expect(page).toHaveURL(/\/story$/);

  // The file picker is reachable by keyboard and shows a focus ring on its button.
  const picker = page.locator('input[type="file"]').filter({ visible: true });
  await tabTo(page, picker);
  await expect(picker).toBeFocused();
  const outline = await page.getByText("Choose a file").evaluate((el) => getComputedStyle(el).outlineStyle);
  expect(outline).toBe("solid");
});

test("login page is accessible", async ({ page }) => {
  await page.goto("/login");
  await expect(page.getByRole("heading", { name: "Sign in" })).toBeVisible();
  await expectAccessible(page, "login");
});
