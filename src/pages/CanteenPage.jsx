import { Link, useParams, useSearchParams } from "react-router-dom"
import { ArrowDownUp, Coffee, Store } from "lucide-react"
import CafeMenu from "../components/canteen/CafeMenu"
import CanteenComparisons from "../components/canteen/CanteenComparisons"

export default function CanteenPage({ allCafes = false }) {
  const [params] = useSearchParams()
  const { cafeKey = "" } = useParams()
  const compare = params.get("view") === "compare" && !allCafes && !cafeKey
  const cafeParams = new URLSearchParams(params.get("canteen") ? { canteen: params.get("canteen") } : {})
  const comparisonParams = new URLSearchParams({ ...Object.fromEntries(cafeParams), view: "compare" })
  return <div className="page-wrap canteen-page">
    <header className="cafe-page-heading"><div><p className="eyebrow">Between lectures</p><h1 className="serif-title">{allCafes ? "Every campus café, one menu search." : "A good break starts here."}</h1><p className="section-description">{allCafes ? "Search dishes across every published IUST-area café and restaurant, or open a kitchen’s own menu page." : "Explore your campus cafés. Find your next coffee, quick bite, or lunch break."}</p></div><span className="cafe-heading-icon" aria-hidden="true"><Coffee size={30} /></span></header>
    <nav className="canteen-view-switch" aria-label="Canteen views">
      <Link to={`/canteen-prices${cafeParams.size ? `?${cafeParams}` : ""}`} aria-current={!compare && !allCafes && !cafeKey ? "page" : undefined}><Coffee size={16} aria-hidden="true" />Café menus</Link>
      <Link to="/cafes" aria-current={allCafes || Boolean(cafeKey) ? "page" : undefined}><Store size={16} aria-hidden="true" />All cafés</Link>
      <Link to={`/canteen-prices?${comparisonParams}`} aria-current={compare ? "page" : undefined}><ArrowDownUp size={16} aria-hidden="true" />Compare prices</Link>
    </nav>
    {compare ? <CanteenComparisons /> : <CafeMenu allCafes={allCafes} fixedCafeKey={cafeKey} />}
  </div>
}
