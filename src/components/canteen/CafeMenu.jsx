import { Link, useSearchParams } from "react-router-dom"
import { BookOpen, Coffee, MapPin, SlidersHorizontal, Store } from "lucide-react"
import { useDebounced, useRpc } from "../../hooks/useRpc"
import { setupError } from "../../lib/supabase"
import { money } from "../../utils/prices"
import SearchBar from "../SearchBar"
import Pagination from "../Pagination"
import { ErrorState, LoadingState, SetupNotice } from "../AsyncState"
import MenuPhoto, { PhotoCredit } from "./MenuPhoto"

const defaults = { query: "", category: "", canteen: "", budget: "", sort: "menu", page: 1, scope: "" }
const isStorefrontPhoto = photo => /-storefront$/.test(photo?.key || "")
const pageSize = 36
const menuDate = date => new Intl.DateTimeFormat("en-IN", { dateStyle: "medium", timeZone: "UTC" }).format(new Date(date))

const nonFixedLabels = {
  additional_charge: "Additional charge",
  unclear: "Price needs verification",
  varies: "Price varies",
  mrp: "As per MRP",
  market_rate: "Market rate",
  offer: "Offer",
}

function optionPriceText(option) {
  if (option.amount !== null && option.amount !== undefined) return money(option.amount)
  return option.price_display || nonFixedLabels[option.price_status] || "Price not supplied"
}

function optionLabel(option, index) {
  if (option.variant) return option.variant
  if (option.portion) return option.portion
  if (option.serving_quantity !== null && option.serving_quantity !== undefined) return option.unit ? `${option.serving_quantity} ${option.unit}` : String(option.serving_quantity)
  return `Listing ${index + 1}`
}

function priceText(item) {
  if (item.amount !== null && item.amount !== undefined) {
    if (item.max_amount !== null && item.max_amount !== undefined && Number(item.max_amount) !== Number(item.amount)) return `${money(item.amount)}–${money(item.max_amount)}`
    return money(item.amount)
  }
  return item.price_display || nonFixedLabels[item.price_status] || "Price not supplied"
}

function priceLabel(item) {
  const grouped = item.options?.length > 1
  if (item.amount !== null && item.amount !== undefined) return item.source_kind === "photograph" ? (grouped ? "Menu-board prices" : "Menu-board price") : (grouped ? "Listed menu prices" : "Listed menu price")
  return nonFixedLabels[item.price_status] || "Price not fixed"
}

