import { useCallback, useEffect, useState } from 'react'
import { api } from '../api/client'
import { Link } from 'react-router-dom'

export default function Switch() {
  const [status, setStatus] = useState(null)
  const [days, setDays] = useState(90)
  const [msg, setMsg] = useState('')
  const [anomaly, setAnomaly] = useState(null)
  const [loginHistory, setLoginHistory] = useState('2025-01-01,2025-01-03,2025-01-05,2025-01-07')

  const refresh = useCallback(async () => {
    const { data } = await api.get('/api/switch/status')
    setStatus(data)
    setDays(data.inactivity_days)
  }, [])

  useEffect(() => {
    refresh()
  }, [refresh])

  async function checkin() {
    await api.post('/api/checkin')
    setMsg('Timer reset. Trusted access links were cleared.')
    await refresh()
  }

  async function saveDays() {
    await api.patch('/api/me/switch', { inactivity_days: Number(days) })
    setMsg('Threshold updated.')
    await refresh()
  }

  async function simulate() {
    await api.post('/api/switch/simulate-overdue')
    setMsg('Simulated overdue — open status again to mint a trusted link.')
    await refresh()
  }

  async function runAnomaly() {
    const history = loginHistory
      .split(',')
      .map((s) => s.trim())
      .filter(Boolean)

    if (history.length === 0) {
      setAnomaly(null)
      setMsg('Add at least one login date for anomaly detection.')
      return
    }

    try {
      const { data } = await api.post('/api/ml/anomaly', {
        login_history: history,
        current_date: new Date().toISOString().slice(0, 10),
        threshold_days: Number(days) || 90,
      })
      setAnomaly(data)
      setMsg('ML 4 anomaly detection updated.')
    } catch {
      setAnomaly(null)
      setMsg('ML 4 anomaly detection unavailable right now.')
    }
  }

  if (!status) return <p className="muted centered">Loading switch…</p>

  const fullLink =
    status.demo_access_link && `${window.location.origin}${status.demo_access_link}`

  return (
    <div className="page switch-page">
      <header className="page-head">
        <div>
          <h1 className="display sm">Dead man&apos;s switch</h1>
          <p className="muted">
            Every login resets the clock. Seven days before your threshold, you&apos;d get a reminder
            (email/SMS in production).
          </p>
        </div>
      </header>

      {msg && <p className="pill ok">{msg}</p>}

      <section className="card switch-status">
        <div className="timer-visual">
          <div
            className="timer-ring"
            style={{
              background: `conic-gradient(var(--gold) ${Math.min(100, (status.days_since_checkin / status.inactivity_days) * 100)}%, var(--surface-2) 0)`,
            }}
          />
          <div className="timer-inner">
            <span className="big-num">{status.days_since_checkin}</span>
            <span className="muted small">days since check-in</span>
          </div>
        </div>
        <ul className="switch-facts">
          <li>
            <strong>Threshold</strong> {status.inactivity_days} days
          </li>
          <li>
            <strong>Reminder window</strong> {status.reminder_window ? 'Yes (≤7 days left)' : 'No'}
          </li>
          <li>
            <strong>Triggered</strong> {status.triggered ? 'Yes — trusted link active' : 'No'}
          </li>
          <li>
            <strong>Last check-in</strong> {new Date(status.last_checkin).toLocaleString()}
          </li>
        </ul>
      </section>

      <div className="switch-actions">
        <button type="button" className="btn primary" onClick={checkin}>
          Main Theek Hoon — reset timer
        </button>
        <div className="inline-field">
          <input
            type="number"
            min={7}
            max={365}
            value={days}
            onChange={(e) => setDays(e.target.value)}
          />
          <button type="button" className="btn secondary" onClick={saveDays}>
            Save threshold
          </button>
        </div>
        <button type="button" className="btn ghost" onClick={simulate}>
          Demo: simulate overdue
        </button>
      </div>

      <section className="card anomaly-card">
        <h2>ML 4: Inactivity anomaly detector</h2>
        <p className="muted small">
          Enter comma-separated login dates (YYYY-MM-DD). The model compares current silence against
          personal login rhythm.
        </p>
        <div className="stack-form">
          <label>
            Login history
            <input
              value={loginHistory}
              onChange={(e) => setLoginHistory(e.target.value)}
              placeholder="2025-01-01,2025-01-03,2025-01-05"
            />
          </label>
          <button type="button" className="btn secondary" onClick={runAnomaly}>
            Run anomaly check
          </button>
        </div>

        {anomaly && (
          <div className="ml-metrics-grid">
            <div>
              <span className="muted small">Risk level</span>
              <p>{anomaly.risk_level}</p>
            </div>
            <div>
              <span className="muted small">Risk score</span>
              <p>{anomaly.risk_score}</p>
            </div>
            <div>
              <span className="muted small">Days since login</span>
              <p>{anomaly.days_since_login}</p>
            </div>
            <div>
              <span className="muted small">Method</span>
              <p>{anomaly.method}</p>
            </div>
          </div>
        )}
        {anomaly && <p className="muted">{anomaly.verdict}</p>}
      </section>

      {status.triggered && fullLink && (
        <section className="card warn-card">
          <h2>Trusted contact link (demo)</h2>
          <p className="muted">
            In production this goes by SMS. Share only with your trusted contact for the hackathon demo.
          </p>
          <p>
            <Link to={status.demo_access_link}>{fullLink}</Link>
          </p>
          {status.expires_at && (
            <p className="muted small">Link expires: {new Date(status.expires_at).toLocaleString()}</p>
          )}
        </section>
      )}
    </div>
  )
}
