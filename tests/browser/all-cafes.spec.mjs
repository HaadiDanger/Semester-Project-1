import { test, expect } from "@playwright/test"
import { readFile } from "node:fs/promises"
import { createBrowserBackend } from "./backend.mjs"
import { createCafeMenuImportSQL, loadCafeMenu } from "../../scripts/lib/cafe-menu-import.mjs"
import { createCafePhotoUpdateSQL, loadCafePhotoUpdate } from "../../scripts/lib/cafe-photo-update.mjs"
import { settleCards } from "./design.mjs"

const cafes = ["nescafe-iust", "brew-and-brink", "kooks-pizzeria", "ambrosia", "nunkun-canteen", "tasty-delights", "food-lounge", "grub-tub", "wasturwan"]
const restaurantNames = ["KOOKS PIZZERIA", "AMBROSIA", "NUNKUN CANTEEN", "TASTY DELIGHTS", "FOOD LOUNGE", "GRUB TUB", "WASTURWAN CAFE"]

let backend
test.beforeAll(async () => {
  backend = await createBrowserBackend()
  const instanceId = (await backend.db.query("select instance_id from private.instance_config")).rows[0].instance_id
  for (const key of cafes) await backend.db.exec(createCafeMenuImportSQL({ ...await loadCafeMenu(key), instanceId }))
  await backend.db.exec(createCafePhotoUpdateSQL({ ...await loadCafePhotoUpdate("nescafe-hot-drink-cups"), instanceId }))
  for (const key of ["nescafe-iust-storefront-cover", "wasturwan-storefront-cover", "nunkun-canteen-storefront-cover", "brew-and-brink-storefront-cover"]) {
    await backend.db.exec(createCafePhotoUpdateSQL({ ...await loadCafePhotoUpdate(key), instanceId }))
  }
})
test.afterAll(async () => { await backend?.close() })
test.beforeEach(async ({ context, page }) => {
  backend.errors.length = 0
  await backend.attach(context)
  page.on("pageerror", error => backend.errors.push(error.message))
})
test.afterEach(() => { expect(backend.errors).toEqual([]) })

async function settled(page) {
  await expect(page.locator(".loading-state")).toHaveCount(0)
  await expect(page.locator("#main-content > div")).toHaveCSS("opacity", "1")
  await page.evaluate(() => document.fonts.ready)
}

for (const width of [360, 1440]) {
  test(`[mocked API] all nine menus are searchable and filterable in the café directory at ${width}px`, async ({ page }) => {
    await page.setViewportSize({ width, height: 1000 })
    await page.goto("/cafes")
    await settled(page)
    await expect(page.getByRole("heading", { name: "Every campus café, one menu search.", exact: true })).toBeVisible()
    await expect(page.locator(".cafe-directory-card")).toHaveCount(9)
    for (const name of restaurantNames) await expect(page.locator(".cafe-directory")).toContainText(name)
    await expect(page.locator(".results-meta [role=status]")).toHaveText("478 items across all cafés")
    await expect(page.locator(".menu-card")).toHaveCount(36)
    expect(await page.evaluate(() => document.documentElement.scrollWidth - innerWidth)).toBeLessThanOrEqual(1)

    await page.locator(".cafe-selector select").selectOption({ label: "AMBROSIA · 60 items" })
    await expect(page.locator(".results-meta [role=status]")).toHaveText("60 items at AMBROSIA")
    await expect(page.locator(".cafe-directory-card.is-selected")).toContainText("AMBROSIA")
    await expect(page.locator(".menu-card-cafe")).toHaveCount(36)
    await page.locator(".cafe-selector select").selectOption({ label: "All cafés · 478 items" })
    await expect(page.locator(".results-meta [role=status]")).toHaveText("478 items across all cafés")

    await page.getByRole("searchbox", { name: "Search café menu" }).fill("Kanti")
    await expect(page.locator(".results-meta [role=status]")).toHaveText("8 items across all cafés")
    await expect(page.locator(".menu-card")).toHaveCount(8)
    await expect(page.locator(".menu-photo-placeholder")).toHaveCount(7)
    for (const placeholder of await page.locator(".menu-photo-placeholder").all()) await expect(placeholder).toContainText("Accurate photo pending")
    const kanti = page.locator(".menu-card").filter({ has: page.getByRole("heading", { name: "Chicken Kanti", exact: true }) })
    await expect(kanti).toHaveCount(3)
    for (const card of await kanti.all()) await expect(card.locator(".menu-card-options li")).toHaveCount(2)
    await page.getByRole("searchbox", { name: "Search café menu" }).fill("Double Cheese")
    await expect(page.locator(".results-meta [role=status]")).toHaveText("2 items across all cafés")
    await expect(page.locator(".menu-card")).toHaveCount(2)
    await expect(page.locator(".menu-card .menu-verify-badge")).toHaveCount(2)
    await expect.poll(() => page.locator(".menu-card img").evaluateAll(images => images.length === 2 && images.every(image => image.complete && image.naturalWidth > 0))).toBe(true)

    await page.getByRole("button", { name: "Clear filters", exact: true }).click()
    await page.getByRole("button", { name: "₹50 & under", exact: true }).click()
    await expect(page.locator(".results-meta [role=status]")).toContainText("items across all cafés")
    await page.getByLabel("Sort by").selectOption("lowest")
    await expect.poll(async () => {
      const prices = await page.locator(".menu-card-price").allTextContents()
      const amounts = prices.map(text => Number(text.match(/\d+(?:\.\d+)?/)?.[0]))
      return amounts.length > 0 && amounts.every(amount => Number.isFinite(amount) && amount <= 50) && amounts.every((amount, index) => index === 0 || amounts[index - 1] <= amount)
    }).toBe(true)
    await page.reload()
    await expect(page.locator(".menu-card-price").first()).toHaveText("₹5")
    expect(await page.evaluate(() => document.documentElement.scrollWidth - innerWidth)).toBeLessThanOrEqual(1)
    await settleCards(page)
  })
}

