// Run against the built site with KLS_GOOGLE_ANALYTICS_ID set.
// Use the real Google SDK but intercept its event requests, so the test sends no visits.
import assert from "node:assert/strict";
import { setTimeout as delay } from "node:timers/promises";

const { chromium } = await import(process.env.PLAYWRIGHT_MODULE || "playwright");
const base = process.env.KLS_BROWSER_TEST_URL || "http://127.0.0.1:4180";
const measurementId = process.env.KLS_GOOGLE_ANALYTICS_ID || "G-W6NEFX21NR";
const browser = await chromium.launch({ headless: true });

try {
  const context = await browser.newContext();
  const tags = [];
  const events = [];
  await context.route("**/*", async (route) => {
    const request = route.request();
    const url = new URL(request.url());
    if (url.hostname === "www.googletagmanager.com" && url.pathname === "/gtag/js") {
      tags.push(url.searchParams.get("id"));
    }
    if (/(^|\.)google-analytics\.com$/.test(url.hostname) && /\/collect$/.test(url.pathname)) {
      const body = new URLSearchParams(request.postData() || "");
      events.push({
        id: url.searchParams.get("tid") || body.get("tid"),
        name: url.searchParams.get("en") || body.get("en"),
      });
      return route.fulfill({ status: 204 });
    }
    if (/(doubleclick|googlesyndication|fundingchoices)/.test(url.hostname)) return route.abort();
    return route.continue();
  });

  const page = await context.newPage();
  await page.goto(base, { waitUntil: "domcontentloaded" });
  await page.getByRole("dialog", { name: "Analytics privacy choice" }).waitFor();
  assert.deepEqual(tags, []);
  assert.deepEqual(events, []);

  await page.getByRole("button", { name: "No thanks" }).click();
  await page.reload({ waitUntil: "domcontentloaded" });
  await page.getByRole("button", { name: "Privacy choices" }).waitFor();
  assert.equal(await page.evaluate(() => localStorage.getItem("kls-analytics-consent")), "denied");
  assert.deepEqual(tags, []);
  assert.deepEqual(events, []);

  await page.getByRole("button", { name: "Privacy choices" }).click();
  await page.getByRole("button", { name: "Allow analytics" }).click();
  const deadline = Date.now() + 10000;
  while (!events.some((event) => event.name === "page_view") && Date.now() < deadline) {
    await delay(100);
  }
  assert.deepEqual(tags, [measurementId]);
  assert.deepEqual(events.filter((event) => event.name === "page_view"), [
    { id: measurementId, name: "page_view" },
  ]);
  assert.equal(await page.evaluate(() => localStorage.getItem("kls-analytics-consent")), "granted");
  console.log("Analytics remained off until opt-in and emitted one page view to the configured ID.");
} finally {
  await browser.close();
}
