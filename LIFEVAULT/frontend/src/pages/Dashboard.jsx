import { useCallback, useEffect, useMemo, useState } from 'react'
import { api } from '../api/client'
import { useAuth } from '../context/AuthContext'

const ITEM_TYPES = [
  { value: 'bank', label: 'Bank details' },
  { value: 'document', label: 'Documents' },
  { value: 'password', label: 'Passwords & logins' },
  { value: 'insurance', label: 'Insurance' },
  { value: 'mutual_fund', label: 'Mutual funds / stocks' },
  { value: 'valuable', label: 'Valuables' },
  { value: 'property', label: 'Property' },
]

function debounce(fn, ms) {
  let t
  return (...args) => {
    clearTimeout(t)
    t = setTimeout(() => fn(...args), ms)
  }
}

function buildScoreInput(items, wills, khats, user) {
  const has_trusted_contact = !!user?.trusted_contact
  const bank_count = items.filter((i) => i.item_type === 'bank').length
  const document_count = items.filter((i) => i.item_type === 'document').length
  const password_count = items.filter((i) => i.item_type === 'password').length
  const insurance_count = items.filter((i) => i.item_type === 'insurance').length
  const property_count = items.filter(
    (i) => i.item_type === 'property' || (i.category || '').toLowerCase().includes('property'),
  ).length
  return {
    has_bank_details: bank_count > 0,
    has_documents: document_count > 0,
    has_passwords: password_count > 0,
    has_aakhri_khat: khats.length > 0,
    has_digital_will: wills.length > 0,
    has_insurance: insurance_count > 0,
    has_property: property_count > 0,
    trusted_contact_set: has_trusted_contact,
    bank_count,
    doc_count: document_count,
    khat_count: khats.length,
  }
}

function ScoreRing({ score, grade }) {
  const r = 52
  const c = 2 * Math.PI * r
  const pct = Math.min(100, Math.max(0, score)) / 100
  return (
    <div className="score-ring-wrap">
      <svg width="140" height="140" viewBox="0 0 120 120" className="score-ring">
        <circle cx="60" cy="60" r={r} className="ring-bg" />
        <circle
          cx="60"
          cy="60"
          r={r}
          className="ring-fg"
          strokeDasharray={`${c * pct} ${c}`}
          transform="rotate(-90 60 60)"
        />
      </svg>
      <div className="score-ring-label">
        <span className="score-num">{score}</span>
        <span className="score-sub muted">{grade}</span>
      </div>
    </div>
  )
}

