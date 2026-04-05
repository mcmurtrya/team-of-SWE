import { expect, test } from "@playwright/test";

test("loads app shell (heading, new chat)", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "Team Cursor" })).toBeVisible();
  await expect(
    page.getByText("Threaded chat, workspace tools, optional Cursor Cloud agents"),
  ).toBeVisible();
  await expect(page.getByRole("button", { name: "New chat" })).toBeVisible();
});

test("theme control applies dark mode to document root", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("combobox", { name: "Color theme" }).selectOption("dark");
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
});

test("density control sets compact on document root", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("combobox", { name: "Layout density" }).selectOption("compact");
  await expect(page.locator("html")).toHaveAttribute("data-density", "compact");
});
