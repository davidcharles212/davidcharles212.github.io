import React, { useState } from 'react'

function authHeader() {
  const token = localStorage.getItem('token')
  return token ? { Authorization: `Bearer ${token}` } : {}
}

function BulkImportSection({ onImportComplete }) {
  const [jsonInput, setJsonInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)

  const handleBulkImport = async () => {
    setError(null)
    setResult(null)
    setLoading(true)

    try {
      const accounts = JSON.parse(jsonInput)
      const res = await fetch('/api/forum-accounts/import-bulk', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', ...authHeader() },
        body: JSON.stringify({ accounts }),
      })

      if (!res.ok) throw new Error(await res.text())

      const data = await res.json()
      setResult(data)
      onImportComplete?.()
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  const handleFileUpload = async (e) => {
    const file = e.target.files[0]
    if (!file) return

    setError(null)
    setResult(null)
    setLoading(true)

    try {
      const formData = new FormData()
      formData.append('file', file)

      const res = await fetch('/api/forum-accounts/import-file', {
        method: 'POST',
        headers: authHeader(),
        body: formData,
      })

      if (!res.ok) throw new Error(await res.text())

      const data = await res.json()
      setResult(data)
      onImportComplete?.()
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="surface-card" style={{ padding: 20, marginTop: 24 }}>
      <div style={{ fontWeight: 600, marginBottom: 16 }}>Bulk Import</div>

      <div style={{ marginBottom: 16 }}>
        <label style={{ fontSize: 12, color: 'var(--text-secondary)' }}>
          Upload CSV or JSON file
        </label>
        <input
          type="file"
          accept=".csv,.json"
          onChange={handleFileUpload}
          style={{ display: 'block', marginTop: 8 }}
        />
        <div style={{ fontSize: 11, color: 'var(--text-secondary)', marginTop: 4 }}>
          CSV: platform,username,password,email,xf_user,xf_csrf,xf_session
        </div>
      </div>

      <div style={{ marginBottom: 16 }}>
        <label style={{ fontSize: 12, color: 'var(--text-secondary)' }}>
          Or paste JSON directly
        </label>
        <textarea
          value={jsonInput}
          onChange={(e) => setJsonInput(e.target.value)}
          placeholder='[{"platform": "simpcity", "username": "user1", "cookies": {"xf_user": "..."}}]'
          style={{
            width: '100%',
            height: 120,
            marginTop: 8,
            fontFamily: 'monospace',
            fontSize: 12,
          }}
          className="input"
        />
      </div>

      <button
        onClick={handleBulkImport}
        disabled={loading || !jsonInput.trim()}
        className="btn-primary"
      >
        {loading ? 'Importing...' : 'Import from JSON'}
      </button>

      {error && (
        <div style={{ color: 'var(--error)', marginTop: 12 }}>{error}</div>
      )}

      {result && (
        <div
          style={{
            marginTop: 16,
            padding: 12,
            background: 'var(--bg-elevated)',
            borderRadius: 4,
          }}
        >
          <div style={{ fontWeight: 600, marginBottom: 8 }}>Import Result</div>
          <div>Created: {result.created}</div>
          <div>Updated: {result.updated}</div>
          <div>Errors: {result.errors}</div>
          {result.errors > 0 && (
            <div style={{ marginTop: 8, fontSize: 12 }}>
              {result.results
                .filter((r) => r.status === 'error')
                .map((r, i) => (
                  <div key={i} style={{ color: 'var(--error)' }}>
                    {r.username}@{r.platform}: {r.error}
                  </div>
                ))}
            </div>
          )}
        </div>
      )}
    </div>
  )
}

export default function ForumAccountsPage() {
  const [refreshKey, setRefreshKey] = useState(0)

  const handleImportComplete = () => {
    setRefreshKey((k) => k + 1)
  }

  return (
    <div style={{ maxWidth: 800, margin: '0 auto', padding: 24 }}>
      <h2>Forum Accounts</h2>
      <BulkImportSection
        key={refreshKey}
        onImportComplete={handleImportComplete}
      />
    </div>
  )
}
