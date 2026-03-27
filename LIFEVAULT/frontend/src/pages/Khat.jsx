import { useCallback, useEffect, useMemo, useState } from 'react'
import { api } from '../api/client'

function debounce(fn, ms) {
  let t
  return (...args) => {
    clearTimeout(t)
    t = setTimeout(() => fn(...args), ms)
  }
}

const EMOTION_ORDER = ['love', 'hope', 'regret', 'peace', 'sadness']

export default function Khat() {
  const [list, setList] = useState([])
  const [recipient_name, setRecipientName] = useState('')
  const [recipient_relation, setRecipientRelation] = useState('Spouse')
  const [content, setContent] = useState('')
  const [analysis, setAnalysis] = useState(null)
  const [letterScore, setLetterScore] = useState(null)
  const [mlDown, setMlDown] = useState(false)

  const load = useCallback(async () => {
    const { data } = await api.get('/api/khat')
    setList(data)
  }, [])

  useEffect(() => {
    load()
  }, [load])

  const runAnalysis = useMemo(
    () =>
      debounce(async (text) => {
        if (!text?.trim()) {
          setAnalysis(null)
          return
        }
        try {
          const { data } = await api.post('/api/ml/analyse-khat', { text })
          setAnalysis(data)
          setMlDown(false)
        } catch {
          setMlDown(true)
          setAnalysis(null)
        }
      }, 800),
    [],
  )

  const runLetterScore = useMemo(
    () =>
      debounce(async (text, recipient) => {
        if (!text?.trim()) {
          setLetterScore(null)
          return
        }
        try {
          const { data } = await api.post('/api/ml/letter-score', {
            text,
            recipient_name: recipient || '',
          })
          setLetterScore(data)
        } catch {
          setLetterScore(null)
        }
      }, 800),
    [],
  )

  useEffect(() => {
    runAnalysis(content)
  }, [content, runAnalysis])

  useEffect(() => {
    runLetterScore(content, recipient_name)
  }, [content, recipient_name, runLetterScore])

  async function save(e) {
    e.preventDefault()
    await api.post('/api/khat', {
      recipient_name,
      recipient_relation,
      content,
      emotion_data: analysis || undefined,
    })
    setContent('')
    setRecipientName('')
    await load()
  }

  async function remove(id) {
    await api.delete(`/api/khat/${id}`)
    await load()
  }

  return (
    <div className="page khat-page">
      <header className="page-head">
        <div>
          <h1 className="display sm">Aakhri Khat</h1>
          <p className="muted">Farewell letters with live sentiment — VADER + Hinglish-aware keywords.</p>
        </div>
      </header>

      <div className="khat-layout">
        <section className="card khat-editor">
          <form className="stack-form" onSubmit={save}>
            <label>
              Recipient name
              <input value={recipient_name} onChange={(e) => setRecipientName(e.target.value)} required />
            </label>
            <label>
              Relation
              <select value={recipient_relation} onChange={(e) => setRecipientRelation(e.target.value)}>
                <option>Spouse</option>
                <option>Parent</option>
                <option>Child</option>
                <option>Sibling</option>
                <option>Friend</option>
              </select>
            </label>
            <label>
              Your letter
              <textarea rows={12} value={content} onChange={(e) => setContent(e.target.value)} required />
            </label>
            <button type="submit" className="btn primary">
              Save letter
            </button>
          </form>
        </section>

        <aside className="card sentiment-panel">
          <h2>Live sentiment</h2>
          {mlDown && <p className="pill warn">ML offline — type freely; analysis returns when API is up.</p>}
          {analysis ? (
            <>
              <p className="verdict">{analysis.verdict}</p>
              <p className="muted small">Dominant: {analysis.dominant_emotion}</p>
              <div className="emotion-bars">
                {EMOTION_ORDER.map((k) => (
                  <div key={k} className="emotion-row">
                    <span>{k}</span>
                    <div className="bar-track">
                      <div
                        className="bar-fill"
                        style={{ width: `${analysis.emotion_scores?.[k] || 0}%` }}
                      />
                    </div>
                    <span className="pct">{analysis.emotion_scores?.[k] || 0}%</span>
                  </div>
                ))}
              </div>
            </>
          ) : (
            <p className="muted">Start typing — we refresh every 800ms after you pause.</p>
          )}

          <div className="letter-score-panel">
            <h3>ML 7: Letter clarity score</h3>
            {letterScore ? (
              <>
                <p className="muted">{letterScore.verdict}</p>
                <p>
                  Score: <strong>{letterScore.total_score}</strong> · Grade:{' '}
                  <strong>{letterScore.grade}</strong>
                </p>
                {(letterScore.suggestions || []).length > 0 && (
                  <ul className="nudge-list">
                    {letterScore.suggestions.map((s) => (
                      <li key={s}>{s}</li>
                    ))}
                  </ul>
                )}
              </>
            ) : (
              <p className="muted small">Letter score appears as you type.</p>
            )}
          </div>
        </aside>
      </div>

      <section className="khat-saved">
        <h2 className="section-title">Saved letters</h2>
        <div className="item-grid">
          {list.length === 0 && <p className="muted">No letters yet.</p>}
          {list.map((k) => (
            <article key={k.id} className="card item-card">
              <div className="item-card-head">
                <span className="pill">
                  {k.recipient_relation}: {k.recipient_name}
                </span>
                <button type="button" className="btn ghost sm" onClick={() => remove(k.id)}>
                  Remove
                </button>
              </div>
              <p className="letter-preview">{k.content}</p>
            </article>
          ))}
        </div>
      </section>
    </div>
  )
}
