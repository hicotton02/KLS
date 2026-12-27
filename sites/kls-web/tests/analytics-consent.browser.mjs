// Run against the built site with KLS_GOOGLE_ANALYTICS_ID set.
// Use the real Google SDK but intercept its event requests, so the test sends no visits.
import assert from "node:assert/strict";
import { setTimeout as delay } from "node:timers/promises";

const { chromium } = await import(process.env.PLAYWRIGHT_MODULE || "playwright");
const base = process.env.KLS_BROWSER_TEST_URL || "http://127.0.0.1:4180";
const measurementId = process.env.KLS_GOOGLE_ANALYTICS_ID || "G-W6NEFX21NR";
const browser = await chromium.launch({ headless: true });
const usMode = process.env.KLS_US_ANALYTICS_DEFAULT === "true";

try {
  const context = await browser.newContext();
  const tags = [];
  const events = [];
  let policy = { us_default: false, blocked: false };
  await context.route("**/*", async (route) => {
    const request = route.request();
    const url = new URL(request.url());
    if (url.pathname === "/api/analytics-policy") return route.fulfill({ json: policy });
    if (url.hostname === "www.googletagmanager.com" && url.pathname === "/gtag/js") {
      tags.push(url.searchParams.get("id"));
    }
    if (/(^|\.)google-analytics\.com$/.test(url.hostname) && /\/collect$/.test(url.pathname)) {
      const body = new URLSearchParams(request.postData() || "");
      events.push({
        id: url.searchParams.get("tid") || body.get("tid"),
        name: url.searchParams.get("en") || body.get("en"),
        nonpersonalized: url.searchParams.get("npa") || body.get("npa"),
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
  async function expectFirstView() {
    const deadline = Date.now() + 10000;
    while (!events.some((event) => event.name === "page_view") && Date.now() < deadline) {
      await delay(100);
    }
    assert.deepEqual(tags, [measurementId]);
    assert.deepEqual(events.filter((event) => event.name === "page_view"), [
      { id: measurementId, name: "page_view", nonpersonalized: "1" },
    ]);
  }
  await expectFirstView();
  assert.equal(await page.evaluate(() => localStorage.getItem("kls-analytics-consent")), "granted");
  console.log("Analytics remained off until opt-in and emitted one page view to the configured ID.");

  if (usMode) {
    await page.evaluate(() => localStorage.removeItem("kls-analytics-consent"));
    tags.length = events.length = 0;
    policy = { us_default: true, blocked: false };
    await page.reload({ waitUntil: "domcontentloaded" });
    await expectFirstView();
    assert.equal(await page.getByRole("dialog", { name: "Analytics privacy choice" }).count(), 0);
    assert.equal(await page.evaluate(() => localStorage.getItem("kls-analytics-consent")), null);

    await page.getByRole("button", { name: "Privacy choices" }).click();
    await page.getByRole("button", { name: "Turn off analytics" }).click();
    assert.equal(await page.evaluate((id) => window[`ga-disable-${id}`], measurementId), true);
    tags.length = events.length = 0;
    await page.reload({ waitUntil: "domcontentloaded" });
    await page.getByRole("button", { name: "Privacy choices" }).waitFor();
    assert.deepEqual(tags, []);
    assert.deepEqual(events, []);

    await page.evaluate(() => localStorage.setItem("kls-analytics-consent", "granted"));
    policy = { us_default: false, blocked: true };
    const policyResponse = page.waitForResponse((response) => new URL(response.url()).pathname === "/api/analytics-policy");
    await page.reload({ waitUntil: "domcontentloaded" });
    await policyResponse;
    await delay(300);
    assert.deepEqual(tags, []);
    assert.deepEqual(events, []);
    assert.equal(await page.getByRole("dialog", { name: "Analytics privacy choice" }).count(), 0);
    console.log("U.S. default, saved opt-out, and Global Privacy Control passed without sending test traffic.");
  }
} finally {
  await browser.close();
}
