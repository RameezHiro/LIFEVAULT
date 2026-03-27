import { Link, NavLink, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

export default function Layout({ children }) {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  return (
    <div className="app-shell">
      <header className="top-nav">
        <Link to="/" className="brand">
          <span className="brand-mark">LV</span>
          <span className="brand-text">LifeVault</span>
        </Link>
        <nav className="nav-links">
          {user ? (
            <>
              <NavLink to="/dashboard" className={({ isActive }) => (isActive ? 'active' : '')}>
                Vault
              </NavLink>
              <NavLink to="/khat" className={({ isActive }) => (isActive ? 'active' : '')}>
                Aakhri Khat
              </NavLink>
              <NavLink to="/switch" className={({ isActive }) => (isActive ? 'active' : '')}>
                Switch
              </NavLink>
              <NavLink to="/ml-lab" className={({ isActive }) => (isActive ? 'active' : '')}>
                ML Lab
              </NavLink>
              <button
                type="button"
                className="btn ghost sm"
                onClick={() => {
                  logout()
                  navigate('/')
                }}
              >
                Sign out
              </button>
            </>
          ) : (
            <>
              <Link to="/login" className="btn ghost sm">
                Sign in
              </Link>
              <Link to="/register" className="btn primary sm">
                Create vault
              </Link>
            </>
          )}
        </nav>
      </header>
      <main className="main-area">{children}</main>
      <footer className="site-footer">
        <p>Quantum Coders · Hackathon MVP · Kal ka koi bharosa nahi — apno ka khayal aaj rakho.</p>
      </footer>
    </div>
  )
}
