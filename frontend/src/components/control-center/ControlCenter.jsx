import { useState, useEffect, useCallback } from 'react'
import { startScan, getScanStatus } from '../../api/scan'

function formatTimestamp(ts) {
  if (!ts) return '—'
  const d = new Date(ts)
  return d.toLocaleString()
}

function StageCard({ title, children }) {
  return (
    <div className="surface-card" style={{ padding: 20, marginBottom: 16 }}>
      <div style={{ fontWeight: 600, marginBottom: 12 }}>{title}</div>
      {children}
    </div>
  )
}

function StatRow({ items }) {
  return (
    <div style={{ display: 'flex', gap: 24, marginBottom: 12, flexWrap: 'wrap' }}>
      {items.map(({ label, value }) => (
        <div key={label}>
          <div style={{ fontSize: 11, color: 'var(--text-secondary)' }}>{label}</div>
          <div style={{ fontSize: 18, fontWeight: 700 }}>{value ?? '—'}</div>
        </div>
      ))}
    </div>
  )
}

export default function ControlCenter() {
  const [scanStatus, setScanStatus] = useState(null)
  const [loading, setLoading] = useState(false)

  const refresh = useCallback(() => {
    getScanStatus().then(setScanStatus).catch(() => {})
  }, [])

  useEffect(() => {
    document.title = 'Control Center - Thrust Research'
    refresh()
  }, [refresh])

  const handleStartScan = async () => {
    setLoading(true)
    try {
      await startScan('all')
      refresh()
    } catch {
      // error handled by caller
    } finally {
      setLoading(false)
    }
  }

  const hasRunning = scanStatus?.running?.length > 0

  // Aggregate stats from recent jobs by source type
  const redditImageCount = scanStatus?.recent
    ?.filter(j => j.job_type === 'reddit_scan')
    ?.reduce((sum, j) => sum + (j.processed_items || 0), 0) ?? 0
  const forumImageCount = scanStatus?.recent
    ?.filter(j => j.job_type === 'forum_scan')
    ?.reduce((sum, j) => sum + (j.processed_items || 0), 0) ?? 0
  const externalImageCount = scanStatus?.recent
    ?.filter(j => j.job_type === 'external_crawl')
    ?.reduce((sum, j) => sum + (j.processed_items || 0), 0) ?? 0

  const lastScan = scanStatus?.recent?.[0]

  return (
    <div style={{ padding: '24px 32px', maxWidth: 1200 }}>
      <h1 style={{ fontSize: 20, fontWeight: 700, marginBottom: 4 }}>
        Control Center
      </h1>
      <p style={{ color: 'var(--text-secondary)', marginBottom: 24 }}>
        Monitor and control the content pipeline.
      </p>

      {/* Content Acquisition */}
      <StageCard title="Content Acquisition">
        <StatRow items={[
          { label: 'Reddit', value: redditImageCount },
          { label: 'Forums', value: forumImageCount },
          { label: 'External', value: externalImageCount },
          { label: 'Last scan', value: formatTimestamp(lastScan?.started_at) },
        ]} />
        <button
          onClick={handleStartScan}
          disabled={loading || hasRunning}
          className="btn-primary"
        >
          {loading ? 'Starting...' : hasRunning ? 'Scan Running...' : 'Start Scan'}
        </button>
      </StageCard>

      {/* Running Scans */}
      {hasRunning && (
        <StageCard title="Running Scans">
          {scanStatus.running.map(job => (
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
        </StageCard>
      )}
    </div>
  )
}
