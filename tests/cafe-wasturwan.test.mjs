import { test } from "node:test"
import assert from "node:assert/strict"
import { createDatabase, rpc } from "./helpers/database.mjs"
import { createCafeMenuImportSQL, loadCafeMenu } from "../scripts/lib/cafe-menu-import.mjs"

async function apply(db, sql) {
  try { await db.exec(sql) } catch (error) { await db.exec("rollback"); throw error }
}
const identity = async db => (await db.query("select instance_id from private.instance_config")).rows[0].instance_id

test("WASTURWAN CAFE imports the photographed menu board with sections, handwritten corrections and one card per dish", async () => {
  const db = await createDatabase()
  try {
    const wasturwan = await loadCafeMenu("wasturwan")
    const rows = wasturwan.menu.sections.flatMap(section => section.items)
    assert.equal(wasturwan.menu.name, "WASTURWAN CAFE")
    assert.equal(rows.length, 52)
    assert.equal(wasturwan.menu.source.kind, "photograph")
    assert.equal(wasturwan.menu.source.photo_sha256, "9618c4fceaf901fc587f0fcab29e34699d75130c4d388ea916ac0db052ba8630")
    assert.equal(wasturwan.menu.source.observed_on, null)
    assert.match(wasturwan.menu.description, /Kashmiri Wazwan/)

    await apply(db, createCafeMenuImportSQL({ ...wasturwan, instanceId: await identity(db) }))
    assert.equal((await db.query("select count(*)::int as total from private.canteen_menu_entries")).rows[0].total, 52)
    assert.equal((await db.query("select count(*)::int as total from private.price_records")).rows[0].total, 52)

    const result = await rpc(db, null, "get_canteen_menu", { p_filters: { cafe_key: "wasturwan", page_size: 48 } })
    assert.equal(result.canteen.name, "WASTURWAN CAFE")
    assert.equal(result.canteen.slug, "wasturwan")
    assert.equal(result.canteen.location, "IUST Awantipora, Kashmir")
    assert.equal(result.canteen.cover_photo.key, "breakfast-platter")
    assert.equal(result.total, 47)
    assert.equal(result.canteen.item_count, 47)
    assert.equal(result.canteen.min_price, 10)
    assert.equal(result.canteen.max_price, 270)
    assert.equal(result.canteen.needs_verification_count, 1)
    assert.deepEqual(result.categories.map(category => [category.name, category.item_count]), [
      ["BREAK FAST", 15], ["SHAKES", 8], ["LUNCH", 24],
    ])
    assert.ok(result.items.every(item => item.source_kind === "photograph" && item.source_observed_on === null))
    assert.ok(result.items.every(item => item.source_label.includes("WASTURWAN CAFE, IUST AWANTIPORA")))

    const all = []
    for (let page = 1; ; page++) {
      const chunk = await rpc(db, null, "get_canteen_menu", { p_filters: { cafe_key: "wasturwan", page, page_size: 48 } })
      all.push(...chunk.items)
      if (page * 48 >= chunk.total) break
    }
    assert.equal(all.length, 47)
    const byName = name => all.find(item => item.name === name)

    assert.equal(byName("Chai").amount, 15); assert.match(byName("Chai").public_note, /handwritten/i)
    assert.equal(byName("Samosa").amount, 15); assert.match(byName("Samosa").public_note, /handwritten/i)
    assert.equal(byName("Biscuit").amount, 10); assert.equal(byName("Plain Bread").amount, 10)
    assert.equal(byName("Tawa Roti").amount, 10); assert.equal(byName("Butter Toast").amount, 20)
    assert.equal(byName("Lemon Tea").amount, 20); assert.equal(byName("Black Coffee").amount, 20)
    assert.equal(byName("Aloo Paratha").amount, 50); assert.equal(byName("Bread Omlate").amount, 40)
    assert.equal(byName("Chola Puri").amount, 60); assert.equal(byName("Lassi").amount, 30)
    assert.equal(byName("Chicken Patty").amount, 40); assert.equal(byName("Mutton Patty").amount, 50)

    const coffee = byName("Coffee")
    assert.equal(coffee.amount, 30); assert.equal(coffee.max_amount, 50)
    assert.deepEqual(coffee.options.map(option => [option.variant, option.amount]), [["Small", 30], ["Big", 50]])
    assert.match(coffee.public_note, /BIG 50/)

    for (const shake of ["Mango Shake", "Strawberry Shake", "Chocolate Shake"]) {
      assert.equal(byName(shake).amount, 90); assert.match(byName(shake).public_note, /ice cream \+₹10/)
    }
    for (const drink of ["Green Apple", "Virgin Mojito", "Fresh Lemon Soda", "Cold Coffee"]) assert.equal(byName(drink).amount, 90)
    const mojito = byName("Strawberry Mojito")
    assert.equal(mojito.amount, 90); assert.match(mojito.public_note, /Handwritten addition/)

    const kanti = byName("Chicken Kanti")
    assert.equal(kanti.amount, 149); assert.equal(kanti.max_amount, 249)
    assert.deepEqual(kanti.options.map(option => [option.variant, option.amount]), [["Full", 249], ["Half", 149]])
    assert.equal(kanti.needs_verification, true)
    assert.match(kanti.public_note, /₹249/); assert.match(kanti.public_note, /₹149/); assert.match(kanti.public_note, /confirm at the counter/i)
    assert.equal(kanti.photo, null)
    assert.equal(byName("Chicken 65").amount, 130); assert.equal(byName("Chilly Chicken").amount, 250)
    assert.equal(byName("Garlic Chicken").amount, 250); assert.equal(byName("Chicken Noodles").amount, 90)
    assert.equal(byName("Honey Chilli Potato").amount, 150)
    assert.equal(byName("Chicken Fried Rice").amount, 130); assert.match(byName("Chicken Fried Rice").public_note, /CHICKEN/)
    assert.equal(byName("Chicken Biryani").amount, 160); assert.match(byName("Chicken Biryani").public_note, /chicken/)
    assert.equal(byName("Veg Fried Rice").amount, 80); assert.equal(byName("Veg Biryani").amount, 70)
    assert.equal(byName("Fish Fry").amount, 100); assert.equal(byName("Fried Chicken").amount, 100)

    const roll = byName("Chicken Roll")
    assert.deepEqual(roll.options.map(option => [option.variant, option.amount]), [["Full", 180], ["Half", 90]])
    assert.match(roll.public_note, /₹180/)
    assert.equal(byName("Chicken Sandwich").amount, 70); assert.equal(byName("Veg Sandwich").amount, 45)
    const fries = byName("Fries")
    assert.deepEqual(fries.options.map(option => [option.variant, option.amount]), [["Full", 110], ["Half", 60]])
    assert.equal(byName("Peri Peri Fries").amount, 100)
    const momos = byName("Momos")
    assert.deepEqual(momos.options.map(option => [option.variant, option.amount]), [["Fried", 120], ["Steam", 100]])
    assert.equal(byName("Kabab Kanti").amount, 180)
    assert.equal(byName("Salad").amount, 30); assert.match(byName("Salad").public_note, /₹30/)
    assert.equal(byName("Mutton Kanti").options[0].variant, "Full"); assert.equal(byName("Mutton Kanti").amount, 270)
    assert.equal(byName("Matar Mushroom With Rice").amount, 130)
    assert.equal(byName("Rajma With Rice").amount, 90)
    assert.equal(byName("Mixed Veg. With Rice").amount, 90)
  } finally {
    await db.close()
  }
})
