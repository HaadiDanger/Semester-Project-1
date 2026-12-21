import { Link } from "react-router-dom"
export default function Brand() {
  return <Link to="/" className="brand" aria-label="IUST Orbit home"><span className="brand-mark"><img src="/images/brand/iust-seal.webp" alt="" width="176" height="199" decoding="async" /></span><span className="brand-word">IUST<em>Orbit</em></span></Link>
}
