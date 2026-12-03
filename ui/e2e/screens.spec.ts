import { test } from "@playwright/test";

/* Manual visual check: SCREENS=1 pnpm e2e screens  -> test-results/screens/*.png */
const PAGES = ["/", "/console?preset=HI-F", "/calls", "/matrix", "/prompt", "/variables", "/_kit"];

for (const theme of ["dark", "light"] as const) {
  for (const p of PAGES) {
    test(`screen ${theme} ${p}`, async ({ page }) => {
      test.skip(!process.env.SCREENS, "set SCREENS=1");
      await page.addInitScript((t) => localStorage.setItem("aangan-console-ui", JSON.stringify({ state: { theme: t, pageSize: 25, collapsed: {} }, version: 0 })), theme);
      await page.goto(p);
      await page.waitForLoadState("networkidle");
      await page.waitForTimeout(300);
      const name = p.replace(/[/?=]/g, "_") || "_";
      await page.screenshot({ path: `test-results/screens/${theme}${name}.png` });
    });
  }
}
