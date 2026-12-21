import { after, before, test } from "node:test"
import assert from "node:assert/strict"
import { createDatabase, rpc } from "./helpers/database.mjs"
import { createUser, token } from "./helpers/records.mjs"
import { createCafeMenuImportSQL, loadCafeMenu, validateCafeMenu } from "../scripts/lib/cafe-menu-import.mjs"

const cafeKeys = ["kooks-pizzeria", "ambrosia", "nunkun-canteen", "tasty-delights", "food-lounge", "grub-tub"]
const normalized = value => (value || "").normalize("NFKC").replace(/\s+/g, " ").trim().toLowerCase()
const menus = await Promise.all(cafeKeys.map(loadCafeMenu))
const bySupplier = Object.fromEntries(menus.map(data => [data.menu.key, data]))
const byKey = Object.fromEntries(menus.map(data => [normalized(data.menu.name), data]))
const manifestCards = Object.fromEntries(menus.map(({ menu }) => {
  const groups = new Map()
  for (const section of menu.sections) for (const item of section.items) {
    const key = `${normalized(section.name)}|${normalized(item.name)}`
    if (!groups.has(key)) groups.set(key, [])
    groups.get(key).push(item)
  }
  return [menu.key, [...groups.values()]]
}))
const manifestCardTotal = menus.reduce((total, { menu }) => total + manifestCards[menu.key].length, 0)
const allManifestItems = menus.flatMap(({ menu }) => menu.sections.flatMap(section => section.items.map(item => ({ ...item, section: section.name, cafe: menu.key, canteenKey: normalized(menu.name) }))))
const allPhotos = new Map(menus.flatMap(({ photos }) => photos.map(photo => [photo.key, photo])))
const identity = async db => (await db.query("select instance_id from private.instance_config")).rows[0].instance_id
async function apply(db, sql) {
  try { await db.exec(sql) } catch (error) { await db.exec("rollback"); throw error }
}
async function importMenu(db, data, instanceId = null) {
  await apply(db, createCafeMenuImportSQL({ ...data, instanceId: instanceId || await identity(db) }))
}
async function findAll(db, filters) {
  const items = []
  for (let page = 1; ; page++) {
    const result = await rpc(db, null, "get_canteen_menu", { p_filters: { ...filters, page, page_size: 48 } })
    items.push(...result.items)
    if (page * 48 >= result.total) return { ...result, items }
  }
}

let db
before(async () => {
  db = await createDatabase()
  const instanceId = await identity(db)
  for (const data of menus) await importMenu(db, data, instanceId)
})
after(async () => { await db?.close() })

