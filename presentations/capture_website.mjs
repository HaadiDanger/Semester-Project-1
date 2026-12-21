// Capture the real, anonymous local application. No mocks, logins or data writes.
import { chromium } from "@playwright/test"
import { mkdir, readFile, writeFile } from "node:fs/promises"
import { dirname, join } from "node:path"
import { fileURLToPath } from "node:url"

const root = dirname(fileURLToPath(import.meta.url))
const assets = join(root, "assets")
await mkdir(assets, { recursive: true })
const browser = await chromium.launch({ headless: true })
const context = await browser.newContext({ viewport: { width: 1440, height: 1000 }, deviceScaleFactor: 1, reducedMotion: "reduce" })
const page = await context.newPage()
const errors = []
page.on("pageerror", error => errors.push(error.message))

async function ready() {
  await page.evaluate(() => document.fonts.ready)
  await page.waitForFunction(() => Array.from(document.images).filter(img => img.loading !== "lazy").every(img => img.complete))
  await page.waitForFunction(() => document.getAnimations().every(animation => animation.effect?.getComputedTiming().iterations === Infinity || animation.playState === "finished" || animation.playState === "idle"))
}

async function crop(name, topSelector, bottomSelector, width = 1440, pad = 14) {
  const top = await page.locator(topSelector).first().boundingBox()
  const bottom = await page.locator(bottomSelector).first().boundingBox()
  if (!top || !bottom) throw new Error(`Missing capture boundaries for ${name}`)
  const y = Math.max(0, Math.floor(top.y + await page.evaluate(() => window.scrollY) - pad))
  const end = Math.ceil(bottom.y + bottom.height + await page.evaluate(() => window.scrollY) + pad)
  const clip = { x: 0, y, width, height: end - y }
  // Playwright's clip is in document CSS pixels. Capture past the viewport when needed.
  await page.screenshot({ path: join(assets, `${name}.png`), clip, fullPage: true, animations: "disabled" })
  return { filename: `${name}.png`, clip }
}

const captures = []
try {
  await page.goto("http://127.0.0.1:5173/", { waitUntil: "domcontentloaded" })
  await page.getByText("Development environment", { exact: false }).waitFor()
  await page.locator(".hero-mini[href]").first().waitFor()
  await ready()
  await page.screenshot({ path: join(assets, "home-full.png"), fullPage: true, animations: "disabled" })
  const hero = await page.locator(".hero").boundingBox()
  const homeClip = { x: 0, y: 0, width: 1440, height: Math.ceil(hero.y + hero.height) }
  await page.screenshot({ path: join(assets, "home.png"), clip: homeClip, animations: "disabled" })
  captures.push({ filename: "home.png", url: page.url(), clip: homeClip })

  await page.goto("http://127.0.0.1:5173/discover", { waitUntil: "domcontentloaded" })
  await page.locator(".profile-card").first().waitFor()
  await page.getByText("45 profiles to explore", { exact: true }).waitFor()
  await ready()
  await page.screenshot({ path: join(assets, "discover-full.png"), fullPage: true, animations: "disabled" })
  const firstCards = await page.locator(".profile-card").all()
  // Capture the heading, search/filters and first complete row of profile cards.
  captures.push({ ...await crop("discover", ".development-banner", ".profile-card"), url: page.url(), profile_count: 45, first_row_count: Math.min(4, firstCards.length) })

  await page.goto("http://127.0.0.1:5173/canteen-prices", { waitUntil: "domcontentloaded" })
  await page.locator(".menu-card").first().waitFor()
  const cafeSelect = page.locator(".cafe-selector select")
  const nescafeId = await cafeSelect.locator("option").filter({ hasText: "NESCAFÉ" }).getAttribute("value")
  if (!nescafeId) throw new Error("The saved NESCAFÉ menu is not available")
  await cafeSelect.selectOption(nescafeId)
  await page.getByText("30 items at NESCAFÉ IUST", { exact: true }).waitFor()
  await page.locator(".menu-card").first().scrollIntoViewIfNeeded()
  await ready()
  await page.waitForFunction(() => Array.from(document.querySelectorAll(".menu-card img")).slice(0, 4).every(img => img.complete && img.naturalWidth > 0))
  await page.screenshot({ path: join(assets, "cafe-full.png"), fullPage: true, animations: "disabled" })
  captures.push({ ...await crop("cafe", ".cafe-menu-heading", ".menu-card"), url: page.url(), cafe: "NESCAFÉ IUST", menu_item_count: 30 })

  await page.goto("http://127.0.0.1:5173/canteen-prices?view=compare", { waitUntil: "domcontentloaded" })
  await page.locator(".menu-comparison-card").first().waitFor()
  await page.getByText("3 matching items", { exact: true }).waitFor()
  await page.locator(".menu-comparison-card").first().scrollIntoViewIfNeeded()
  await ready()
  await page.screenshot({ path: join(assets, "comparison-full.png"), fullPage: true, animations: "disabled" })
  const priceEvidence = await page.locator(".menu-comparison-card").evaluateAll(nodes => nodes.map(node => node.innerText))
  captures.push({ ...await crop("comparison", ".comparison-cafe-picker", ".menu-comparison-card"), url: page.url(), matched_item_count: 3, price_evidence: priceEvidence })

  if (errors.length) throw new Error(`The local application reported page errors: ${errors.join("; ")}`)
  const sourcesPath = join(assets, "sources.json")
  const sources = JSON.parse(await readFile(sourcesPath, "utf8"))
  sources.screenshots = { captured_on: "2026-11-16", viewport: "1440 × 1000 CSS pixels", source: "Real local Vite frontend with existing Supabase database; anonymous reads, no mock backend or writes.", motion: "Reduced-motion preference for stable still images; no content changes.", captures, page_errors: errors }
  await writeFile(sourcesPath, JSON.stringify(sources, null, 2), "utf8")
  console.log(JSON.stringify({ captures, page_errors: errors }, null, 2))
} finally {
  await context.close()
  await browser.close()
}
