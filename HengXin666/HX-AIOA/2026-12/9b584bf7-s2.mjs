import { chromium } from "playwright";
// node s2.mjs <query> <out> [w] [h] [action]
const [q, out, w = "1440", h = "960", action = ""] = process.argv.slice(2);
const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: 1, reducedMotion: "reduce" });
await p.clock.setFixedTime(new Date("2026-12-27T04:00:00+08:00"));
p.on("pageerror", (e) => console.error("PAGEERR", e.message));
await p.goto(`http://127.0.0.1:5741/?mock=ui25810&${q}`, { waitUntil: "load", timeout: 120000 });
for (let i = 0; i < 45; i++) { await p.waitForTimeout(2000); if (await p.evaluate(() => document.querySelectorAll("[data-topic-kind]").length >= 4)) break; }
await p.waitForTimeout(2500);
if (action === "people") await p.click("[data-header-people]");
if (action === "more") await p.click("[data-topic-more] >> nth=-1");
if (action === "errors") await p.click("[data-agent-fail-pill]");
if (action === "work") await p.click("[data-agent-rail-pill]");
if (action) await p.waitForTimeout(900);
await p.screenshot({ path: out });
await b.close(); console.log("ok", out);
