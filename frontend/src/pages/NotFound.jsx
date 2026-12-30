import { Link } from 'react-router-dom'
import '../styles/home.css'

export default function NotFound() {
  return (
    <section className="hero">
      <h1>404 · Page not found</h1>
      <p className="hero-description">Check the address or return to the home page.</p>
      <Link className="btn btn-primary" to="/">Back to home</Link>
    </section>
  )
}
