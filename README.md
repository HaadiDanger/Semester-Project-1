# IUST Orbit

A Supabase-backed campus directory, portfolio and café-menu application with canteen comparisons, built with React, Vite, JavaScript, Tailwind CSS and Framer Motion.

The soft-dark campus-field-guide identity pairs charcoal green with sage, warm copper and off-white, using Archivo body text and Newsreader headlines. Existing routes, interactions and the responsive editor are retained. Desktop retains three angled CSS orbits, gradient trails, glowing satellites, a breathing halo and gently floating profile cards. Phones keep the full three-orbit animation with lighter shadows and the full-bleed background sheen stopped to save paint work; ambient motion pauses offscreen or in a hidden tab, and reduced motion stops it. Fictional portraits remain replaced with initials and neutral artwork. See the [design references](docs/implementation-report.md#editorial-refinement-12-november-2026), [premium orbit refinement](docs/implementation-report.md#premium-orbit-refinement-13-november-2026) and [phone optimization](docs/implementation-report.md#phone-optimization-and-lan-preview-13-november-2026).

## Run the local application

The local setup, checked on **12 November 2026**, has **45 publicly listed sample profiles**, **BREW AND BRINK’s 29-listing menu** and **NESCAFÉ IUST’s 30-item menu**. Seven further supplied café/restaurant menus (**KOOKS PIZZERIA**, **AMBROSIA**, **NUNKUN CANTEEN**, **TASTY DELIGHTS**, **FOOD LOUNGE**, **GRUB TUB** and **WASTURWAN CAFE**, 553 listings → 421 cards) are imported through the same database-backed café system; see **[Browse campus cafés](#browse-campus-cafés)** for current database status. Anas Tech has been removed from public discovery, its profile page and public photo access. Café names, menu items and prices are stored in Supabase, alongside profile/photo/portfolio data. Keep Docker Desktop running and use Node.js 24.

For this configured checkout, restart from the repository root. In one terminal:

```sh
npx supabase start
npm run edge:prepare
npx supabase functions serve --env-file .env.functions.local
```

In a second terminal:

```sh
npm run dev -- --host 127.0.0.1 --port 5173 --strictPort
```

Open **http://localhost:5173**. Supabase retains the database between restarts. For a fresh checkout, run `npm ci` and follow **[Local Supabase setup](docs/setup.md)** to inspect the database and generate the ignored configuration with `npm run connect:local`.

### Test on your phone (same network)

Keep Docker, local Supabase and the Edge Functions terminal running. In another terminal, run:

```sh
npm run preview:phone
```

Open the printed **Phone preview** URL on a phone connected to the **same router/Wi-Fi** as this computer. For this PC on **13 November 2026**, it is **[http://192.168.29.174:4175/](http://192.168.29.174:4175/)**. The address can change after reconnecting; rerun the command to see the current link. Keep the preview terminal and PC running. A guest Wi-Fi network that isolates devices will not work. This is a local-network link, not an internet deployment.

The command builds a separate, production-optimized snapshot into a temporary directory and serves only built public files, not the development workspace. Its same-origin proxy permits anonymous public directory/profile/menu/image reads; browser tokens and cookies are not forwarded. Sign-in, uploads, administration and account changes are disabled **only in this preview**. Use the normal application for those flows. Source edits require restarting the phone preview. Ctrl+C stops it and removes its temporary build. Optional overrides: `npm run preview:phone -- --host YOUR_ASSIGNED_PRIVATE_LAN_IP --port 4175`.

Use **Show performance meter**, or append **`/?perf=1`**, for estimated rAF FPS, frame gaps over 50ms and JS heap where the browser supports it. **JS heap is not total phone/browser RAM**: it excludes images, GPU buffers and browser processes, and some browsers do not report it. Close the meter for a clean usage test, scroll through the directory and both café menus, switch pages repeatedly, then background/reopen the browser. Physical-phone smoothness and RAM still need an on-device check.

### Browse campus cafés

Open **http://localhost:5173/cafes** for search across all published restaurant menus, with restaurant, category, text and maximum-budget filters and links to each restaurant’s own profile. Individual profiles are at **`/cafes/<slug>`** (for example `/cafes/kooks-pizzeria`, `/cafes/ambrosia`, `/cafes/nescafe-iust`). **http://localhost:5173/canteen-prices** retains the **Choose café** view, defaulting to one café.

The original menus are **BREW AND BRINK** (**29 listings in five sections → 27 cards**, ₹15–₹170, supplied Small/Large sizes grouped on one Tea card and one Coffee card) and **NESCAFÉ IUST** (**30 listings in four sections → 30 cards**, ₹15–₹120). Their names and amounts come from the supplied menus; food photographs are real, credited illustrations served locally. NESCAFÉ’s four-drink disposable-cup photo update uses distinct drink-appropriate photographs; prices and Brew and Brink are unchanged.

The six supplied restaurant menus add **501 listings (374 cards)** with every supplied price, portion/variant, duplicate and offer preserved, and **WASTURWAN CAFE** adds **52 listings (47 cards)**:

| Restaurant | Listings | Cards | Fixed INR | Non-fixed | Flagged for verification | Photo placeholders |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **KOOKS PIZZERIA** | 160 | 98 | 153 | 7 | 16 | 0 |
| **AMBROSIA** | 91 | 60 | 91 | 0 | 0 | 3 |
| **NUNKUN CANTEEN** | 55 | 54 | 53 | 2 | 1 | 3 |
| **TASTY DELIGHTS** | 36 | 35 | 34 | 2 | 2 | 1 |
| **FOOD LOUNGE** | 88 | 67 | 87 | 1 | 0 | 2 |
| **GRUB TUB** | 71 | 60 | 70 | 1 | 6 | 1 |
| **WASTURWAN CAFE** | 52 | 47 | 52 | 0 | 1 | 6 |
| **Total** | **553** | **421** | **540** | **13** | **26** | **16** |

Non-fixed listings (additional charges, unclear prices, MRP, market rate, varies, offers) carry exact supplied wording, never an invented amount, and are excluded from automatic comparisons. Duplicate and size-variant database rows are preserved; `get_canteen_menu` shows **one card per dish per section** with every size/portion/listing in an options list (for example one Tea card ₹15–₹30, one Veggie Town card with six options, one Simple Fries card ₹99–₹149). Same-name dishes in different sections remain separate cards. Flagged entries show **Needs verification**; **19 cards** are flagged and **13 cards** show **“Accurate photo pending”**. Wasturwan’s handwritten corrections are fixed prices with notes, with handwritten Chicken Kanti Full ₹249 / Half ₹149 flagged for counter verification. **135 newly downloaded** Wikimedia Commons photos were added alongside reused credited files (Wasturwan reuses existing photos), bringing the library to **190 WebP photos** before the 20 December 2026 photo-diversity refresh, **558 WebP photos** after its four quarterly updates, and **562 WebP photos** after four user-supplied café storefront covers were added on 21 December 2026, served from `public/images/<restaurant>/` and `public/images/menu/`. Credits and the placeholder table are in **[asset notes](ASSET-NOTES.md#additional-café-and-restaurant-photographs-18-december-2026)** and the [supplied café storefront covers](ASSET-NOTES.md#supplied-café-storefront-covers-21-december-2026).

The original cafés, NESCAFÉ's four-drink photo update, the six added restaurant menus and Wasturwan Cafe are applied in the hosted database. On 21 December the twelfth migration `202612210001_group_cafe_menu_cards.sql`, the Wasturwan import and four cover-only storefront photo updates were applied to hosted instance `9e4a69ac-a11f-47cd-b94a-16dd84ebed76`; `get_canteen_menu` returns **478 cards from 612 listing rows across nine cafés** and all **562 photos** are stored in `private.menu_photos`. On a fresh database, apply all **twelve** migrations, inspect the instance UUID and run:

```sh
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
npm run menu:import -- --photo-update nescafe-iust-storefront-cover --instance YOUR_INSPECTED_INSTANCE_UUID
npm run menu:import -- --photo-update wasturwan-storefront-cover --instance YOUR_INSPECTED_INSTANCE_UUID
npm run menu:import -- --photo-update nunkun-canteen-storefront-cover --instance YOUR_INSPECTED_INSTANCE_UUID
npm run menu:import -- --photo-update brew-and-brink-storefront-cover --instance YOUR_INSPECTED_INSTANCE_UUID
```

Live verification on 18 December applied the expansion migration and six imports atomically to the local database; the all-café RPC returned **8 cafés and 560 listings** (501 new plus 59 existing). On 21 December the grouping migration, Wasturwan import and four café storefront cover updates were applied to the hosted project `ywsloiwdmverxkzrtpvp` (`https://iust-orbit.vercel.app`), which returns **9 cafés and 478 cards from 612 listings**, with duplicate/variant options, 19 flagged cards and 13 photo-placeholder cards preserved. Local and hosted targets are separate: a GitHub push or frontend deploy does not apply database changes.

Open **[Compare prices](http://localhost:5173/canteen-prices?view=compare)** to choose two cafés and compare matching published menu items side by side, with lower-price highlights, differences and budget filters. Size variants stay separate and unknown serving quantities are labelled; non-fixed/unpriced entries and duplicate listings are excluded from automatic comparisons. See **[Café setup and maintenance](docs/cafes.md)** for source records, repeatable imports, publication controls and the photograph workflow.

### Send account emails with Resend

Run **`npm run email:setup:resend`** with a **verified Resend sending domain**, **API key**, and **test-recipient inbox** ready. The command prompts privately for the key, checks Resend, sends a test email and saves server-side SMTP settings. Restart Supabase with `npx supabase stop` followed by `npx supabase start`, then restart the Edge Functions terminal. Signup confirmations and password-reset emails will use Resend. See **[Email setup](docs/email.md)** for domain setup, hosted Supabase settings and delivery checks. Gmail setup is available through `npm run email:setup`.

Resend support is ready; external delivery awaits your sender credentials. Until activation, this local stack captures account emails in its development mailbox.

### Create your profile and upload photos

1. Open **http://localhost:5173/sign-up** and create your own application account with a password of at least 12 characters.
2. Find your confirmation email in your inbox after email setup, or in the local mailbox at **http://127.0.0.1:54324** before setup. Open its link in the **same browser** where you registered.
3. Go to **My profile**, enter your name/bio, choose **Upload your photo**, and add portfolio entries/images as desired.
4. Click **Save draft**, then **Preview saved profile**. JPEG, PNG and WebP are supported up to 5 MiB and 4096 px per side.

Your draft and uploads can be saved now. Normal public submission requires academic details and independent eligibility/content review; official programmes still await owner-supplied data. Sample accounts use initials, so use your own account for your profile photo.

Browser configuration contains only the Supabase URL, publishable/legacy anonymous key and public application URL. Server keys and fixture passwords stay in ignored operator files; Vite denies HTTP access to those files.

For a production bundle and local preview:

```sh
npm run build
npm run preview
```

## Included flows

- Registration, email-confirmation handling, sign-in, recovery and sign-out.
- Auth-owned drafts, up to 12 portfolio entries, optional contact links and per-item/photo audiences.
- Separate campus-eligibility and content review, publication controls, reports and profile-deletion requests.
- Database discovery with combined filters, counts, pagination, spotlight profiles and detail pages.
- Administrator account review, reference editing/merges, role management, settings and audit history.
- Database-backed campus café menus for **nine cafés/restaurants** (original BREW AND BRINK and NESCAFÉ IUST plus the six supplied restaurants and WASTURWAN CAFE), with per-restaurant profiles at `/cafes/<slug>`, all-café search at `/cafes`, one grouped card per dish with all size/portion options, source-labelled INR prices, non-fixed/offer wording, verification flags, real food-photo credits/placeholders and administrator publication controls.
- Side-by-side published-menu comparisons in INR, café swapping and URL-persisted filters, excluding non-fixed/unpriced entries and duplicate listings from automatic matching. The exact-portion verification API, append-only price history and private source evidence support administrator checks with **30-day** freshness.
- Private raster uploads, metadata-stripped WebP processing, permission-checked image streaming and a cleanup worker.
- An opt-in, loopback-only seed of **45 labelled development profiles**, including Mustafa Shahzad and Hashim. It creates 46 fixture Auth accounts including a sample administrator; 45 is a dataset size, not an enrollment limit. `npm run seed:dev -- --profiles-only` creates no canteen fixtures and preserves genuine café data. Ordinary reruns preserve the manifest's saved scope; illustrative comparison cases require a separate explicit opt-in.

Approved, opted-in public profiles, published café menus and qualifying comparison prices support anonymous reads. Real university references and eligibility decisions still need operator input; further cafés are added from supplied menus, one at a time. Contact links replace the former placeholder Connect action; messaging is not implemented.

Profiles are stored in Supabase. Old prototype `iust-connect-draft` and `iust-connect-published` localStorage entries are neither imported nor published; the Supabase sign-in session uses the separate `iust-connect-auth` key.

## Verification

```sh
npm test
npx playwright install chromium
npm run test:browser
npm run lint
npm run build
```

On **13 November 2026**, the completed phone/orbit changes passed **91/91 Node tests**, a single **48/48 full Chromium run with zero retries**, lint and the production build. Coverage includes normal Auth/editor/admin/privacy flows, both café menus/comparisons at **360, 768, 1024, 1440 and 1920px**, phone/touch landscape, offscreen/background motion pauses, deferred/cancelled photos, blob cleanup and lazy routes. The suite uses the actual frontend and application SQL with explicitly doubled HTTP/Auth/Storage. Separate, **unmocked production LAN** checks passed at four phone/touch sizes with both menus, preview restrictions and diagnostic cleanup. At **390×844 / DPR 3 / 6× desktop CPU slowdown**, the production preview sampled about **60 rAF FPS**, no intervals over 50ms, and **4.774 MB post-GC JS heap**. Heap is essentially unchanged from baseline; continuous hero effects dropped **11 → 2**. These are not total RAM, physical-phone smoothness, cross-browser or complete accessibility audit results. See the [phone measurements and limits](docs/implementation-report.md#measured-performance-and-limits) and [verification record](docs/implementation-report.md#5-executed-verification).

The earlier **10 November** real-local checks confirmed all **ten migrations**, the three shared menu items, both prices, budget filtering and café swapping; SQL lint reported **32 warnings and no errors**. The visual refinement made no database changes. The separate **12 November** guarded photo transaction changed only four NESCAFÉ listing photo pointers/versions and its cover, inserted missing photo metadata and recorded one audit. Before/after checks confirmed unchanged prices, publication, Brew and Brink, profile/account data and Storage; inventory remains **2 cafés, 59 published listings and 45 public profiles**.

Real local Auth/PostgREST/Storage/Edge integration, profile/portfolio persistence and confirmation/resend/password-recovery flows also passed. See the [implementation report](docs/implementation-report.md) for evidence and remaining acceptance work. External email activation requires sender credentials through [email setup](docs/email.md).

## Handoff documents

- [Setup and local verification](docs/setup.md)
- [Imported profile history and removal](docs/profiles.md)
- [Café menus, imports and maintenance](docs/cafes.md)
- [Resend and Gmail account-email setup](docs/email.md)
- [Operations, moderation, retention, recovery and deployment](docs/operations.md)
- [Implementation and verification report](docs/implementation-report.md)
- [Asset provenance and font licenses](ASSET-NOTES.md)
- [Historical architecture package](docs/architecture/README.md)

Implementation branch: [`feat/supabase-campus-platform`](https://github.com/HaadiDanger/Semester-Project-1/tree/feat/supabase-campus-platform), based on `bc5af7d612b9d9481d9bd668c8014c74fb47af73`. The application and Supabase services run locally. A GitHub push publishes the source; database migrations, menu imports and application hosting are separate deployment steps.