test("[mocked API] restaurant profiles preserve duplicates, non-fixed wording, flags and placeholders; every local menu photo loads", async ({ page }) => {
  await page.goto("/cafes/kooks-pizzeria")
  await settled(page)
  await expect(page.getByRole("heading", { name: "KOOKS PIZZERIA", level: 2, exact: true })).toBeVisible()
  await expect(page.locator(".cafe-facts")).toContainText("98")
  await expect(page.locator(".cafe-verification-summary")).toHaveText("11 items need counter verification.")
  await page.getByRole("searchbox", { name: "Search café menu" }).fill("Double Cheese")
  await expect(page.locator(".results-meta [role=status]")).toHaveText("2 items at KOOKS PIZZERIA")
  await expect(page.locator(".menu-card-price")).toHaveText(["₹180", "₹160"])
  await expect(page.locator(".menu-card .menu-verify-badge")).toHaveCount(2)
  await page.getByRole("searchbox", { name: "Search café menu" }).fill("Veggie Town")
  await expect(page.locator(".results-meta [role=status]")).toHaveText("1 item at KOOKS PIZZERIA")
  await expect(page.locator(".menu-card")).toHaveCount(1)
  await expect(page.locator(".menu-card-price")).toHaveText("₹200–₹470")
  await expect(page.locator(".menu-card-options li")).toHaveCount(6)
  await expect(page.locator(".menu-card-option-label")).toHaveText(["Regular", "Medium", "Large", "Regular", "Medium", "Large"])
  await expect(page.locator(".menu-card-option-price")).toHaveText(["₹200", "₹300", "₹400", "₹270", "₹370", "₹470"])
  await page.getByRole("searchbox", { name: "Search café menu" }).fill("Extra Cheese")
  await expect(page.locator(".results-meta [role=status]")).toHaveText("1 item at KOOKS PIZZERIA")
  await expect(page.locator(".menu-card-price")).toHaveText("Additional charge")
  await expect(page.locator(".menu-card-note")).toContainText("no amount was stated")

  await page.goto("/cafes/ambrosia")
  await settled(page)
  await expect(page.getByRole("heading", { name: "AMBROSIA", level: 2, exact: true })).toBeVisible()
  await page.getByRole("searchbox", { name: "Search café menu" }).fill("Kanti")
  await expect(page.locator(".results-meta [role=status]")).toHaveText("2 items at AMBROSIA")
  await expect(page.locator(".menu-photo-placeholder")).toHaveCount(2)

  await page.goto("/cafes/nunkun-canteen")
  await settled(page)
  await expect(page.locator(".cafe-cover > img")).toHaveAttribute("src", "/images/nunkun-canteen/storefront.webp")
  await expect(page.locator(".cafe-cover figcaption")).not.toContainText("Café photograph")
  await expect(page.locator(".cafe-cover .menu-photo-credit")).toBeVisible()
  await page.getByRole("searchbox", { name: "Search café menu" }).fill("Packed items")
  await expect(page.locator(".results-meta [role=status]")).toHaveText("1 item at NUNKUN CANTEEN")
  await expect(page.locator(".menu-card-price")).toHaveText("As per MRP")
  await expect(page.locator(".menu-photo-placeholder")).toHaveCount(1)

  await page.goto("/cafes/food-lounge")
  await settled(page)
  await page.getByRole("searchbox", { name: "Search café menu" }).fill("Free Peri Peri")
  await expect(page.locator(".results-meta [role=status]")).toHaveText("1 item at FOOD LOUNGE")
  await expect(page.locator(".menu-card-price")).toHaveText("On orders above ₹1000.")
  await expect(page.locator(".menu-card-note")).toContainText("Only the stated condition was supplied")
  await expect(page.locator(".menu-card img")).toHaveAttribute("src", "/images/menu/piri-piri-fries.webp")

  await page.goto("/cafes/grub-tub")
  await settled(page)
  await page.getByRole("searchbox", { name: "Search café menu" }).fill("Simple Fries")
  await expect(page.locator(".results-meta [role=status]")).toHaveText("1 item at GRUB TUB")
  await expect(page.locator(".menu-card")).toHaveCount(1)
  await expect(page.locator(".menu-card-price")).toHaveText("₹99–₹149")
  await expect(page.locator(".menu-card .menu-verify-badge")).toHaveCount(1)
  await expect(page.locator(".menu-card-option-label")).toHaveText(["Listing 1", "Listing 2"])
  await expect(page.locator(".menu-card-option-price")).toHaveText(["₹99", "₹149"])

  await page.goto("/cafes/nescafe-iust")
  await settled(page)
  await expect(page.getByRole("heading", { name: "NESCAFÉ IUST", level: 2, exact: true })).toBeVisible()
  await expect(page.locator(".cafe-cover > img")).toHaveAttribute("src", "/images/nescafe-iust/storefront.webp")
  await expect(page.locator(".cafe-cover figcaption")).not.toContainText("Café photograph")
  await expect(page.locator(".cafe-cover .menu-photo-credit")).toBeVisible()
  await expect(page.locator(".menu-card")).toHaveCount(30)

  await page.goto("/cafes/brew-and-brink")
  await settled(page)
  await expect(page.getByRole("heading", { name: "BREW AND BRINK", level: 2, exact: true })).toBeVisible()
  await expect(page.locator(".cafe-cover > img")).toHaveAttribute("src", "/images/brew-and-brink/storefront.webp")
  await expect(page.locator(".cafe-cover figcaption")).not.toContainText("Café photograph")
  await expect(page.locator(".cafe-cover .menu-photo-credit")).toBeVisible()

  await page.goto("/cafes/wasturwan")
  await settled(page)
  await expect(page.getByRole("heading", { name: "WASTURWAN CAFE", level: 2, exact: true })).toBeVisible()
  await expect(page.locator(".cafe-cover > img")).toHaveAttribute("src", "/images/wasturwan/storefront.webp")
  await expect(page.locator(".cafe-cover figcaption")).not.toContainText("Café photograph")
  await expect(page.locator(".cafe-cover .menu-photo-credit")).toBeVisible()
  await expect(page.locator(".cafe-facts")).toContainText("47")
  await expect(page.locator(".cafe-verification-summary")).toHaveText("1 item needs counter verification.")
  await expect(page.locator(".menu-provenance")).toContainText("Prices from the menu board.")
  await page.getByRole("searchbox", { name: "Search café menu" }).fill("Chicken Kanti")
  await expect(page.locator(".results-meta [role=status]")).toHaveText("1 item at WASTURWAN CAFE")
  await expect(page.locator(".menu-card")).toHaveCount(1)
  await expect(page.locator(".menu-card-price")).toHaveText("₹149–₹249")
  await expect(page.locator(".menu-card-option-label")).toHaveText(["Full", "Half"])
  await expect(page.locator(".menu-card-option-price")).toHaveText(["₹249", "₹149"])
  await expect(page.locator(".menu-card .menu-verify-badge")).toHaveCount(1)
  await expect(page.locator(".menu-card-note")).toContainText("confirm at the counter")
  await expect(page.locator(".menu-photo-placeholder")).toContainText("Accurate photo pending")
  await page.getByRole("searchbox", { name: "Search café menu" }).fill("Strawberry Mojito")
  await expect(page.locator(".results-meta [role=status]")).toHaveText("1 item at WASTURWAN CAFE")
  await expect(page.locator(".menu-card-price")).toHaveText("₹90")
  await expect(page.locator(".menu-card-note")).toContainText("Handwritten addition")

  await page.goto("/cafes/not-a-real-cafe")
  await settled(page)
  await expect(page.getByRole("heading", { name: "This café menu is not published.", exact: true })).toBeVisible()
  await expect(page.getByRole("link", { name: "Browse all cafés", exact: true })).toBeVisible()

  const photos = JSON.parse(await readFile("scripts/data/menu-photos.json", "utf8"))
  const failures = await page.evaluate(async paths => {
    const failed = []
    for (const path of paths) {
      const response = await fetch(path)
      if (!response.ok || !(response.headers.get("content-type") || "").startsWith("image/webp")) failed.push([path, response.status])
    }
    return failed
  }, [...new Set(photos.map(photo => photo.path))])
  expect(failures).toEqual([])
})
