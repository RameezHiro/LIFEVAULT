import { useState } from 'react'
import { api } from '../api/client'

function JsonResult({ data }) {
  if (!data) return <p className="muted small">No result yet.</p>
  return <pre className="payload-preview">{JSON.stringify(data, null, 2)}</pre>
}

export default function MlLab() {
  const [out1, setOut1] = useState(null)
  const [out2, setOut2] = useState(null)
  const [out3, setOut3] = useState(null)
  const [out4, setOut4] = useState(null)
  const [out5, setOut5] = useState(null)
  const [out6, setOut6] = useState(null)
  const [out7, setOut7] = useState(null)
  const [err, setErr] = useState('')

  const [f1, setF1] = useState({
    has_bank_details: true,
    bank_count: 2,
    has_documents: true,
    doc_count: 2,
    has_passwords: false,
    has_aakhri_khat: true,
    khat_count: 1,
    has_digital_will: false,
    has_insurance: false,
    has_property: false,
    trusted_contact_set: true,
  })

  const [f2Text, setF2Text] = useState('Beta, agar tu yeh padh raha hai toh main nahi rahunga. I love you always.')
  const [f3Title, setF3Title] = useState('SBI fixed deposit receipt 2019')
  const [f4, setF4] = useState({
    login_history: '2025-01-01,2025-01-02,2025-01-04,2025-01-05,2025-01-07',
    current_date: new Date().toISOString().slice(0, 10),
    threshold_days: 90,
  })
  const [f5, setF5] = useState({
    will_entries: `[
  {"asset":"SBI FD","beneficiary":"Ayesha","note":""},
  {"asset":"SBI FD","beneficiary":"Raza","note":""},
  {"asset":"House","beneficiary":"Aisha","note":""}
]`,
    letter_recipients: 'Priya,Arjun',
  })
  const [f6, setF6] = useState({
    snapshots: `[
  {"date":"2025-03-15","score":20},
  {"date":"2025-03-18","score":35},
  {"date":"2025-03-21","score":48}
]`,
    current_score: 48,
    target_score: 80,
    current_date: new Date().toISOString().slice(0, 10),
  })
  const [f7, setF7] = useState({
    recipient_name: 'Priya',
    text: 'Dear Priya, I am so grateful for everything you have done. I remember when we sat on the terrace together. Please take care of the children. I hope you find happiness always. I am sorry. I love you. Goodbye.',
  })

  async function runRequest(path, body, setter) {
    setErr('')
    try {
      const { data } = await api.post(path, body)
      setter(data)
    } catch (e) {
      const msg = e?.response?.data?.detail || e?.message || 'Request failed'
      setErr(typeof msg === 'string' ? msg : JSON.stringify(msg))
    }
  }

  async function run4() {
    const login_history = f4.login_history
      .split(',')
      .map((v) => v.trim())
      .filter(Boolean)
    await runRequest('/api/ml/anomaly', {
      login_history,
      current_date: f4.current_date,
      threshold_days: Number(f4.threshold_days),
    }, setOut4)
  }

  async function run5() {
    let will_entries = []
    try {
      will_entries = JSON.parse(f5.will_entries)
    } catch {
      setErr('Invalid JSON for ML 5 will_entries')
      return
    }
    const letter_recipients = f5.letter_recipients
      .split(',')
      .map((v) => v.trim())
      .filter(Boolean)
    await runRequest('/api/ml/will-check', { will_entries, letter_recipients }, setOut5)
  }

  async function run6() {
    let snapshots = []
    try {
      snapshots = JSON.parse(f6.snapshots)
    } catch {
      setErr('Invalid JSON for ML 6 snapshots')
      return
    }
    await runRequest('/api/ml/predict-readiness', {
      snapshots,
      current_score: Number(f6.current_score),
      target_score: Number(f6.target_score),
      current_date: f6.current_date,
    }, setOut6)
  }

  return (
    <div className="page ml-lab">
      <header className="page-head">
        <div>
          <h1 className="display sm">ML Lab (All 7 Features)</h1>
          <p className="muted">Run all LifeVault ML APIs from one place with editable demo inputs.</p>
        </div>
      </header>

      {err && <p className="pill warn">{err}</p>}

      <div className="ml-lab-grid">
        <section className="card">
          <h2>ML 1: Completeness Score</h2>
          <button type="button" className="btn secondary" onClick={() => runRequest('/api/ml/score', f1, setOut1)}>
            Run ML 1
          </button>
          <JsonResult data={out1} />
        </section>

        <section className="card">
          <h2>ML 2: Khat Sentiment</h2>
          <textarea rows={4} value={f2Text} onChange={(e) => setF2Text(e.target.value)} />
          <button type="button" className="btn secondary" onClick={() => runRequest('/api/ml/analyse-khat', { text: f2Text }, setOut2)}>
            Run ML 2
          </button>
          <JsonResult data={out2} />
        </section>

        <section className="card">
          <h2>ML 3: Asset Categoriser</h2>
          <input value={f3Title} onChange={(e) => setF3Title(e.target.value)} />
          <button type="button" className="btn secondary" onClick={() => runRequest('/api/ml/categorise', { title: f3Title }, setOut3)}>
            Run ML 3
          </button>
          <JsonResult data={out3} />
        </section>

        <section className="card">
          <h2>ML 4: Inactivity Anomaly</h2>
          <label>
            Login dates (comma-separated)
            <input
              value={f4.login_history}
              onChange={(e) => setF4((s) => ({ ...s, login_history: e.target.value }))}
            />
          </label>
          <button type="button" className="btn secondary" onClick={run4}>
            Run ML 4
          </button>
          <JsonResult data={out4} />
        </section>

        <section className="card">
          <h2>ML 5: Will Conflict Detector</h2>
          <label>
            Will entries JSON
            <textarea
              rows={6}
              value={f5.will_entries}
              onChange={(e) => setF5((s) => ({ ...s, will_entries: e.target.value }))}
            />
          </label>
          <label>
            Letter recipients (comma-separated)
            <input
              value={f5.letter_recipients}
              onChange={(e) => setF5((s) => ({ ...s, letter_recipients: e.target.value }))}
            />
          </label>
          <button type="button" className="btn secondary" onClick={run5}>
            Run ML 5
          </button>
          <JsonResult data={out5} />
        </section>

        <section className="card">
          <h2>ML 6: Predict Readiness</h2>
          <label>
            Snapshots JSON
            <textarea
              rows={6}
              value={f6.snapshots}
              onChange={(e) => setF6((s) => ({ ...s, snapshots: e.target.value }))}
            />
          </label>
          <button type="button" className="btn secondary" onClick={run6}>
            Run ML 6
          </button>
          <JsonResult data={out6} />
        </section>

        <section className="card">
          <h2>ML 7: Letter Score</h2>
          <input
            placeholder="Recipient"
            value={f7.recipient_name}
            onChange={(e) => setF7((s) => ({ ...s, recipient_name: e.target.value }))}
          />
          <textarea
            rows={5}
            value={f7.text}
            onChange={(e) => setF7((s) => ({ ...s, text: e.target.value }))}
          />
          <button type="button" className="btn secondary" onClick={() => runRequest('/api/ml/letter-score', f7, setOut7)}>
            Run ML 7
          </button>
          <JsonResult data={out7} />
        </section>
      </div>
    </div>
  )
}