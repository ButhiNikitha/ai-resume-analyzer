import { useAuth } from '../../context/session'
import { useState } from 'react'
import { FileSearch, Menu, X, ArrowRight } from 'lucide-react'
import Button from '../common/Button'
import '../../styles/layout.css'

function Navbar() {
  const { user } = useAuth()
  const [menuOpen, setMenuOpen] = useState(false)

  const closeMenu = () => {
    setMenuOpen(false)
  }

  return (
    <header className="navbar">
      <div className="navbar-container">

        <a
          href="/#home"
          className="brand"
          onClick={closeMenu}
        >
          <span className="brand-icon">
            <FileSearch size={24} aria-hidden="true" />
          </span>

          <span className="brand-name">
            AI Resume Analyzer
          </span>
        </a>

        <button
          type="button"
          className="mobile-menu-button"
          aria-label={menuOpen ? 'Close menu' : 'Open menu'}
          aria-expanded={menuOpen}
          aria-controls="main-navigation"
          onClick={() => setMenuOpen(!menuOpen)}
        >
          {menuOpen ? <X size={26} /> : <Menu size={26} />}
        </button>

        <nav
          id="main-navigation"
          aria-label="Main navigation"
          className={`nav-links ${menuOpen ? 'nav-open' : ''}`}
        >
          <a href="/#home" onClick={closeMenu}>
            Home
          </a>

          <a href="/#features" onClick={closeMenu}>
            Features
          </a>

          <a href="/#how-it-works" onClick={closeMenu}>How It Works</a>

          {!user && <a href="/login" onClick={closeMenu}>Log in</a>}
          <Button
            href={user ? '/dashboard' : '/register'}
            onClick={closeMenu}
          >
            {user ? 'Dashboard' : 'Get Started'}
            <ArrowRight size={17} aria-hidden="true" />
          </Button>
        </nav>

      </div>
    </header>
  )
}

export default Navbar
