import { expect, test } from "@playwright/test";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";

/* DoD-19 smoke. A recorded Hindi call is injected via route interception so the recording player and
   Devanagari rendering are exercised even before WS-10/11 produce real links. */
const calls = JSON.parse(readFileSync(resolve(process.cwd(), "public/data/calls.json"), "utf8"));
const recorded = calls.map((c: Record<string, unknown>) =>
  c.lc_id === "LC-06"
    ? { ...c, scenario: "T-22a + T-28c", status: "recorded", exit_actual: "X-DQ{agri}", date: "2026-12-03", recording_url: "https://example.org/lc06.mp3", transcript_url: "https://example.org/lc06.txt" }
    : c,
);

test.beforeEach(async ({ page }) => {
  await page.route("**/data/calls.json", (r) => r.fulfill({ json: recorded }));
});

test("overview → calls → call detail with player and Devanagari", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "Overview" })).toBeVisible();
  await expect(page.getByText(/rows pass/)).toBeVisible();
  await page.getByRole("navigation", { name: "Primary" }).getByRole("link", { name: "Calls" }).click();
  await expect(page.getByRole("table", { name: "Live calls" })).toBeVisible();
  await page.getByRole("row", { name: /LC-06/ }).click();
  await expect(page).toHaveURL(/\/calls\/LC-06$/);
  await expect(page.locator("audio")).toHaveAttribute("src", "https://example.org/lc06.mp3");
  const hi = page.locator('[lang="hi"]', { hasText: "ढाई" });
  await expect(hi).toBeVisible();
  const font = await hi.evaluate((el) => getComputedStyle(el).fontFamily);
  expect(font).toContain("Noto Sans Devanagari");
});

test("console: preset binding → rendered prompt", async ({ page }) => {
  await page.goto("/console?preset=HI-M");
  await expect(page.getByRole("heading", { name: "Console" })).toBeVisible();
  await expect(page.getByText("Rohit").first()).toBeVisible();
  await page.getByLabel("Preset").selectOption("empty");
  await expect(page).toHaveURL(/preset=empty/);
  await expect(page.getByText("(empty → fallback)").first()).toBeVisible();
  await page.getByRole("tab", { name: "bolna" }).click();
  await expect(page.getByRole("tabpanel")).toContainText("{agent_name}");
  await page.getByLabel("Paste transcript").fill("Agent: Thank you. A senior loan expert will call you back shortly.\nAgent: Any other question?");
  await expect(page.getByText("X-HANDOFF").first()).toBeVisible();
  await expect(page.getByText("question after exit")).toBeVisible();
});

test("matrix filters are URL-synced; theme persists; palette opens", async ({ page }) => {
  await page.goto("/matrix");
  await page.getByLabel("Filter rows").fill("T-21");
  await expect(page).toHaveURL(/q=T-21/);
  await expect(page.getByRole("row", { name: /T-21/ })).toBeVisible();
  await page.reload();
  await expect(page.getByLabel("Filter rows")).toHaveValue("T-21");
  await page.getByRole("button", { name: "Toggle theme" }).click();
  const theme = await page.evaluate(() => document.documentElement.dataset.theme);
  await page.reload();
  expect(await page.evaluate(() => document.documentElement.dataset.theme)).toBe(theme);
  await page.keyboard.press("Control+k");
  await expect(page.getByPlaceholder(/Jump to a page/)).toBeVisible();
  await page.keyboard.press("Escape");
});

test("invalid data → error banner, no partial render", async ({ page }) => {
  await page.route("**/data/matrix.json", (r) => r.fulfill({ json: [{ id: "T-1" }] }));
  await page.goto("/matrix");
  await expect(page.getByRole("alert")).toContainText("matrix.json");
  await expect(page.getByRole("table")).toHaveCount(0);
});
