import { useMemo, useState } from 'react'

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000/api/v1'

export function App() {
  const [paymentForm, setPaymentForm] = useState({ user_id: '', amount_usd: 120, destination_wallet: '0xabc123456789' })
  const [kycForm, setKycForm] = useState({
    user_id: '',
    full_name: '',
    country_code: 'US',
    declared_monthly_volume_usd: 2500,
    wallet_address: '0xabc777888999',
  })
  const [payments, setPayments] = useState([])
  const [kycCases, setKycCases] = useState([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const paymentStats = useMemo(() => {
    const total = payments.length
    const settled = payments.filter((p) => p.status === 'settled').length
    const review = payments.filter((p) => p.status === 'review_required').length
    const rejected = payments.filter((p) => p.status === 'rejected').length
    return { total, settled, review, rejected }
  }, [payments])

  const kycStats = useMemo(() => {
    const total = kycCases.length
    const approved = kycCases.filter((c) => c.status === 'approved').length
    const flagged = kycCases.filter((c) => c.status === 'flagged').length
    return { total, approved, flagged }
  }, [kycCases])

  const fetchPayments = async () => {
    const resp = await fetch(`${API_BASE}/payments`)
    if (!resp.ok) throw new Error('Failed to load payments')
    setPayments(await resp.json())
  }

  const fetchKycCases = async () => {
    const resp = await fetch(`${API_BASE}/grc/kyc-cases`)
    if (!resp.ok) throw new Error('Failed to load KYC cases')
    setKycCases(await resp.json())
  }

  const refreshAll = async () => {
    setLoading(true)
    setError('')
    try {
      await Promise.all([fetchPayments(), fetchKycCases()])
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  const submitPayment = async (event) => {
    event.preventDefault()
    setLoading(true)
    setError('')
    try {
      const resp = await fetch(`${API_BASE}/payments`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ...paymentForm, amount_usd: Number(paymentForm.amount_usd) }),
      })
      if (!resp.ok) throw new Error('Failed to create payment')
      await fetchPayments()
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  const submitKycCase = async (event) => {
    event.preventDefault()
    setLoading(true)
    setError('')
    try {
      const resp = await fetch(`${API_BASE}/grc/kyc-cases`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          ...kycForm,
          declared_monthly_volume_usd: Number(kycForm.declared_monthly_volume_usd),
          country_code: String(kycForm.country_code).toUpperCase(),
        }),
      })
      if (!resp.ok) throw new Error('Failed to create KYC case')
      await fetchKycCases()
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="container">
      <section className="hero">
        <p className="tag">Portfolio PoC • Senior Fintech Tracks</p>
        <h1>Payments + GRC Intelligence Console</h1>
        <p>
          Demo for two interview narratives: payment orchestration with stablecoin settlement and KYC screening with LangGraph.
        </p>
      </section>

      <section className="panel">
        <h2>Track 1: Payments</h2>
        <form onSubmit={submitPayment} className="form-grid">
          <label>
            User ID
            <input value={paymentForm.user_id} onChange={(e) => setPaymentForm((f) => ({ ...f, user_id: e.target.value }))} required />
          </label>
          <label>
            Amount USD
            <input
              type="number"
              min="1"
              step="0.01"
              value={paymentForm.amount_usd}
              onChange={(e) => setPaymentForm((f) => ({ ...f, amount_usd: e.target.value }))}
              required
            />
          </label>
          <label>
            Wallet
            <input
              value={paymentForm.destination_wallet}
              onChange={(e) => setPaymentForm((f) => ({ ...f, destination_wallet: e.target.value }))}
              required
            />
          </label>
          <button disabled={loading} type="submit">Create Payment</button>
          <button disabled={loading} type="button" onClick={refreshAll}>Refresh All</button>
        </form>
      </section>

      <section className="stats">
        <article><h3>{paymentStats.total}</h3><p>Payments</p></article>
        <article><h3>{paymentStats.settled}</h3><p>Settled</p></article>
        <article><h3>{paymentStats.review}</h3><p>Payment Review</p></article>
        <article><h3>{paymentStats.rejected}</h3><p>Payment Rejected</p></article>
      </section>

      <section className="panel">
        <h2>Track 3: GRC / KYC</h2>
        <form onSubmit={submitKycCase} className="form-grid">
          <label>
            User ID
            <input value={kycForm.user_id} onChange={(e) => setKycForm((f) => ({ ...f, user_id: e.target.value }))} required />
          </label>
          <label>
            Full Name
            <input value={kycForm.full_name} onChange={(e) => setKycForm((f) => ({ ...f, full_name: e.target.value }))} required />
          </label>
          <label>
            Country (ISO2)
            <input value={kycForm.country_code} maxLength={2} onChange={(e) => setKycForm((f) => ({ ...f, country_code: e.target.value }))} required />
          </label>
          <label>
            Monthly Volume USD
            <input
              type="number"
              min="1"
              step="0.01"
              value={kycForm.declared_monthly_volume_usd}
              onChange={(e) => setKycForm((f) => ({ ...f, declared_monthly_volume_usd: e.target.value }))}
              required
            />
          </label>
          <label>
            Wallet
            <input value={kycForm.wallet_address} onChange={(e) => setKycForm((f) => ({ ...f, wallet_address: e.target.value }))} required />
          </label>
          <button disabled={loading} type="submit">Run KYC</button>
        </form>
      </section>

      <section className="stats">
        <article><h3>{kycStats.total}</h3><p>KYC Cases</p></article>
        <article><h3>{kycStats.approved}</h3><p>KYC Approved</p></article>
        <article><h3>{kycStats.flagged}</h3><p>KYC Flagged</p></article>
      </section>

      {error && <p className="error">{error}</p>}

      <section className="panel">
        <h2>Recent Payments</h2>
        {loading && <p>Loading...</p>}
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>User</th>
                <th>Amount</th>
                <th>Status</th>
                <th>Risk</th>
                <th>Tx Hash</th>
              </tr>
            </thead>
            <tbody>
              {payments.map((p) => (
                <tr key={p.id}>
                  <td>{p.id}</td>
                  <td>{p.user_id}</td>
                  <td>${p.amount_usd.toFixed(2)}</td>
                  <td>{p.status}</td>
                  <td>{p.risk_score.toFixed(3)}</td>
                  <td>{p.tx_hash ? `${p.tx_hash.slice(0, 10)}...` : '-'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="panel">
        <h2>Recent KYC Cases</h2>
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>User</th>
                <th>Name</th>
                <th>Country</th>
                <th>Status</th>
                <th>Risk</th>
                <th>Signals</th>
              </tr>
            </thead>
            <tbody>
              {kycCases.map((c) => (
                <tr key={c.id}>
                  <td>{c.id}</td>
                  <td>{c.user_id}</td>
                  <td>{c.full_name}</td>
                  <td>{c.country_code}</td>
                  <td>{c.status}</td>
                  <td>{c.risk_score.toFixed(3)}</td>
                  <td>{c.signals.join(', ') || '-'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </main>
  )
}
