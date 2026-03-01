import { useState, useEffect } from 'react'
import { getScanStatus } from '../api/scan'

export default function Dashboard() {
  const [status, setStatus] = useState(null)

  useEffect(() => {
    document.title = 'Dashboard - Thrust Research'
    getScanStatus().then(setStatus).catch(() => {})
  }, [])

  const totalProcessed = status?.recent?.reduce(
    (sum, j) => sum + (j.processed_items || 0),
    0,
  ) ?? 0

  return (
    <div style={{ padding: '24px 32px', maxWidth: 1200 }}>
      <h1 style={{ fontSize: 20, fontWeight: 700, marginBottom: 4 }}>
        Dashboard
      </h1>
      <p style={{ color: 'var(--text-secondary)', marginBottom: 24 }}>
        Overview of content acquisition and processing.
      </p>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(200px, 1fr))', gap: 16, marginBottom: 24 }}>
        <div className="surface-card" style={{ padding: 16 }}>
          <div style={{ fontSize: 11, color: 'var(--text-secondary)' }}>ACTIVE SCANS</div>
          <div style={{ fontSize: 24, fontWeight: 700 }}>{status?.running?.length ?? 0}</div>
        </div>
        <div className="surface-card" style={{ padding: 16 }}>
          <div style={{ fontSize: 11, color: 'var(--text-secondary)' }}>ITEMS PROCESSED (24H)</div>
          <div style={{ fontSize: 24, fontWeight: 700 }}>{totalProcessed}</div>
        </div>
        <div className="surface-card" style={{ padding: 16 }}>
          <div style={{ fontSize: 11, color: 'var(--text-secondary)' }}>RECENT SCANS</div>
          <div style={{ fontSize: 24, fontWeight: 700 }}>{status?.recent?.length ?? 0}</div>
        </div>
      </div>

      {status?.running?.length > 0 && (
        <div className="surface-card" style={{ padding: 20 }}>
          <div style={{ fontWeight: 600, marginBottom: 12 }}>Running Scans</div>
          {status.running.map(job => (
            <div
              key={job.id}
              style={{
                padding: 8,
                background: 'var(--bg-elevated)',
                borderRadius: 4,
                marginBottom: 8,
              }}
            >
              {job.job_type} — {job.status} ({job.processed_items || 0}/{job.total_items || '?'})
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