export default function CafeMenu({ fixedCafeKey = "", allCafes = false }) {
  const [params, setParams] = useSearchParams()
  const raw = Object.fromEntries([...params].filter(([key]) => Object.hasOwn(defaults, key)))
  const filters = { ...defaults, ...raw, scope: fixedCafeKey ? "" : allCafes ? "all" : (raw.scope || "") }
  const page = Math.max(1, Math.min(100000, Number.parseInt(filters.page, 10) || 1))
  const query = useDebounced(filters.query), budget = useDebounced(filters.budget)
  const rpcFilters = { ...filters, query, budget, page, page_size: pageSize }
  if (fixedCafeKey) rpcFilters.cafe_key = fixedCafeKey
  if (allCafes) rpcFilters.scope = "all"
  const result = useRpc("get_canteen_menu", { p_filters: rpcFilters })
  const cafe = result.data?.canteen, items = result.data?.items || [], categories = result.data?.categories || [], canteens = result.data?.canteens || []
  const allMode = Boolean(result.data?.scope === "all" || allCafes || filters.scope === "all") && !fixedCafeKey
  const missingCafe = Boolean(fixedCafeKey && result.data && !cafe)
  const selectedRestaurant = allMode && filters.canteen ? canteens.find(row => row.id === filters.canteen) : null
  const photographed = cafe?.source_kind === "photograph"
  const filtered = [filters.query, filters.category, filters.budget, allMode ? filters.canteen : ""].some(Boolean) || filters.sort !== "menu"
  function change(next, keepPage = false) {
    const value = { ...filters, ...next, ...(!keepPage ? { page: 1 } : {}), ...(allCafes ? { scope: "all" } : {}) }
    delete value.cafe_key
    const nextParams = Object.fromEntries(Object.entries(value).filter(([key, item]) => item !== "" && String(item) !== String(defaults[key]) && !(allCafes && key === "scope")))
    setParams(nextParams, { replace: true })
  }
  function clear() {
    if (fixedCafeKey) { setParams({}, { replace: true }); return }
    if (allCafes) { setParams(filters.canteen ? { canteen: filters.canteen } : {}, { replace: true }); return }
    const base = {}
    if (filters.scope === "all") base.scope = "all"
    if (filters.canteen) base.canteen = filters.canteen
    setParams(base, { replace: true })
  }
  function chooseCafe(value) {
    if (allCafes) { change({ canteen: value }); return }
    if (value === "all") change({ ...defaults, scope: "all" })
    else change({ ...defaults, scope: "", canteen: value })
  }
  if (setupError) return <SetupNotice />
  const totalItems = canteens.reduce((sum, row) => sum + row.item_count, 0)
  return <section aria-label="Campus café menus">
    {!fixedCafeKey && canteens.length > 1 && <label className="filter-label cafe-selector"><span>{allCafes ? "Restaurant" : "Choose café"}</span><select className="filter-select" value={allMode ? filters.canteen : filters.canteen || cafe?.id || ""} onChange={event => chooseCafe(event.target.value)}>{allMode && <option value="">All cafés · {totalItems} items</option>}{canteens.map(row => <option key={row.id} value={row.id}>{row.name} · {row.item_count} items</option>)}</select></label>}
    {allMode && <div className="cafe-all-hero">
      <div><span className="cafe-kicker"><Store size={15} aria-hidden="true" />IUST Orbit café guide</span><h2 className="serif-title">All campus cafés & restaurants.</h2><p className="cafe-description">Search every published menu by dish, restaurant, category or budget. Each kitchen keeps its own menu, prices, portions and notes.</p></div>
      <div className="cafe-directory" aria-label="Restaurant profiles">{canteens.map(row => <Link key={row.id} to={`/cafes/${row.slug || row.key}`} className={`cafe-directory-card${filters.canteen === row.id ? " is-selected" : ""}`}><strong>{row.name}</strong><span>{row.item_count} items{row.needs_verification_count ? ` · ${row.needs_verification_count} to verify` : ""}</span>{row.location && <small><MapPin size={12} aria-hidden="true" />{row.location}</small>}</Link>)}</div>
    </div>}
    {cafe && <>
      <div className="cafe-hero"><div className="cafe-hero-body"><span className="cafe-kicker"><Coffee size={15} aria-hidden="true" />Your campus coffee stop</span><h2 className="serif-title">{cafe.name}</h2>{cafe.subtitle && <p className="cafe-subtitle">{cafe.subtitle}</p>}{cafe.location && <p className="cafe-location"><MapPin size={15} aria-hidden="true" />{cafe.location}</p>}<p className="cafe-description">{cafe.description || "Take a look at the menu and find something for your next break."}</p>
        <div className="cafe-facts"><div><strong>{cafe.item_count}</strong><span>menu items</span></div><div><strong>{cafe.min_price !== null && cafe.min_price !== undefined ? `${money(cafe.min_price)}–${money(cafe.max_price)}` : "Varies"}</strong><span>{photographed ? "menu-board range" : "menu price range"}</span></div><a className="btn btn-primary" href="#cafe-menu">Explore menu<BookOpen size={16} aria-hidden="true" /></a></div>
        {cafe.needs_verification_count > 0 && <p className="cafe-verification-summary">{cafe.needs_verification_count} {cafe.needs_verification_count === 1 ? "item needs" : "items need"} counter verification.</p>}
        <div className="cafe-profile-links">{cafe.key && !fixedCafeKey && <Link className="text-link" to={`/cafes/${cafe.slug || cafe.key}`}>Open café profile</Link>}<Link className="text-link" to="/cafes">Browse all cafés</Link></div>
      </div><figure className="cafe-cover"><MenuPhoto photo={cafe.cover_photo} priority illustrative={!isStorefrontPhoto(cafe.cover_photo)} /><figcaption>{isStorefrontPhoto(cafe.cover_photo) ? "Café photograph" : "Illustrative photograph"}<PhotoCredit photo={cafe.cover_photo} /></figcaption></figure></div>
      <div className="menu-provenance"><BookOpen size={17} aria-hidden="true" /><p><strong>{photographed ? "Prices from the menu board." : "Prices from the supplied menu."}</strong> {photographed ? "Sizes and repeated listings for one dish are shown together on one card. Confirm availability and serving sizes at the counter." : "Sizes, offers, non-fixed charges and unclear entries are shown as supplied; repeated listings for one dish appear as options on one card. Confirm availability and portions at the counter."}</p></div>
    </>}
    {allMode && selectedRestaurant && <div className="menu-provenance"><Store size={17} aria-hidden="true" /><p><strong>Filtered to {selectedRestaurant.name}.</strong> Clear the restaurant filter to return to every campus café.</p></div>}
    <div id="cafe-menu" className="cafe-menu-heading"><div><p className="eyebrow">Find your favourites</p><h2 className="serif-title">On the menu</h2></div><SlidersHorizontal size={21} className="muted" aria-hidden="true" /></div>
    <div className="menu-categories" role="group" aria-label="Menu category"><button aria-pressed={!filters.category} onClick={() => change({ category: "" })}>All items{result.data && <span>{result.data.total}</span>}</button>{categories.map(category => <button key={category.id} aria-pressed={filters.category === category.id} onClick={() => change({ category: category.id })}>{category.name}<span>{category.item_count}</span></button>)}</div>
    <div className="cafe-menu-tools"><SearchBar label="Search café menu" value={filters.query} onChange={query => change({ query })} placeholder="Coffee, burgers, biryani…" /><label className="filter-label"><span>Max budget (₹)</span><input className="filter-select" inputMode="decimal" maxLength={11} placeholder="Any budget" value={filters.budget} onChange={event => change({ budget: event.target.value })} /></label><label className="filter-label"><span>Sort by</span><select className="filter-select" value={filters.sort} onChange={event => change({ sort: event.target.value })}><option value="menu">Menu order</option><option value="lowest">Price: low to high</option><option value="highest">Price: high to low</option></select></label></div>
    {allMode && <label className="filter-label cafe-inline-filter"><span>Restaurant</span><select className="filter-select" value={filters.canteen} onChange={event => change({ canteen: event.target.value })}><option value="">All cafés</option>{canteens.map(row => <option key={row.id} value={row.id}>{row.name}</option>)}</select></label>}
    <div className="menu-budget-picks" role="group" aria-label="Quick budgets"><span>On a budget?</span>{[50, 100].map(amount => <button key={amount} aria-pressed={filters.budget === String(amount)} onClick={() => change({ budget: filters.budget === String(amount) ? "" : String(amount) })}>{money(amount)} & under</button>)}</div>
    <div className="results-meta"><span role="status" aria-live="polite">{result.loading || query !== filters.query || budget !== filters.budget ? "Finding your next bite…" : result.data ? `${result.data.total} ${result.data.total === 1 ? "item" : "items"}${cafe ? ` at ${cafe.name}` : selectedRestaurant ? ` at ${selectedRestaurant.name}` : allMode ? " across all cafés" : ""}` : ""}</span>{filtered && <button className="reset-link" onClick={clear}>Clear filters</button>}</div>
    {result.error ? <ErrorState message={result.error} onRetry={result.refresh} /> : result.loading && !result.data ? <LoadingState label="Loading café menu…" /> : items.length ? <div className="cafe-menu-grid" aria-busy={result.loading}>{items.map(item => <article className="menu-card" key={item.id} aria-labelledby={`dish-${item.id}`}>
      <div className="menu-card-media"><MenuPhoto photo={item.photo} />{item.photo && <span className="menu-illustration-label">Illustrative photo</span>}</div><div className="menu-card-body">{allMode && item.canteen_name && <p className="menu-card-cafe">{item.canteen_name}</p>}<p className="menu-card-category">{item.category}</p><div className="menu-card-title"><h3 id={`dish-${item.id}`}>{item.name}{item.variant && (item.options?.length || 0) <= 1 && <> <span className="menu-card-variant">{item.variant}</span></>}</h3><span className={`menu-card-price${item.amount === null || item.amount === undefined ? " is-non-fixed" : ""}`}>{priceText(item)}</span></div>{(item.options?.length || 0) > 1 && <ul className="menu-card-options" aria-label={`${item.name} options`}>{item.options.map((option, index) => <li key={option.id}><span className="menu-card-option-label">{optionLabel(option, index)}</span><span className={`menu-card-option-price${option.amount === null || option.amount === undefined ? " is-non-fixed" : ""}`}>{optionPriceText(option)}</span></li>)}</ul>}<p className="menu-price-label">{priceLabel(item)}</p>{(item.needs_verification || item.public_note) && <div className="menu-card-notes">{item.needs_verification && <span className="menu-verify-badge">Needs verification</span>}{item.public_note && <p className="menu-card-note">{item.public_note}</p>}</div>}<PhotoCredit photo={item.photo} /></div>
    </article>)}</div> : <div className="empty-state"><Coffee size={32} className="mx-auto mb-4 muted" aria-hidden="true" />{missingCafe ? <><h3 className="serif-title text-2xl">This café menu is not published.</h3><p className="muted text-sm mt-3">The requested café profile is not available. Browse the published campus cafés instead.</p><Link className="btn btn-secondary mt-5" to="/cafes">Browse all cafés</Link></> : <><h3 className="serif-title text-2xl">{filtered ? "No bites found just yet." : "The next café is on its way."}</h3><p className="muted text-sm mt-3">{filtered ? "Try another search, restaurant, category, or budget." : "Published campus menus will appear here."}</p>{filtered && <button className="btn btn-secondary mt-5" onClick={clear}>Reset menu filters</button>}{!filtered && filters.canteen && <button className="reset-link mt-3" onClick={() => setParams({})}>Browse available cafés</button>}</>}</div>}
    {result.data && <Pagination page={page} total={result.data.total} pageSize={pageSize} loading={result.loading} onChange={page => { change({ page }, true); document.getElementById("cafe-menu")?.scrollIntoView({ behavior: "instant" }) }} />}
    {cafe && <details className="menu-source-details"><summary>About this menu & photography</summary><div><p>Source: {cafe.source_labels.join("; ")}. {cafe.source_observed_on ? `Menu source dated ${menuDate(cafe.source_observed_on)}.` : photographed ? "The photograph’s capture date was not supplied." : "The menu’s effective date was not supplied."} Menu items last updated {menuDate(cafe.updated_at)}.</p><p>Food photographs are real, credited illustrations of the named dishes or their preparation style. They do not show this café’s actual servings or confirm ingredients, portion sizes, or availability. Photo credits link to the original sources and licences. Where no accurate licensed photograph was available, a clearly marked placeholder is shown.</p><p>Open Compare prices to see two cafés’ listed menu prices side by side. Matching names and size labels are grouped together; actual portions may differ. Menu items with several sizes or repeated listings show every option on one card; non-fixed, ambiguous or unclear options stay visible with verification notes and are excluded from automatic price comparisons.</p></div></details>}
  </section>
}