test("six supplied menus import as 501 separate database-backed listings grouped into 374 menu cards with provenance and per-restaurant photographs", async () => {
  const counts = (await db.query(`select
    (select count(*)::int from public.canteens) as canteens,
    (select count(*)::int from public.canteen_offerings) as offerings,
    (select count(*)::int from private.price_records) as prices,
    (select count(*)::int from private.canteen_menu_entries) as entries,
    (select count(*)::int from private.admin_audit_log where action='menu.import') as imports,
    (select count(*)::int from private.menu_photos) as photos`)).rows[0]
  assert.equal(counts.canteens, 6)
  assert.equal(counts.offerings, 501)
  assert.equal(counts.prices, 501)
  assert.equal(counts.entries, 501)
  assert.equal(counts.imports, 6)
  assert.equal(counts.photos, allPhotos.size)
  assert.equal(allManifestItems.length, 501)
  assert.equal(manifestCardTotal, 374)

  const all = await findAll(db, { scope: "all", page_size: 48 })
  assert.equal(all.total, manifestCardTotal)
  assert.equal(all.canteens.length, 6)
  assert.equal(all.scope, "all")
  assert.equal(all.canteen, null)
  for (const summary of all.canteens) {
    const data = byKey[summary.key]
    const cards = manifestCards[summary.slug]
    assert.equal(data.menu.key, summary.slug)
    assert.equal(summary.name, data.menu.name)
    assert.equal(summary.item_count, cards.length)
    assert.equal(summary.needs_verification_count, cards.filter(card => card.some(item => item.needs_verification)).length)
    assert.ok(summary.subtitle && summary.location && summary.description)
  }

  const statuses = {}
  let flagged = 0, placeholders = 0, options = 0
  for (const item of all.items) {
    statuses[item.price_status] = (statuses[item.price_status] || 0) + 1
    if (item.needs_verification) flagged++
    if (item.amount === null) assert.ok(["additional_charge", "unclear", "varies", "mrp", "market_rate", "offer"].includes(item.price_status) && item.price_display)
    else assert.equal(item.price_status, "fixed")
    assert.ok(item.options.length >= 1); options += item.options.length
    if (item.photo === null) placeholders++
    else {
      const expected = allPhotos.get(item.photo.key)
      assert.ok(expected, `Unexpected photo key ${item.photo.key}`)
      assert.equal(item.photo.path, expected.path)
      assert.match(item.photo.path, /^\/images\/(menu|[a-z0-9]+(-[a-z0-9]+)*)\/[a-z0-9]+(-[a-z0-9]+)*\.webp$/)
    }
    assert.equal(item.source_kind, "text")
    assert.equal(item.source_observed_on, null)
    assert.ok(item.source_label.includes(dataLabel(item.canteen_key)))
  }
  assert.equal(options, 501)
  assert.deepEqual(statuses, { fixed: 361, additional_charge: 2, unclear: 7, varies: 1, mrp: 1, market_rate: 1, offer: 1 })
  assert.equal(flagged, 18)
  assert.equal(placeholders, 8)
  for (const item of allManifestItems.filter(row => row.photo_key === null)) {
    const found = all.items.find(row => row.canteen_key === item.canteenKey && normalized(row.category) === normalized(item.section)
      && normalized(row.name) === normalized(item.name) && row.options.some(option => (option.variant || "") === (item.variant || "")))
    assert.ok(found && found.photo === null, `Expected placeholder for ${item.cafe} ${item.name}`)
  }
  function dataLabel(key) { return byKey[key].menu.source.label }
})

