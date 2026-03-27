import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

export default function Register() {
  const { register, user } = useAuth()
  const navigate = useNavigate()
  const [form, setForm] = useState({
    name: '',
    phone: '',
    email: '',
    password: '',
    inactivity_days: 90,
    tc_name: '',
    tc_phone: '',
    tc_email: '',
    tc_relation: 'Spouse',
  })
  const [err, setErr] = useState('')

  useEffect(() => {
    if (user) navigate('/dashboard', { replace: true })
  }, [user, navigate])

  function set(k, v) {
    setForm((f) => ({ ...f, [k]: v }))
  }

  async function onSubmit(e) {
    e.preventDefault()
    setErr('')
    const payload = {
      name: form.name,
      phone: form.phone,
      email: form.email,
      password: form.password,
      inactivity_days: Number(form.inactivity_days),
      trusted_contact: {
        name: form.tc_name,
        phone: form.tc_phone,
        relation: form.tc_relation,
        email: form.tc_email?.trim() ? form.tc_email.trim() : null,
      },
    }
    try {
      await register(payload)
      navigate('/dashboard', { replace: true })
    } catch (ex) {
      const d = ex.response?.data?.detail
      setErr(typeof d === 'string' ? d : 'Could not register. Try another email.')
    }
  }

  return (
    <div className="page narrow">
      <h1 className="display sm">Create your vault</h1>
      <p className="muted">You and one trusted contact — everything is encrypted at rest in the MVP placeholder sense.</p>
      <form className="stack-form" onSubmit={onSubmit}>
        <h2 className="form-section-title">You</h2>
        <label>
          Full name
          <input value={form.name} onChange={(e) => set('name', e.target.value)} required />
        </label>
        <label>
          Phone
          <input value={form.phone} onChange={(e) => set('phone', e.target.value)} required />
        </label>
        <label>
          Email
          <input
            type="email"
            value={form.email}
            onChange={(e) => set('email', e.target.value)}
            required
            autoComplete="email"
          />
        </label>
        <label>
          Password (min 6)
          <input
            type="password"
            value={form.password}
            onChange={(e) => set('password', e.target.value)}
            required
            minLength={6}
            autoComplete="new-password"
          />
        </label>
        <label>
          Inactivity threshold (days)
          <input
            type="number"
            min={7}
            max={365}
            value={form.inactivity_days}
            onChange={(e) => set('inactivity_days', e.target.value)}
          />
        </label>

        <h2 className="form-section-title">Trusted contact</h2>
        <label>
          Their name
          <input value={form.tc_name} onChange={(e) => set('tc_name', e.target.value)} required />
        </label>
        <label>
          Their phone (for OTP in production)
          <input value={form.tc_phone} onChange={(e) => set('tc_phone', e.target.value)} required />
        </label>
        <label>
          Their email (optional)
          <input
            type="email"
            value={form.tc_email}
            onChange={(e) => set('tc_email', e.target.value)}
            autoComplete="off"
          />
        </label>
        <label>
          Relation
          <select value={form.tc_relation} onChange={(e) => set('tc_relation', e.target.value)}>
            <option>Spouse</option>
            <option>Parent</option>
            <option>Child</option>
            <option>Sibling</option>
            <option>Friend</option>
          </select>
        </label>

        {err && <p className="error-text">{err}</p>}
        <button type="submit" className="btn primary">
          Create vault
        </button>
      </form>
      <p className="muted">
        Already have an account? <Link to="/login">Sign in</Link>
      </p>
    </div>
  )
}
