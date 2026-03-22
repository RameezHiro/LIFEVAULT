import { useEffect, useState } from 'react'
import { useParams } from 'react-router-dom'
import { api } from '../api/client'

export default function Access() {
  const { token } = useParams()
  const [meta, setMeta] = useState(null)
  const [otp, setOtp] = useState('')
  const [demoOtp, setDemoOtp] = useState('')
  const [vault, setVault] = useState(null)
  const [err, setErr] = useState('')

  useEffect(() => {
    let cancelled = false
    ;(async () => {
      try {
        const { data } = await api.get(`/api/access/${token}/meta`)
        if (!cancelled) setMeta(data)
      } catch {
        if (!cancelled) setErr('Invalid or expired link.')
      }
    })()
    return () => {
      cancelled = true
    }
  }, [token])

  async function getOtp() {
    setErr('')
    try {
      const { data } = await api.post(`/api/access/${token}/otp`)
      setDemoOtp(data.demo_otp)
    } catch {
      setErr('Could not issue OTP.')
    }
  }

  async function verify(e) {
    e.preventDefault()
    setErr('')
    try {
      const { data } = await api.post(`/api/access/${token}/verify`, { otp })
      setVault(data)
    } catch {
      setErr('Wrong OTP or link expired.')
    }
  }

  if (err && !meta) {
    return (
      <div className="page narrow">
        <h1 className="display sm">Access</h1>
        <p className="error-text">{err}</p>
      </div>
    )
  }

  if (!meta) {
    return <p className="muted centered">Validating link…</p>
  }

  if (vault) {
    return (
      <div className="page access-page">
        <header className="page-head">
          <h1 className="display sm">Vault for {vault.owner_name}</h1>
          <p className="muted">Trusted contact view — OTP verified (MVP).</p>
        </header>

        <section className="card">
          <h2>Farewell messages</h2>
          {vault.messages.length === 0 && <p className="muted">No letters stored.</p>}
          {vault.messages.map((m, i) => (
            <details key={i} className="msg-block">
              <summary>
                To {m.recipient_name} ({m.recipient_relation})
              </summary>
              <p className="letter-body">{m.content}</p>
            </details>
          ))}
        </section>

        <section className="card">
          <h2>Vault items</h2>
          <div className="item-grid">
            {vault.vault_items.map((it, i) => (
              <article key={i} className="item-card sub">
                <span className="pill">{it.item_type}</span>
                <h3>{it.title}</h3>
                <PasswordPayload payload={it.payload} />
              </article>
            ))}
          </div>
        </section>

        <section className="card">
          <h2>Digital will</h2>
          <table className="will-table">
            <thead>
              <tr>
                <th>Asset</th>
                <th>Beneficiary</th>
                <th>Notes</th>
              </tr>
            </thead>
            <tbody>
              {vault.digital_will.map((w, i) => (
                <tr key={i}>
                  <td>{w.asset_name}</td>
                  <td>{w.beneficiary}</td>
                  <td>{w.notes}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      </div>
    )
  }

  return (
    <div className="page narrow access-gate">
      <h1 className="display sm">Trusted contact access</h1>
      <p className="muted">
        Vault owner: <strong>{meta.owner_name}</strong>
      </p>
      <p className="muted small">Expires: {new Date(meta.expires_at).toLocaleString()}</p>

      <div className="stack-form">
        <button type="button" className="btn secondary" onClick={getOtp}>
          Request OTP (demo: shown on screen)
        </button>
        {demoOtp && (
          <p className="pill warn">
            Demo OTP: <strong>{demoOtp}</strong>
          </p>
        )}
        <form onSubmit={verify}>
          <label>
            Enter OTP
            <input value={otp} onChange={(e) => setOtp(e.target.value)} required />
          </label>
          {err && <p className="error-text">{err}</p>}
          <button type="submit" className="btn primary">
            Unlock vault
          </button>
        </form>
      </div>
    </div>
  )
}

function PasswordPayload({ payload }) {
  const [show, setShow] = useState(false)
  const text = JSON.stringify(payload, null, 2)
  return (
    <div>
      <pre className="payload-preview">{show ? text : '••••••••• (hidden)'}</pre>
      <button type="button" className="btn ghost sm" onClick={() => setShow((s) => !s)}>
        {show ? 'Mask' : 'Reveal'}
      </button>
    </div>
  )
}