test("duplicate listings, non-fixed prices, public notes and uncropped uncertainty are preserved exactly", async () => {
  const kooks = await findAll(db, { cafe_key: "kooks-pizzeria", query: "Veggie Town" })
  assert.equal(kooks.total, 1)
  const veggieTown = kooks.items[0]
  assert.equal(veggieTown.name, "Veggie Town")
  assert.equal(veggieTown.amount, 200); assert.equal(veggieTown.max_amount, 470)
  assert.deepEqual(veggieTown.options.map(item => [item.variant, item.amount]).sort(), [
    ["Large", 400], ["Large", 470], ["Medium", 300], ["Medium", 370], ["Regular", 200], ["Regular", 270],
  ])
  assert.ok(veggieTown.needs_verification && /more than once/.test(veggieTown.public_note))
  assert.ok(veggieTown.options.every(item => item.needs_verification && /more than once/.test(item.public_note)))
  const doubleCheese = await findAll(db, { cafe_key: "kooks-pizzeria", query: "Double Cheese" })
  assert.deepEqual(doubleCheese.items.map(item => [item.category, item.amount]).sort(), [["BURGERS", 180], ["CLASSIC BURGERS", 160]])

  const fries = await findAll(db, { cafe_key: "grub-tub", query: "Simple Fries" })
  assert.equal(fries.total, 1)
  assert.deepEqual(fries.items[0].options.map(item => item.amount).sort((a, b) => a - b), [99, 149])
  assert.equal(fries.items[0].amount, 99); assert.equal(fries.items[0].max_amount, 149)
  assert.ok(fries.items[0].needs_verification && /more than once/.test(fries.items[0].public_note))
  const periPeri = await findAll(db, { cafe_key: "grub-tub", query: "Peri Peri Fries" })
  assert.equal(periPeri.total, 1)
  assert.deepEqual(periPeri.items[0].options.map(item => item.amount).sort((a, b) => a - b), [139, 159])

  const charges = await findAll(db, { scope: "all", query: "no amount was stated" })
  assert.equal(charges.total, 2)
  assert.deepEqual(charges.items.map(item => [item.name, item.price_status, item.price_display, item.amount]).sort(), [
    ["Extra Cheese", "additional_charge", "Additional charge", null],
    ["Extra Toppings", "additional_charge", "Additional charge", null],
  ])

  const mrp = await findAll(db, { cafe_key: "nunkun-canteen", query: "Packed items" })
  assert.equal(mrp.total, 1)
  assert.equal(mrp.items[0].price_status, "mrp"); assert.equal(mrp.items[0].price_display, "As per MRP"); assert.equal(mrp.items[0].amount, null)
  const market = await findAll(db, { cafe_key: "nunkun-canteen", query: "Fresh Fruits" })
  assert.equal(market.items[0].price_status, "market_rate"); assert.equal(market.items[0].price_display, "As per market rate"); assert.equal(market.items[0].amount, null)
  const offer = await findAll(db, { cafe_key: "food-lounge", query: "Free Peri Peri Fries" })
  assert.equal(offer.total, 1); assert.equal(offer.items[0].price_status, "offer"); assert.equal(offer.items[0].price_display, "On orders above ₹1000."); assert.equal(offer.items[0].amount, null)
  assert.match(offer.items[0].public_note, /Only the stated condition was supplied/)
  const unclear = await findAll(db, { cafe_key: "tasty-delights", query: "Cake Lava" })
  assert.equal(unclear.items.length, 1); assert.equal(unclear.items[0].price_status, "unclear"); assert.equal(unclear.items[0].price_display, "Price not visible; verify with restaurant")

  const placeholders = await findAll(db, { cafe_key: "ambrosia", query: "Kanti" })
  assert.equal(placeholders.total, 2); assert.ok(placeholders.items.every(item => item.photo === null))
  const ambrosiaKanti = placeholders.items.find(item => item.name === "Chicken Kanti")
  assert.deepEqual(ambrosiaKanti.options.map(option => [option.variant, option.amount]), [["Half", 350], ["Full", 650]])
  assert.equal((await findAll(db, { cafe_key: "nunkun-canteen", query: "Mutton Kanti" })).items[0].photo, null)
  assert.equal((await findAll(db, { cafe_key: "grub-tub", query: "Apple Shake" })).items[0].photo, null)
  assert.equal((await findAll(db, { cafe_key: "tasty-delights", query: "Black Current Shake" })).items[0].photo, null)
})

test("all-café search, restaurant/category filters, budgets and individual profiles query every kitchen", async () => {
  const all = await findAll(db, { scope: "all" })
  assert.equal(all.total, manifestCardTotal)
  const kanti = await findAll(db, { scope: "all", query: "Mutton Kanti" })
  assert.equal(kanti.total, 1)
  assert.equal(kanti.items[0].canteen_key, "nunkun canteen")
  assert.equal(kanti.items[0].name, "Mutton Kanti (200g cooked mutton)")
  assert.equal(kanti.items[0].amount, 180); assert.equal(kanti.items[0].photo, null)

  const kooks = all.canteens.find(cafe => cafe.slug === "kooks-pizzeria")
  const onlyKooks = await findAll(db, { scope: "all", canteen: kooks.id })
  assert.equal(onlyKooks.total, 98)
  assert.equal(onlyKooks.canteens.length, 6)
  assert.ok(onlyKooks.items.every(item => item.canteen_key === "kooks pizzeria"))
  assert.equal(onlyKooks.categories.reduce((total, category) => total + category.item_count, 0), 98)

  const pizzas = all.categories.find(category => category.name === "PIZZAS")
  assert.ok(pizzas)
  const pizzaItems = await findAll(db, { scope: "all", category: pizzas.id })
  assert.equal(pizzaItems.total, pizzas.item_count)
  assert.ok(pizzaItems.items.every(item => item.category === "PIZZAS"))
  assert.ok(pizzaItems.items.some(item => item.canteen_key === "kooks pizzeria") && pizzaItems.items.some(item => item.canteen_key === "ambrosia"))

  const budget = await findAll(db, { scope: "all", budget: "50", sort: "lowest" })
  assert.ok(budget.total > 0)
  assert.ok(budget.items.every(item => item.amount !== null && item.amount <= 50 && item.price_status === "fixed"))
  for (let index = 1; index < budget.items.length; index++) assert.ok(budget.items[index - 1].amount <= budget.items[index].amount)

  const foodLounge = await rpc(db, null, "get_canteen_menu", { p_filters: { cafe_key: "food-lounge" } })
  assert.equal(foodLounge.scope, "cafe")
  assert.equal(foodLounge.canteen.name, "FOOD LOUNGE")
  assert.equal(foodLounge.canteen.slug, "food-lounge")
  assert.equal(foodLounge.canteen.subtitle, byKey["food lounge"].menu.subtitle)
  assert.equal(foodLounge.canteen.location, byKey["food lounge"].menu.location)
  assert.equal(foodLounge.canteen.description, byKey["food lounge"].menu.description)
  assert.equal(foodLounge.canteen.cover_photo.key, "chicken-tikka")
  assert.equal(foodLounge.canteen.cover_photo.path, bySupplier["food-lounge"].photos.find(photo => photo.key === "chicken-tikka").path)
  assert.equal(foodLounge.total, 67)
  assert.equal((await rpc(db, null, "get_canteen_menu", { p_filters: { cafe_key: "not-a-cafe" } })).canteen, null)
})

