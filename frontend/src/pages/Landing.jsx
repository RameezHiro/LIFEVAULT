import { Link } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

export default function Landing() {
  const { user } = useAuth()

  return (
    <div className="page landing">
      <section className="hero-block">
        <p className="eyebrow">Digital Legacy Vault</p>
        <h1 className="display">
          Secure your life&apos;s most important information — delivered when it truly matters.
        </h1>
        <p className="lede">
          Organise bank details, documents, passwords, and final words for your family. A dead
          man&apos;s switch alerts someone you trust if you stop checking in.
        </p>
        <p className="tagline-hi muted">Kal ka koi bharosa nahi — apno ka khayal aaj rakho.</p>
        <div className="hero-cta">
          {user ? (
            <Link to="/dashboard" className="btn primary">
              Open your vault
            </Link>
          ) : (
            <>
              <Link to="/register" className="btn primary">
                Create vault
              </Link>
              <Link to="/login" className="btn ghost">
                Sign in
              </Link>
            </>
          )}
        </div>
      </section>

      <section className="grid-3">
        <article className="card">
          <h3>Legacy vault</h3>
          <p className="muted">
            One structured place for finance, documents, insurance, and access — with smart
            categorisation as you type.
          </p>
        </article>
        <article className="card">
          <h3>Aakhri Khat</h3>
          <p className="muted">
            Farewell letters with live sentiment insight — love, hope, regret, peace, and sadness —
            so your tone matches your heart.
          </p>
        </article>
        <article className="card">
          <h3>Dead man&apos;s switch</h3>
          <p className="muted">
            Configurable inactivity window, reminders, and OTP-gated access for your trusted contact
            — plus Main Theek Hoon to reset anytime.
          </p>
        </article>
      </section>
    </div>
  )
}