export default function Dashboard() {
  const { user, refresh } = useAuth()
  const [items, setItems] = useState([])
  const [wills, setWills] = useState([])
  const [khats, setKhats] = useState([])
  const [score, setScore] = useState({ score: 0, grade: '—', nudges: [] })
  const [mlDown, setMlDown] = useState(false)
  const [willHealth, setWillHealth] = useState(null)
  const [readinessForecast, setReadinessForecast] = useState(null)

  const [modal, setModal] = useState(false)
  const [title, setTitle] = useState('')
  const [itemType, setItemType] = useState('bank')
  const [category, setCategory] = useState('')
  const [catHint, setCatHint] = useState(null)
  const [payloadText, setPayloadText] = useState('{\n  "notes": ""\n}')

  const [willForm, setWillForm] = useState({ asset_name: '', beneficiary: '', notes: '' })

  const load = useCallback(async () => {
    const [v, w, k] = await Promise.all([
      api.get('/api/vault'),
      api.get('/api/will'),
      api.get('/api/khat'),
    ])
    setItems(v.data)
    setWills(w.data)
    setKhats(k.data)
  }, [])

  useEffect(() => {
    load()
  }, [load])

  const scoreBody = useMemo(
    () => buildScoreInput(items, wills, khats, user),
    [items, wills, khats, user],
  )

  useEffect(() => {
    let cancelled = false
    ;(async () => {
      try {
        const { data } = await api.post('/api/ml/score', scoreBody)
        if (!cancelled) {
          setScore(data)
          setMlDown(false)
        }
      } catch {
        if (!cancelled) {
          setMlDown(true)
          setScore({
            score: 0,
            grade: 'ML offline',
            nudges: ['Start FastAPI (see README) to enable the readiness score.'],
          })
        }
      }
    })()
    return () => {
      cancelled = true
    }
  }, [scoreBody])

  useEffect(() => {
    let cancelled = false

    ;(async () => {
      try {
        const { data } = await api.post('/api/ml/will-check', {
          will_entries: wills.map((w) => ({
            asset: w.asset_name,
            beneficiary: w.beneficiary,
            note: w.notes || '',
          })),
          letter_recipients: [...new Set(khats.map((k) => k.recipient_name).filter(Boolean))],
        })
        if (!cancelled) {
          setWillHealth(data)
        }
      } catch {
        if (!cancelled) {
          setWillHealth(null)
        }
      }
    })()

    return () => {
      cancelled = true
    }
  }, [wills, khats])

  useEffect(() => {
    let cancelled = false

    ;(async () => {
      const currentScore = Number(score?.score || 0)
      const today = new Date().toISOString().slice(0, 10)
      const key = 'lifevault_readiness_snapshots'

      let snapshots = []
      try {
        snapshots = JSON.parse(localStorage.getItem(key) || '[]')
      } catch {
        snapshots = []
      }

      const idx = snapshots.findIndex((s) => s.date === today)
      const current = { date: today, score: currentScore }
      if (idx >= 0) snapshots[idx] = current
      else snapshots.push(current)

      snapshots = snapshots
        .filter((s) => typeof s?.date === 'string' && typeof s?.score === 'number')
        .sort((a, b) => a.date.localeCompare(b.date))
        .slice(-30)

      localStorage.setItem(key, JSON.stringify(snapshots))

      try {
        const { data } = await api.post('/api/ml/predict-readiness', {
          snapshots,
          current_score: currentScore,
          target_score: 80,
          current_date: today,
        })
        if (!cancelled) setReadinessForecast(data)
      } catch {
        if (!cancelled) setReadinessForecast(null)
      }
    })()

    return () => {
      cancelled = true
    }
  }, [score?.score])

  const runCategorise = useMemo(
    () =>
      debounce(async (t) => {
        if (!t?.trim()) {
          setCatHint(null)
          return
        }
        try {
          const { data } = await api.post('/api/ml/categorise', { title: t })
          setCatHint(data)
          setCategory((c) => c || data.predicted_category)
        } catch {
          setCatHint(null)
        }
      }, 800),
    [],
  )

  useEffect(() => {
    runCategorise(title)
  }, [title, runCategorise])

  async function addItem(e) {
    e.preventDefault()
    let payload = {}
    try {
      payload = JSON.parse(payloadText || '{}')
    } catch {
      payload = { notes: payloadText }
    }
    await api.post('/api/vault', {
      item_type: itemType,
      title,
      category: category || catHint?.predicted_category || null,
      payload,
    })
    setModal(false)
    setTitle('')
    setCategory('')
    setCatHint(null)
    setPayloadText('{\n  "notes": ""\n}')
    await load()
    await refresh()
  }

  async function removeItem(id) {
    await api.delete(`/api/vault/${id}`)
    await load()
  }

  async function addWill(e) {
    e.preventDefault()
    await api.post('/api/will', willForm)
    setWillForm({ asset_name: '', beneficiary: '', notes: '' })
    await load()
  }

  async function removeWill(id) {
    await api.delete(`/api/will/${id}`)
    await load()
  }

  return (
    <div className="page dashboard">
      <header className="page-head">
        <div>
          <h1 className="display sm">Vault dashboard</h1>
          <p className="muted">Namaste, {user?.name}. Your legacy readiness at a glance.</p>
        </div>
        <button type="button" className="btn primary" onClick={() => setModal(true)}>
          Add vault item
        </button>
      </header>

      <section className="readiness-panel card">
        <div className="readiness-row">
          <ScoreRing score={score.score} grade={score.grade} />
          <div>
            <h2>Legacy readiness</h2>
            {mlDown && <p className="pill warn">ML API unreachable — showing fallback.</p>}
            <ul className="nudge-list">
              {((score.top_nudges || score.nudges || []).map((n) => n?.title || n) || []).map((n) => (
                <li key={n}>{n}</li>
              ))}
            </ul>
          </div>
        </div>
      </section>

      <section className="card readiness-forecast">
        <h2 className="section-title">ML 6: Readiness predictor</h2>
        {readinessForecast ? (
          <>
            <p className="muted">{readinessForecast.verdict}</p>
            <div className="ml-metrics-grid">
              <div>
                <span className="muted small">Pace</span>
                <p>{readinessForecast.pace_label}</p>
              </div>
              <div>
                <span className="muted small">Daily gain</span>
                <p>{readinessForecast.daily_gain} pts/day</p>
              </div>
              <div>
                <span className="muted small">Predicted date</span>
                <p>{readinessForecast.predicted_date || '—'}</p>
              </div>
              <div>
                <span className="muted small">Priority section</span>
                <p>{readinessForecast.priority_section}</p>
              </div>
            </div>
          </>
        ) : (
          <p className="muted">Readiness forecast unavailable right now.</p>
        )}
      </section>

      <section className="vault-sections">
        <h2 className="section-title">Stored items</h2>
        <div className="item-grid">
          {items.length === 0 && <p className="muted">No items yet. Add bank, documents, or passwords.</p>}
          {items.map((it) => (
            <article key={it.id} className="card item-card">
              <div className="item-card-head">
                <span className="pill">{it.item_type}</span>
                <button type="button" className="btn ghost sm" onClick={() => removeItem(it.id)}>
                  Remove
                </button>
              </div>
              <h3>{it.title}</h3>
              {it.category && <p className="muted small">ML category: {it.category}</p>}
              <pre className="payload-preview">{JSON.stringify(it.payload, null, 2)}</pre>
            </article>
          ))}
        </div>
      </section>

      <section className="will-section">
        <h2 className="section-title">Digital will (simple)</h2>
        <form className="inline-will" onSubmit={addWill}>
          <input
            placeholder="Asset (e.g. flat in Bandra)"
            value={willForm.asset_name}
            onChange={(e) => setWillForm((f) => ({ ...f, asset_name: e.target.value }))}
            required
          />
          <input
            placeholder="Beneficiary"
            value={willForm.beneficiary}
            onChange={(e) => setWillForm((f) => ({ ...f, beneficiary: e.target.value }))}
            required
          />
          <input
            placeholder="Notes"
            value={willForm.notes}
            onChange={(e) => setWillForm((f) => ({ ...f, notes: e.target.value }))}
          />
          <button type="submit" className="btn secondary">
            Add row
          </button>
        </form>
        <div className="will-table-wrap">
          <table className="will-table">
            <thead>
              <tr>
                <th>Asset</th>
                <th>Beneficiary</th>
                <th>Notes</th>
                <th />
              </tr>
            </thead>
            <tbody>
              {wills.map((w) => (
                <tr key={w.id}>
                  <td>{w.asset_name}</td>
                  <td>{w.beneficiary}</td>
                  <td>{w.notes}</td>
                  <td>
                    <button type="button" className="btn ghost sm" onClick={() => removeWill(w.id)}>
                      Remove
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <div className="card will-health">
          <h3>ML 5: Will conflict detector</h3>
          {willHealth ? (
            <>
              <p className="muted">{willHealth.verdict}</p>
              <p>
                Health score: <strong>{willHealth.health_score}</strong> · Conflicts:{' '}
                <strong>{willHealth.conflict_count}</strong>
              </p>
              {(willHealth.conflicts || []).length > 0 && (
                <ul className="nudge-list">
                  {willHealth.conflicts.slice(0, 4).map((c, idx) => (
                    <li key={`${c.type}-${idx}`}>
                      [{c.severity}] {c.description}
                    </li>
                  ))}
                </ul>
              )}
            </>
          ) : (
            <p className="muted">Conflict scan unavailable right now.</p>
          )}
        </div>
      </section>

      {modal && (
        <div className="modal-backdrop" role="presentation" onClick={() => setModal(false)}>
          <div className="modal card" role="dialog" onClick={(e) => e.stopPropagation()}>
            <h2>Add vault item</h2>
            <form className="stack-form" onSubmit={addItem}>
              <label>
                Title
                <input value={title} onChange={(e) => setTitle(e.target.value)} required />
              </label>
              {catHint && (
                <p className="cat-hint muted small">
                  Suggested: <strong>{catHint.predicted_category}</strong> ({catHint.confidence}%){' '}
                  {catHint.alternatives?.length
                    ? `· alt: ${catHint.alternatives.map((a) => a.category).join(', ')}`
                    : ''}
                </p>
              )}
              <label>
                Category override (optional)
                <input value={category} onChange={(e) => setCategory(e.target.value)} placeholder="e.g. Property Document" />
              </label>
              <label>
                Type
                <select value={itemType} onChange={(e) => setItemType(e.target.value)}>
                  {ITEM_TYPES.map((t) => (
                    <option key={t.value} value={t.value}>
                      {t.label}
                    </option>
                  ))}
                </select>
              </label>
              <label>
                Details (JSON)
                <textarea rows={6} value={payloadText} onChange={(e) => setPayloadText(e.target.value)} />
              </label>
              <div className="modal-actions">
                <button type="button" className="btn ghost" onClick={() => setModal(false)}>
                  Cancel
                </button>
                <button type="submit" className="btn primary">
                  Save
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}