test("automatic comparisons exclude non-fixed entries and any item with a duplicate listing in either café", async () => {
  const local = await createDatabase()
  try {
    const instanceId = await identity(local)
    await importMenu(local, bySupplier["kooks-pizzeria"], instanceId)
    await importMenu(local, bySupplier.ambrosia, instanceId)
    const cafeIds = Object.fromEntries((await local.query("select key,id from public.canteens")).rows.map(row => [row.key.replaceAll(" ", "-"), row.id]))
    const categoryId = (await local.query("select id from public.food_categories order by key limit 1")).rows[0].id
    const newItem = async name => (await local.query("insert into public.menu_items(name,name_key,variant,variant_key,food_category_id,is_comparable) values($1,private.norm($1),'','',$2,false) returning id", [name, categoryId])).rows[0].id
    const publish = async (cafe, item, kind, amount, priceStatus = "fixed", priceDisplay = "") => {
      const offering = (await local.query("insert into public.canteen_offerings(canteen_id,menu_item_id) values($1,$2) returning id", [cafe, item])).rows[0].id
      const price = (await local.query("insert into private.price_records(offering_id,event_kind,amount,recorded_by_operator,request_id) values($1,$2,$3,'comparison-test',$4) returning id", [offering, kind, amount, token()])).rows[0].id
      await local.query("insert into private.canteen_menu_entries(offering_id,price_record_id,source_label,source_kind,is_published,price_status,price_display) values($1,$2,'Disposable comparison menu','text',true,$3,$4)", [offering, price, priceStatus, priceDisplay])
    }
    const compare = filters => rpc(local, null, "get_canteen_menu_comparisons", { p_filters: { canteen: cafeIds["kooks-pizzeria"], compare_with: cafeIds.ambrosia, ...filters } })

    const control = await newItem("Comparison control probe")
    await publish(cafeIds["kooks-pizzeria"], control, "set", 10)
    await publish(cafeIds.ambrosia, control, "set", 12)
    const controlResult = await compare({ query: "Comparison control probe" })
    assert.equal(controlResult.total, 1)
    assert.deepEqual(controlResult.items[0].offers.map(offer => offer.amount), [10, 12])
    assert.equal(controlResult.items[0].difference, 2)

    const duplicate = await newItem("Comparison duplicate probe")
    await publish(cafeIds["kooks-pizzeria"], duplicate, "set", 10)
    await publish(cafeIds["kooks-pizzeria"], duplicate, "set", 15)
    await publish(cafeIds.ambrosia, duplicate, "set", 12)
    assert.equal((await compare({ query: "Comparison duplicate probe" })).total, 0)

    const nonFixed = await newItem("Comparison non-fixed probe")
    await publish(cafeIds["kooks-pizzeria"], nonFixed, "set", 10)
    await publish(cafeIds.ambrosia, nonFixed, "unpriced", null, "offer", "Ask at counter")
    assert.equal((await compare({ query: "Comparison non-fixed probe" })).total, 0)
  } finally { await local.close() }
})

