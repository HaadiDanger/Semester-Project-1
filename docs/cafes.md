# Campus café menus

Nine campus café and restaurant menus are stored in Supabase and surfaced through `/canteen-prices`, `/cafes` and `/cafes/:slug`: **NESCAFÉ IUST**, **BREW AND BRINK**, **KOOKS PIZZERIA**, **AMBROSIA**, **NUNKUN CANTEEN**, **TASTY DELIGHTS**, **FOOD LOUNGE**, **GRUB TUB** and **WASTURWAN CAFE**. Their names, menu identities, prices, portions/variants, source labels, verification notes, photo metadata and publication state are stored in Supabase. The frontend reads them through `get_canteen_menu`; manifests under `scripts/data/cafes/` are import sources rather than browser-side menu arrays.

`get_canteen_menu` presents **one public card per dish**: published offerings that share a canteen, menu section and normalized dish name are grouped into one card with an `options` array containing every size, portion or duplicate listing. Every underlying database row is kept; the hosted catalogue currently has **612 published listing rows across 9 cafés, returned as 478 cards**. Dishes with the same name in different sections stay separate cards. See [grouped menu cards](#grouped-menu-cards-21-december-2026).

## NESCAFÉ source and inventory

- Source: the user-supplied **NESCAFÉ | IUST BRANCH** menu-board photograph, received **6 November 2026**.
- Original photograph SHA-256: `6a8d8097c301a8c9a1c50ae36b93927ce5700de491f521bf6b3a31dd7385f77d`.
- Manifest: [`scripts/data/cafes/nescafe-iust.json`](../scripts/data/cafes/nescafe-iust.json), containing all 30 transcribed names and INR amounts in board order.
- Capture date, serving sizes, opening hours and current availability were not supplied. `source.observed_on` is `null`; receiving/importing a photograph does not establish its capture date.
- The original source photo remains outside the repository. The manifest and import audit retain its hash, source label, receipt date and explanatory note.

| Menu section | Items | Menu-board range |
| --- | ---: | ---: |
| Burgers, sandwiches & snacks | 14 | ₹60–₹120 |
| Cold beverages | 3 | ₹60–₹70 |
| Hot beverages | 5 | ₹15–₹30 |
| Noodles & pasta | 8 | ₹30–₹70 |
| **Total** | **30** | **₹15–₹120** |

The initial NESCAFÉ import created **1 genuine café, 4 food categories, 30 menu items, 30 offerings, 30 price records, 30 published entries and 30 photo records**. Cappuccino’s photograph also supplied the initial cover, so the full page displayed 31 images from 30 files. The **12 November** photo-only update replaces Cappuccino, Cafe Latte, Cafe Mocha and Hot Chocolate with distinct disposable-cup photographs and set the cover to the same Cappuccino image. On **21 December 2026** a cover-only update replaced that illustrative cover with the user-supplied NESCAFE IUST storefront photograph described below; the original import remains unchanged. Food photos are real, openly licensed photographs matched to the named dish or preparation style; they are labelled illustrative and link to their authors and licences. See [all photo credits](../ASSET-NOTES.md#campus-café-food-photographs).

## Brew and Brink source and inventory

- Source: the supplied **BREW AND BRINK — University Café – Food & Beverages Menu**, preserved in [`scripts/data/cafes/sources/brew-and-brink-menu.md`](../scripts/data/cafes/sources/brew-and-brink-menu.md).
- Manifest: [`scripts/data/cafes/brew-and-brink.json`](../scripts/data/cafes/brew-and-brink.json), with all 29 names, INR amounts and supplied size labels in source order. The source text's SHA-256 is validated before import.
- Small/Large labels are distinct item variants. Exact quantities, the menu's effective date, opening hours and current availability were not supplied.
- Subtitle and tagline appear in the café header. Listings use **Listed menu price** and text-source wording.

| Menu section | Listings | Cards | Price range |
| --- | ---: | ---: | ---: |
| Mojitos & Refreshers | 7 | 7 | ₹80–₹100 |
| Shakes & Cold Beverages | 4 | 4 | ₹50–₹110 |
| Tea & Hot Coffee | 6 | 4 | ₹15–₹60 |
| Specials & Fast Food | 10 | 10 | ₹40–₹170 |
| Momos | 2 | 2 | ₹100–₹110 |
| **Total** | **29** | **27** | **₹15–₹170** |

Tea (Small ₹15, Large ₹30) and Coffee (Small ₹30, Large ₹60) each render as one card with both size options; Lemon Tea and Black Coffee remain single cards. Imported into the inspected local instance on **10 November 2026**, bringing the total to **2 cafés and 59 published listings**. Cold Coffee, Cheese Fries and Chicken Popcorn reuse compatible catalogue identities while retaining each café's own section and price. Brew and Brink uses **26 distinct credited photographs**, including 20 additional files; repeated size variants and the cover reuse their matching image.

## Supplied restaurant menus (18 December 2026)

Six further menus were transcribed from the user-supplied **Master Café & Restaurant Menu Database** received **18 December 2026**. Each restaurant has its own manifest and exact source transcript under `scripts/data/cafes/sources/`; the loader validates each source text SHA-256 and every referenced photo hash/dimension before SQL is generated. Source capture/effective dates were not supplied (`source.observed_on: null`), so the application states that the menu date was not supplied. Every supplied listing is preserved, including duplicate names/sizes at different prices, unclear entries and offer conditions.

| Restaurant | Manifest / source text | Sections | Listings | Cards | Fixed INR | Non-fixed | Flagged for verification | Photo placeholders |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **KOOKS PIZZERIA** | [`kooks-pizzeria.json`](../scripts/data/cafes/kooks-pizzeria.json) · [`kooks-pizzeria-menu.md`](../scripts/data/cafes/sources/kooks-pizzeria-menu.md) | 28 | 160 | 98 | 153 | 7 | 16 | 0 |
| **AMBROSIA** | [`ambrosia.json`](../scripts/data/cafes/ambrosia.json) · [`ambrosia-menu.md`](../scripts/data/cafes/sources/ambrosia-menu.md) | 7 | 91 | 60 | 91 | 0 | 0 | 3 |
| **NUNKUN CANTEEN** | [`nunkun-canteen.json`](../scripts/data/cafes/nunkun-canteen.json) · [`nunkun-canteen-menu.md`](../scripts/data/cafes/sources/nunkun-canteen-menu.md) | 1 | 55 | 54 | 53 | 2 | 1 | 3 |
| **TASTY DELIGHTS** | [`tasty-delights.json`](../scripts/data/cafes/tasty-delights.json) · [`tasty-delights-menu.md`](../scripts/data/cafes/sources/tasty-delights-menu.md) | 7 | 36 | 35 | 34 | 2 | 2 | 1 |
| **FOOD LOUNGE** | [`food-lounge.json`](../scripts/data/cafes/food-lounge.json) · [`food-lounge-menu.md`](../scripts/data/cafes/sources/food-lounge-menu.md) | 16 | 88 | 67 | 87 | 1 | 0 | 2 |
| **GRUB TUB** | [`grub-tub.json`](../scripts/data/cafes/grub-tub.json) · [`grub-tub-menu.md`](../scripts/data/cafes/sources/grub-tub-menu.md) | 14 | 71 | 60 | 70 | 1 | 6 | 1 |
| **Total** | | **73** | **501** | **374** | **488** | **13** | **25** | **10** |

The 13 non-fixed listings are stored with `price_status`, exact `price_display` wording and no invented numeric amount: **2 additional-charge** lines (Kooks extra cheese/toppings – “Additional charge”), **7 unclear** lines (Kooks, Tasty Delights and Grub Tub entries whose amount was not legible/listed), **1 varies**, **1 mrp** (“As per MRP”), **1 market_rate** (“As per market rate”) and **1 offer** (Food Lounge’s free peri-peri fries listing retains only the supplied “On orders above ₹1000.” condition). In the database these import as `unpriced` price records with non-fixed status; they remain visible on the menus but are excluded from automatic numeric comparisons.

Duplicate supplied listings are preserved as separate `canteen_offerings` rows rather than merged or dropped. Under the grouped public view, same-section listings sharing a dish name appear as one card with every option: Kooks **Veggie Town** shows one card with six options (Regular ₹200/₹270, Medium ₹300/₹370, Large ₹400/₹470), and Grub Tub **Simple Fries** shows one card with ₹99 and ₹149 options (labelled “Listing 1” and “Listing 2”) while **Peri Peri Fries** shows ₹139 and ₹159. Kooks **Double Cheese** stays two separate cards because it is listed in different sections, BURGERS (₹180) and CLASSIC BURGERS (₹160). The 25 flagged listings display **19 flagged cards** with a public **Needs verification** badge and explanatory note; grouped cards aggregate distinct notes and flag if any option needs verification.

Photographs use local paths under `public/images/<restaurant>/` (or the shared `public/images/menu/` folder for reused/common dishes). The six menus add **135 newly downloaded, credited Wikimedia Commons photographs** (89 in the six restaurant folders and 46 shared) to the existing library, for **190 locked local photo records** before the 20 December 2026 photo-diversity refresh, **558 locked local photo records** after its four quarterly updates, and **562 locked local photo records** after four user-supplied café storefront covers were added on 21 December 2026 in [`scripts/data/menu-photos.json`](../scripts/data/menu-photos.json). Wasturwan Cafe reuses existing credited dish photographs; no new dish photographs were downloaded for it, and the four storefront cover files are the only new images added on 21 December. All are real photos, converted to WebP (longest side ≤2048px), served locally with lazy loading and source/licence credits — never hotlinked. **Sixteen listings** (returned as **13 cards**) have no accurate licensed photo and render a clearly marked **“Accurate photo pending”** placeholder (`photo_key: null`): Ambrosia’s Kabab Kanti, Chicken Kanti Half and Full; Nunkun Canteen’s Mutton Kanti, Chicken Kanti and packaged-items line; Tasty Delights’ Black Current Shake; Food Lounge’s Chicken Kanti Half and Full; Grub Tub’s Apple Shake; and Wasturwan Cafe’s Biscuit, Plain Bread, Mutton Patty, Chicken Kanti Full/Half and Mutton Kanti Full. Full credits and the placeholder table are in [asset notes](../ASSET-NOTES.md#additional-café-and-restaurant-photographs-18-december-2026).

### WASTURWAN CAFE (21 December 2026)

- Source: the user-supplied **WASTURWAN CAFE** menu-board photograph (IUST Awantipora), received **21 December 2026**; original photo SHA-256 `9618c4fceaf901fc587f0fcab29e34699d75130c4d388ea916ac0db052ba8630`.
- Manifest: [`scripts/data/cafes/wasturwan.json`](../scripts/data/cafes/wasturwan.json), with all **52 transcribed listings** in board order, covering **BREAK FAST** (16 rows → 15 cards), **SHAKES** (8) and **LUNCH** (28 rows → 24 cards). The public menu returns **47 cards**, ₹10–₹270.
- Handwritten corrections are recorded as final fixed prices with public notes: Chai and Samosa ₹15 (whited-out printed prices), Coffee Small ₹30 / Big ₹50, Strawberry Mojito ₹90, Chicken Fried Rice ₹130 and Chicken Biryani ₹160 (handwritten CHICKEN), Salad ₹30 (₹40 crossed out), and handwritten prices for Chicken Roll Full ₹180 and Fries Full ₹110. The handwritten **Chicken Kanti** Full ₹249 / Half ₹149 reading is flagged for counter verification (`needs_verification: true`) with an explicit note. Momos is offered Fried ₹120 / Steam ₹100.
- The original import used `breakfast-platter` for its cover; the 21 December cover-only update replaces it with the supplied `wasturwan-storefront` storefront photograph. **46 rows reuse 44 existing photo keys** and **6 rows (5 cards)** use the accurate-photo-pending placeholder: Biscuit, Plain Bread, Mutton Patty, Chicken Kanti and Mutton Kanti. No new dish photographs were downloaded; the only new Wasturwan image is the supplied storefront cover. The description notes Kashmiri Wazwan available on order.
- Tests: [`tests/cafe-wasturwan.test.mjs`](../tests/cafe-wasturwan.test.mjs) covers the manifest, import, 52 rows → 47 cards, sections, prices, notes and verification flag.

### All-café search and restaurant profiles

- `/cafes` searches across every published café/restaurant listing in one place, with restaurant, food-category, text and maximum-budget filters, sorting and pagination. Each menu keeps its own restaurant identity, categories, prices, notes and photo placeholders; suppliers are never merged.
- `/cafes/:slug` opens a restaurant’s own menu page/profile (for example `/cafes/kooks-pizzeria`, `/cafes/nescafe-iust`). The RPC resolves the stable manifest key recorded on import as well as the normalized canteen key.
- `/canteen-prices` retains its original default single-café selector and compare view; `/canteen-prices?scope=all` is the equivalent all-café RPC mode. The [expansion migration](../supabase/migrations/202612180001_expand_cafe_menus.sql) adds `scope: "all"` and `cafe_key` filters, searches dish names, variants, categories, café names and public verification notes, and returns all published café summaries. The [grouping migration](../supabase/migrations/202612210001_group_cafe_menu_cards.sql) returns one card per dish with an `options` array.
- Automatic comparisons remain between exactly two selected cafés and exclude any non-fixed/unpriced listing and any item that has more than one published listing in either selected café, because such duplicates do not identify a single comparable price. `get_canteen_menu_comparisons` remains row-based and unchanged by the grouping view.

## Import into local Supabase

Complete [local setup](setup.md#2-start-and-inspect-local-supabase), including all **twelve** migrations (the `202612180001_expand_cafe_menus.sql` expansion must be applied before importing the added restaurants, and `202612210001_group_cafe_menu_cards.sql` supplies grouped cards), and database inspection. The menu import is independent of the optional sample-profile seed. The supplied WebP files are ready to use; no photo download is needed for a normal checkout.

```sh
npx supabase migration list
npx supabase db query --read-only --file supabase/operator/inspect.sql
npm run menu:import -- --cafe nescafe-iust --instance YOUR_INSPECTED_INSTANCE_UUID
npm run menu:import -- --cafe brew-and-brink --instance YOUR_INSPECTED_INSTANCE_UUID
npm run menu:import -- --photo-update nescafe-hot-drink-cups --instance YOUR_INSPECTED_INSTANCE_UUID
npm run menu:import -- --cafe kooks-pizzeria --instance YOUR_INSPECTED_INSTANCE_UUID
npm run menu:import -- --cafe ambrosia --instance YOUR_INSPECTED_INSTANCE_UUID
npm run menu:import -- --cafe nunkun-canteen --instance YOUR_INSPECTED_INSTANCE_UUID
npm run menu:import -- --cafe tasty-delights --instance YOUR_INSPECTED_INSTANCE_UUID
npm run menu:import -- --cafe food-lounge --instance YOUR_INSPECTED_INSTANCE_UUID
npm run menu:import -- --cafe grub-tub --instance YOUR_INSPECTED_INSTANCE_UUID
npm run menu:import -- --cafe wasturwan --instance YOUR_INSPECTED_INSTANCE_UUID
```

Replace the placeholder with the inspected database UUID. Each command checks the configured local API and database container, validates every used photo’s hash/dimensions, and performs a single transaction. For the already configured checkout, the instance is `43bbe85a-f1a8-403a-8776-ee2a5a57d87f`; the original two imports, the four-drink photo update, the eleventh migration `202612180001_expand_cafe_menus.sql` and all six new restaurant imports completed on 18 December, and the 20 December photo-diversity refresh completed ten further guarded photo-update manifests (368 listings across four quarters). The hosted project `ywsloiwdmverxkzrtpvp` was upgraded on 21 December to the twelfth migration, the Wasturwan import and four cover-only storefront updates; it holds **562 menu photos**, **612 published listing rows across 9 cafés**, and `get_canteen_menu` returns **478 cards**.

Open **http://localhost:5173/canteen-prices**, **http://localhost:5173/cafes** or an individual `/cafes/<slug>` profile. Category, text, restaurant, budget and sorting controls query the database and retain their state in the URL. The default page holds 36 items, with a bounded 1–48-item RPC page size. Whole-rupee prices omit `.00`; fractional prices retain up to two decimal places.

### Attribution and repeat imports

The default operator label is `cafe-menu-import-cli`. To use your own recorded label on an initial import, add `--operator YOUR_OPERATOR_LABEL`. Imported price events set `recorded_by_operator`; later administrator events use their authenticated `recorded_by` account. Each price requires exactly one of these actors.

An initial import writes one `menu.import` audit with its café key, source and manifest SHA-256. A completed matching rerun is a no-op, preserving staff edits, withdrawals and hidden entries. A changed manifest for that completed café is rejected rather than treated as a price update. Wrong instances and catalogue/photo conflicts roll back the whole transaction. Use the administrator workflow below for ongoing maintenance.

### SQL export for another database

Use the UUID obtained by inspecting that database after its migrations are applied. `--sql` validates the manifest/photos and writes a new transaction file without connecting to or modifying a database:

```powershell
New-Item -ItemType Directory -Force .dev-seed | Out-Null
npm run menu:import -- --cafe nescafe-iust --instance YOUR_TARGET_INSTANCE_UUID --operator YOUR_OPERATOR_LABEL --sql .dev-seed/nescafe-menu.sql
```

The output file is created exclusively and must not already exist. Execute the reviewed file in one `psql` connection to that target, with `ON_ERROR_STOP=1`; the SQL itself asserts the selected instance UUID. CLI 3’s `db query` accepts only one statement and cannot execute this multi-statement import. Use [hosted deployment](operations.md#approved-hosted-deployment) for target-specific configuration and deploy the matching public images with the frontend.

## Maintain published listings

Sign in as a genuine content administrator, then open `/admin` → **Canteen prices** → **Manage price**. The current local `sample-admin` belongs to the development fixture batch and cannot maintain genuine café data; use [first-administrator setup](setup.md#appoint-the-first-administrator) for the owner’s nominated account.

1. Append a new INR price with `set`, or choose **Record no fixed price** for an unclear/additional-charge/offer/MRP/market-rate listing, and give a source/change reason in the price-history form when an amount changes. A non-fixed record is stored as an `unpriced` history event with no invented amount.
2. In **Café menu publication**, review the current amount, enter the **Public source label**, and select **Menu source type**. Leave **Menu source date (if known)** blank when unknown.
3. Choose a curated **Illustrative food photograph** (or **No photograph** for an honestly marked placeholder), set **Menu display order** (0–1000), and provide a **Publication change reason**.
4. For non-fixed listings choose the supplied **Menu price status** (`additional_charge`, `unclear`, `varies`, `mrp`, `market_rate` or `offer`) and enter the exact **Public price display** wording. A numeric set-price record must stay `fixed`; an unpriced record cannot be published as `fixed`. Optionally add a **Public menu note** and check **Flag this listing for staff / counter verification**.
5. Check **Publish the current menu price** and choose **Save menu listing**, then verify the public page. To hide a listing, clear publication and save with a reason.

Publication is linked to one specific price event. Replacing it hides the prior public listing until staff explicitly publish the replacement. Withdrawal, a latest verification revocation, reference retirement or unpublication also remove the listing. Version checks prevent stale saves; reload and review the stored listing after a conflict. Historic prices remain in append-only private history. The admin overview includes `unpriced` records in **prices requiring verification**, and the price panel lists **No fixed price** alongside the other comparison states.

## Compare published menu prices

Open `/canteen-prices?view=compare`, choose **First café** and **Second café**, or use **Swap cafés**. The `get_canteen_menu_comparisons` RPC matches published offerings by shared catalogue identity and currency, preserving variants and any established portion identity. Choosing the other café in the first selector swaps the pair automatically. Café selection carries between menu and comparison views.

The current menus share three items:

| Item | Brew and Brink | NESCAFÉ IUST | Difference |
| --- | ---: | ---: | ---: |
| Cold Coffee | ₹110 | ₹70 | ₹40 |
| Cheese Fries | ₹150 | ₹90 | ₹60 |
| Chicken Popcorn | ₹130 | ₹120 | ₹10 |

Search and category filters apply to matching items. A budget keeps a pair when either price meets the limit, retaining both amounts. Price ordering uses the lower price in each pair; **Largest difference** sorts by the absolute difference. Differences and totals are calculated before pagination. Filters and both café IDs persist in the URL; clearing filters retains the selected pair. Non-fixed/unpriced entries, offers and items with duplicate published listings in either selected café are excluded automatically; those entries remain visible with notes on the restaurant menus.

These are **listed menu prices**. Unknown serving quantities are labelled, and actual portions and availability may differ. NESCAFÉ's unspecified Tea does not automatically match Brew and Brink's Small/Large variants. Fewer than two published café menus or no shared items produces an explanatory empty state.

The existing `get_canteen_prices` API continues to require known equivalent portions, current verified evidence and recent availability checks. When confirmed serving sizes become available, use [source-backed catalogue entry](operations.md#enter-a-source-backed-offering); used comparison identities are immutable.

## Photograph provenance and updates

| Path | Purpose |
| --- | --- |
| [`scripts/data/menu-photo-sources.json`](../scripts/data/menu-photo-sources.json) | Curated Wikimedia file titles or reviewed Flickr source pages, stable keys, descriptive alt text, optional per-restaurant `path`/crop/author overrides and source metadata (558 downloaded-source records; the four supplied storefront covers are recorded directly in the photo metadata instead). |
| [`scripts/data/menu-photos.json`](../scripts/data/menu-photos.json) | Retrieved metadata, original/download URLs and hashes, author, licence, source/retrieval dates, transformations and final WebP path/dimensions/hash/size (562 locked records, including four supplied café storefront covers). |
| [`public/images/<restaurant>/`](../public/images/) and [`public/images/menu/`](../public/images/menu/) | Locally served WebP photographs; per-restaurant folders for new menus plus the shared/legacy menu folder. Referenced files are hash- and dimension-checked during import. |
| [`scripts/prepare-menu-photos.mjs`](../scripts/prepare-menu-photos.mjs) | Operator-only licensed-photo download and raster normalization tool. Supports per-restaurant relative `path`, batched Commons metadata, retry on rate limiting/server errors, host normalization and explicit public-domain `license_url` overrides. |

For new source selections, edit the source list and run `npm run menu:photos`, or select specific keys with `npm run menu:photos -- PHOTO_KEY`. Matching existing files are hash-checked and reused. The tool requires complete attribution and accepts the recorded CC BY, CC BY-SA, CC0 or public-domain licences from Wikimedia. A Flickr source records its exact `source_url` and reviewed taken `source_date`; the tool checks the live source identity, author, CC BY/CC BY-SA licence and display-image identity before downloading. It auto-orients, strips metadata and converts photographs to WebP through the real image decoder; the UI crops them to fit. No external photograph requests are made by the application.

Visually inspect each photograph and its source page, then check the final mobile/desktop crop. The preparation tool validates raster data and metadata; selection still requires checking the actual subject and photographic provenance. Keep the credits in [asset notes](../ASSET-NOTES.md) synchronized and retain each image’s applicable licence, including share-alike terms for adaptations.

For an already imported café, keep existing photo keys, files and metadata stable. A replacement should use a new key/path, be added to `private.menu_photos` through an explicit operator update or a subsequent café import, and then be selected in the administrator publication form. The original completed import manifest remains the record of the first load. Preparing new files alone does not update database photo metadata.

### Apply the four-drink NESCAFÉ photo update

For an existing imported database, inspect its UUID and run only:

```sh
npm run menu:import -- --photo-update nescafe-hot-drink-cups --instance YOUR_INSPECTED_INSTANCE_UUID
```

[`nescafe-hot-drink-cups.json`](../scripts/data/cafes/photo-updates/nescafe-hot-drink-cups.json) targets exactly **Cappuccino → `takeaway-cappuccino`**, **Cafe Latte → `takeaway-latte`**, **Cafe Mocha → `takeaway-mocha`**, **Hot Chocolate → `takeaway-hot-chocolate`**, and the Cappuccino cover. The guarded transaction inserts missing immutable photo metadata, updates these four photo pointers and increments their listing versions; publication, source labels, prices, other listings, Brew and Brink and profiles remain unchanged. One `menu.photos.update` audit records the plan's manifest hash, cover and item count (plus the full item list when it fits within the audit size limit) separately from the original imports. A matching rerun is a no-op, including after later staff edits. Different completed content, stale pointers/covers, metadata conflicts and wrong instances reject the entire transaction.

For a fresh database, use all three setup commands above: original NESCAFÉ import, Brew and Brink import, then this photo update. Do **not** blindly run the older [`nescafe-disposable-cups.json`](../scripts/data/cafes/photo-updates/nescafe-disposable-cups.json) plan as well; it targets a different historical scope and shares the cover/coffee pointers. If an older plan or staff edit already changed them, inspect and prepare a new explicit plan instead of bypassing the conflict guards.

### Apply the supplied café storefront covers (21 December 2026)

Four cover-only plans replace the illustrative café covers with the user-supplied storefront photographs. Each plan has `items: []`, validates its new photo bytes/hash/dimensions and metadata, inserts the `private.menu_photos` row and updates only `public.canteens.menu_cover_photo_key` inside the same guarded transaction. The paper trail remains one `menu.photos.update` receipt per café. Credits, source files, dimensions and hashes are in [asset notes](../ASSET-NOTES.md#supplied-café-storefront-covers-21-december-2026).

| Manifest | Café | Cover replacement |
| --- | --- | --- |
| [`nescafe-iust-storefront-cover.json`](../scripts/data/cafes/photo-updates/nescafe-iust-storefront-cover.json) | NESCAFÉ IUST | `takeaway-cappuccino` → `nescafe-iust-storefront` |
| [`wasturwan-storefront-cover.json`](../scripts/data/cafes/photo-updates/wasturwan-storefront-cover.json) | WASTURWAN CAFE | `breakfast-platter` → `wasturwan-storefront` |
| [`nunkun-canteen-storefront-cover.json`](../scripts/data/cafes/photo-updates/nunkun-canteen-storefront-cover.json) | NUNKUN CANTEEN | `non-veg-thali` → `nunkun-canteen-storefront` |
| [`brew-and-brink-storefront-cover.json`](../scripts/data/cafes/photo-updates/brew-and-brink-storefront-cover.json) | BREW AND BRINK | `takeaway-latte` → `brew-and-brink-storefront` |

Run the NESCAFÉ cover plan **after** `nescafe-hot-drink-cups`, because it replaces that plan's `takeaway-cappuccino` cover. On the hosted project `ywsloiwdmverxkzrtpvp` (`9e4a69ac-a11f-47cd-b94a-16dd84ebed76`) all four were applied on 21 December 2026:

```sh
npm run menu:import -- --photo-update nescafe-iust-storefront-cover --instance YOUR_INSPECTED_INSTANCE_UUID
npm run menu:import -- --photo-update wasturwan-storefront-cover --instance YOUR_INSPECTED_INSTANCE_UUID
npm run menu:import -- --photo-update nunkun-canteen-storefront-cover --instance YOUR_INSPECTED_INSTANCE_UUID
npm run menu:import -- --photo-update brew-and-brink-storefront-cover --instance YOUR_INSPECTED_INSTANCE_UUID
```

The UI now shows **“Café photograph”** for keys ending in `-storefront` and keeps **“Illustrative photograph”** and the illustrative alt suffix for the remaining licensed dish photographs. A matching rerun is a no-op; stale covers, changed metadata, wrong instances or empty plans with no cover are rejected atomically.

To export for a separately inspected target without modifying it:

```sh
npm run menu:import -- --photo-update nescafe-hot-drink-cups --instance YOUR_TARGET_INSTANCE_UUID --operator YOUR_OPERATOR_LABEL --sql .dev-seed/nescafe-hot-drink-cups.sql
```

Create the ignored output directory first and use a new filename. Execute the reviewed SQL after that target's original import, following the [SQL export requirements](#sql-export-for-another-database); deploy the matching public WebPs with the frontend. A GitHub push alone does not update another database.

<!-- menu-photo-diversity-start -->
### Menu photo diversity refresh (20 December 2026)

On the user's request, repeated dish photographs were replaced across menu variants with distinct openly licensed Wikimedia Commons photographs, and tea/coffee photographs showing ordinary cups were replaced with real disposable-cup photographs. Each quarter below was added to [`scripts/data/menu-photo-sources.json`](../scripts/data/menu-photo-sources.json), downloaded and locked in [`scripts/data/menu-photos.json`](../scripts/data/menu-photos.json) with `npm run menu:photos`, then applied by a guarded `npm run menu:import -- --photo-update <manifest>` transaction. Every applied manifest is kept under [`scripts/data/cafes/photo-updates/`](../scripts/data/cafes/photo-updates/); the existing kept photographs, files, covers, prices, publication state and profiles were not changed. Duplicate supplied listings sharing a name and variant are updated together by the guarded transaction.

| Quarter | Manifest | Café | Listings updated | New photo keys | Applied at (UTC) | Audit manifest SHA-256 |
| --- | --- | --- | --- | --- | --- | --- |
| Q1 | [`kooks-photo-diversity-1.json`](../scripts/data/cafes/photo-updates/kooks-photo-diversity-1.json) | KOOKS PIZZERIA | 92 | 92 (quarter total) | 2026-12-20T11:52:01.079792+00:00 | `c6bdcf1181ffab6af1e1a2cea1b21bab4113d6ac88fd3ab6c179337f83cda833` |
| Q2 | [`kooks-photo-diversity-2.json`](../scripts/data/cafes/photo-updates/kooks-photo-diversity-2.json) | KOOKS PIZZERIA | 47 | 92 (quarter total) | 2026-12-20T12:17:02.749073+00:00 | `5e55797815240be767da48d99acf20bfed457c2fb82e0bc4aadfd2dad5bd1362` |
| Q2 | [`food-lounge-photo-diversity-1.json`](../scripts/data/cafes/photo-updates/food-lounge-photo-diversity-1.json) | FOOD LOUNGE | 45 | 92 (quarter total) | 2026-12-20T12:17:14.809962+00:00 | `d6e7e179041de9c20d0676e098b16c3287c6e2d9c4bd6ba8b61eb248b14ee2de` |
| Q3 | [`food-lounge-photo-diversity-2.json`](../scripts/data/cafes/photo-updates/food-lounge-photo-diversity-2.json) | FOOD LOUNGE | 15 | 92 (quarter total) | 2026-12-20T12:21:49.460966+00:00 | `06c55beefbe02ade0dd4bb0dace5d831e5fdb6197218830ce6ff4fa4edb7c1f4` |
| Q3 | [`grub-tub-photo-diversity.json`](../scripts/data/cafes/photo-updates/grub-tub-photo-diversity.json) | GRUB TUB | 46 | 92 (quarter total) | 2026-12-20T12:22:01.484438+00:00 | `69ee3279282aba5e64fc67948c1a35982b029476cdd2736093434ec2275ab172` |
| Q3 | [`ambrosia-photo-diversity-1.json`](../scripts/data/cafes/photo-updates/ambrosia-photo-diversity-1.json) | AMBROSIA | 31 | 92 (quarter total) | 2026-12-20T12:22:20.385072+00:00 | `ce6aa4dcdb659dcb07084681dd55b0aff3b4bd6db6e757e2a599368916361b65` |
| Q4 | [`ambrosia-photo-diversity-2.json`](../scripts/data/cafes/photo-updates/ambrosia-photo-diversity-2.json) | AMBROSIA | 13 | 92 (quarter total) | 2026-12-20T12:27:06.283222+00:00 | `e77accaad976300daa2480f42816714a5fb0714c63d95c68f201777ccf50d9aa` |
| Q4 | [`nunkun-photo-diversity.json`](../scripts/data/cafes/photo-updates/nunkun-photo-diversity.json) | NUNKUN CANTEEN | 32 | 92 (quarter total) | 2026-12-20T12:27:08.081783+00:00 | `aabf92ac637a9b47412f52fe1a73753e429eda6e43f47105c8d7eb5ed3901d23` |
| Q4 | [`tasty-photo-diversity.json`](../scripts/data/cafes/photo-updates/tasty-photo-diversity.json) | TASTY DELIGHTS | 24 | 92 (quarter total) | 2026-12-20T12:27:10.011695+00:00 | `5a3fc0a589021fcf20e880bb2bc70e5cfc2021688ce0a171f5c9b6148cde3c8b` |
| Q4 | [`nescafe-photo-diversity.json`](../scripts/data/cafes/photo-updates/nescafe-photo-diversity.json) | NESCAFÉ IUST | 15 | 92 (quarter total) | 2026-12-20T12:27:11.802063+00:00 | `fa94a2bcc0fb9d4fce90f667e6e6ed3a622b8212019ee42d774b665fdcc0cfb4` |
| Q4 | [`brew-photo-diversity.json`](../scripts/data/cafes/photo-updates/brew-photo-diversity.json) | BREW AND BRINK | 8 | 92 (quarter total) | 2026-12-20T12:27:13.580677+00:00 | `dce5acb09127a8ec2a8f4df69e0112a13ca9051c886768c32bb6df367f516537` |

**Applied so far:** **368 listings** across **4 quarter(s)** have new photographs; the local database now holds **558 menu photo records**. Full credits are in [asset notes](../ASSET-NOTES.md#menu-photo-diversity-refresh-20-december-2026). A completed matching rerun is a no-op; changed content, stale pointers or wrong instances are rejected atomically.
<!-- menu-photo-diversity-end -->

### Grouped menu cards (21 December 2026)

The public RPC groups published rows in `private.published_canteen_menu_cards` by canteen, food category/section and normalized dish display name. The same dish name in different sections remains separate. Each card carries all underlying rows in `options` (variant, amount, price status/display, notes, photo), while top-level fields expose the minimum fixed amount, maximum amount, grouped fixed price status (ranges are rendered by the UI when options differ), a flag if any option needs verification and aggregated distinct public notes. Search matches any option; budgets include a card when any option fixed amount is within the limit; sorting by lowest/highest uses the group minimum/maximum fixed amount. Card counts (directory, categories and café facts) are grouped counts. `get_canteen_menu_comparisons` remains row-based and unchanged, so automatic comparison exclusions still see duplicate rows.

## Add the next café

Add one café at a time from its supplied source. Create a new `scripts/data/cafes/<key>.json` using an existing manifest as the pattern, preserving exact names, INR amounts and any supplied size/variant or portion labels. For a text source, set `source.kind` to `text`, preserve the verbatim Markdown at `scripts/data/cafes/sources/<source-file>.md` and retain its SHA-256 hash as the supplied menus do. Record only known dates/location details (`observed_on: null` when unknown). For entries without a fixed numeric price, omit `price` and set `price_status` plus exact `price_display`; add `needs_verification`/`public_note` when ambiguity or duplicate listings require review. Duplicate supplied listings may share a name/variant and are preserved as separate rows. Choose credited real photographs, add their source records with an optional per-restaurant `path`, prepare/review them and update the attribution document; use `photo_key: null` when no accurate licensed photograph exists and report the placeholder. Import with `--cafe <key>` and the inspected instance UUID. Compatible genuine categories/items can be reused; café-specific sections are stored on the listing rather than changing shared catalogue categories.

The café chooser and all-café directory appear when more than one café has published listings. Run the relevant SQL/import/browser checks and verify that café’s names, prices, non-fixed notes, credits/placeholders, filters and layout against the real local service before handoff. Current executed results are recorded in [the implementation report](implementation-report.md#café-comparison-fix-10-november-2026). The six supplied menus added on 18 December 2026 are covered by [`tests/cafe-all-menus.test.mjs`](../tests/cafe-all-menus.test.mjs) (501 listings → 374 cards, duplicates, non-fixed/unpriced publication, all-café search, comparison exclusions, per-restaurant photos and profiles); Wasturwan Cafe is covered by [`tests/cafe-wasturwan.test.mjs`](../tests/cafe-wasturwan.test.mjs).
