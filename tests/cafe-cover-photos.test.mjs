import { test } from "node:test"
import assert from "node:assert/strict"
import { createDatabase, rpc } from "./helpers/database.mjs"
import { createCafeMenuImportSQL, loadCafeMenu } from "../scripts/lib/cafe-menu-import.mjs"
import { createCafePhotoUpdateSQL, loadCafePhotoUpdate } from "../scripts/lib/cafe-photo-update.mjs"

const covers = [
  ["nescafe-iust-storefront-cover", "nescafe-iust", "nescafe-iust-storefront", "takeaway-cappuccino", "/images/nescafe-iust/storefront.webp"],
  ["wasturwan-storefront-cover", "wasturwan", "wasturwan-storefront", "breakfast-platter", "/images/wasturwan/storefront.webp"],
  ["nunkun-canteen-storefront-cover", "nunkun-canteen", "nunkun-canteen-storefront", "non-veg-thali", "/images/nunkun-canteen/storefront.webp"],
  ["brew-and-brink-storefront-cover", "brew-and-brink", "brew-and-brink-storefront", "takeaway-latte", "/images/brew-and-brink/storefront.webp"],
]
const identity = async db => (await db.query("select instance_id from private.instance_config")).rows[0].instance_id
async function apply(db, sql) {
  try { await db.exec(sql) } catch (error) { await db.exec("rollback"); throw error }
}

test("the four supplied café storefront covers are locked, credited and applied without changing menu photos", async () => {
  const loaded = await Promise.all(covers.map(async ([key, cafeKey, photoKey, from, path]) => {
    const data = await loadCafePhotoUpdate(key)
    assert.equal(data.update.cafe_key, cafeKey)
    assert.deepEqual(data.update.cover, { from, to: photoKey })
    assert.deepEqual(data.update.items, [])
    assert.equal(data.photos.length, 1)
    const photo = data.photos[0]
    assert.equal(photo.key, photoKey)
    assert.equal(photo.path, path)
    assert.ok(photo.width <= 2048 && photo.height <= 2048)
    assert.equal(photo.author, "IUST Orbit (user-supplied photograph)")
    assert.equal(photo.license, "Used with permission")
    assert.match(photo.alt, /IUST|Nunkun|Brew and Brink/i)
    return data
  }))

  const db = await createDatabase()
  try {
    const instanceId = await identity(db)
    for (const [, cafeKey] of covers) await apply(db, createCafeMenuImportSQL({ ...await loadCafeMenu(cafeKey), instanceId }))
    await apply(db, createCafePhotoUpdateSQL({ ...await loadCafePhotoUpdate("nescafe-hot-drink-cups"), instanceId }))
    for (const data of loaded) await apply(db, createCafePhotoUpdateSQL({ ...data, instanceId }))

    for (const [, cafeKey, photoKey, , path] of covers) {
      const result = await rpc(db, null, "get_canteen_menu", { p_filters: { cafe_key: cafeKey } })
      assert.equal(result.canteen.cover_photo.key, photoKey)
      assert.equal(result.canteen.cover_photo.path, path)
    }
    const photos = (await db.query("select key from private.menu_photos where key = any($1::text[]) order by key", [covers.map(row => row[2])])).rows.map(row => row.key)
    assert.deepEqual(photos, [...covers.map(row => row[2])].sort())
    const receipts = (await db.query(`select target_key, details from private.admin_audit_log
      where action='menu.photos.update' and target_key = any($1::text[]) order by target_key`, [covers.map(row => row[0])])).rows
    assert.equal(receipts.length, 4)
    assert.ok(receipts.every(row => row.details.item_count === 0 && row.details.cover.to.endsWith("-storefront")))

    const before = (await db.query("select count(*)::int as total from private.admin_audit_log")).rows[0].total
    await apply(db, createCafePhotoUpdateSQL({ ...loaded[0], instanceId }))
    assert.equal((await db.query("select count(*)::int as total from private.admin_audit_log")).rows[0].total, before)

    const empty = { key: "test-empty-cover-update", cafe_key: "nescafe-iust", cafe_name: "NESCAFÉ IUST",
      reason: "An update with neither a cover replacement nor listing replacements is invalid.", cover: null, items: [] }
    assert.throws(() => createCafePhotoUpdateSQL({ update: empty, photos: [], instanceId }), /needs a cover replacement or at least one listing replacement/)
  } finally {
    await db.close()
  }
})