test("administrators can publish an unpriced record with verification notes but cannot silently treat it as fixed", async () => {
  const local = await createDatabase()
  try {
    await importMenu(local, bySupplier["kooks-pizzeria"])
    const admin = await createUser(local, { role: "admin" })
    const menu = await findAll(local, { cafe_key: "kooks-pizzeria", query: "Chicken Burger" })
    const item = menu.items[0]
    const { entry } = await rpc(local, admin, "admin_get_menu_entry", { p_offering_id: item.id })
    await assert.rejects(rpc(local, admin, "admin_record_price", { p_offering_id: item.id, p_event_kind: "unpriced", p_amount: "50",
      p_expected_price_id: entry.price_record_id, p_corrects_price_id: null, p_reason: "Invalid numeric unpriced record", p_request_id: token() }), /Price must be a non-negative INR amount/)
    const recorded = await rpc(local, admin, "admin_record_price", { p_offering_id: item.id, p_event_kind: "unpriced", p_amount: null,
      p_expected_price_id: entry.price_record_id, p_corrects_price_id: null, p_reason: "Supplied amount needs counter confirmation", p_request_id: token() })
    const hidden = await findAll(local, { cafe_key: "kooks-pizzeria", query: "Chicken Burger" })
    assert.ok(!hidden.items.some(row => row.id === item.id))
    const save = (data, extra = {}) => rpc(local, admin, "admin_save_menu_entry", { p_offering_id: item.id, p_price_record_id: recorded.id,
      p_data: { source_label: entry.source_label, source_kind: "text", photo_key: entry.photo_key, display_order: entry.display_order, is_published: true, ...data },
      p_expected_version: entry.version, p_reason: "Publish the non-fixed supplied listing", p_request_id: token(), ...extra })
    await assert.rejects(save({ price_status: "fixed" }), /non-fixed price status/)
    await local.query("select 1").then(() => {})
    await save({ price_status: "additional_charge", price_display: "Ask at counter", needs_verification: true, public_note: "Supplied price wording was unclear." })
    const published = await findAll(local, { cafe_key: "kooks-pizzeria", query: "Chicken Burger" })
    const updated = published.items.find(row => row.id === item.id)
    assert.ok(updated)
    assert.equal(updated.amount, null); assert.equal(updated.price_status, "additional_charge")
    assert.equal(updated.price_display, "Ask at counter"); assert.equal(updated.needs_verification, true)
    assert.equal(updated.public_note, "Supplied price wording was unclear.")
    await local.query("update public.canteen_offerings set is_available=true,availability_checked_at=now() where id=$1", [item.id])
    const snapshot = await rpc(local, admin, "get_admin_snapshot", { p_section: "prices", p_filters: { query: "Chicken Burger", status: "unpriced" } })
    const offering = snapshot.items.find(row => row.offering_id === item.id)
    assert.ok(offering); assert.equal(offering.status, "unpriced"); assert.equal(offering.amount, null)
    const overview = await rpc(local, admin, "get_admin_snapshot")
    assert.equal(overview.prices_requiring_verification, 1)
  } finally { await local.close() }
})

test("manifest validation rejects invented fixed amounts or missing display text on non-fixed listings", () => {
  const kooks = bySupplier["kooks-pizzeria"]
  assert.equal(validateCafeMenu(kooks.menu, kooks.photos), 160)
  const changed = structuredClone(kooks.menu)
  const item = changed.sections.find(section => section.name === "CHIZZA").items.find(dish => dish.price_status === "additional_charge")
  item.price = 25
  assert.throws(() => validateCafeMenu(changed, kooks.photos), /Non-fixed listing must not invent/)
  delete item.price; item.price_display = ""
  assert.throws(() => validateCafeMenu(changed, kooks.photos), /price display text/)
})
