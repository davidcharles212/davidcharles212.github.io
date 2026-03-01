import { useState, useEffect } from 'react'
import { startScan, getScanStatus, getSourceHealth } from '../api/scan'

const SOURCES = [
  { value: 'all', label: 'All Sources', desc: 'Scan Reddit, forums, and external sites simultaneously' },
  { value: 'reddit', label: 'Reddit', desc: 'Scan NSFW subreddits for creator content' },
  { value: 'forums', label: 'Forums', desc: 'Scan SMG, Simpcity, Nudostar (requires active accounts)' },
  { value: 'external', label: 'External Sites', desc: 'Crawl Coomer, Fapello, Erome, Kemono' },
]

function getPlaceholder(source) {
  switch (source) {
    case 'reddit': return 'Seed subreddits (optional), e.g. PetiteGoneWild, AsiansGoneWild'
    case 'forums': return 'Target usernames (optional), e.g. username1, username2'
    case 'external': return 'Creator URLs (optional), e.g. https://coomer.su/...'
    default: return 'Targets (optional, comma-separated)'
  }
}

function getTargetLabel(source) {
  switch (source) {
    case 'reddit': return 'Seed subreddits (optional)'
    case 'forums': return 'Target usernames (optional)'
    case 'external': return 'Creator URLs (optional)'
    default: return 'Targets (optional, comma-separated)'
  }
}

function SourceHealthPanel({ health }) {
  if (!health) return null

  const forumStatus = (platform) => {
    const info = health.forums?.[platform]
    if (!info) return { color: 'var(--text-secondary)', text: 'Unknown' }
    return info.active > 0
      ? { color: 'var(--success)', text: `${info.active} active` }
      : { color: 'var(--error)', text: '0 active' }
  }

  const smg = forumStatus('socialmediagirls')
  const simp = forumStatus('simpcity')

  return (
    <div className="surface-card" style={{ padding: 16, marginBottom: 24 }}>
      <div style={{ fontSize: 11, fontWeight: 700, marginBottom: 12, color: 'var(--text-secondary)' }}>
        SOURCE HEALTH
      </div>
      <div style={{ display: 'flex', gap: 24, flexWrap: 'wrap' }}>
        <div>
          <span style={{ color: 'var(--success)' }}>●</span> Reddit: Available
        </div>
        <div>
          <span style={{ color: smg.color }}>●</span> SMG: {smg.text}
        </div>
        <div>
          <span style={{ color: simp.color }}>●</span> Simpcity: {simp.text}
        </div>
        <div>
          <span style={{ color: 'var(--success)' }}>●</span> External: Available
        </div>
      </div>
    </div>
  )
}

function ScanForm({ onScanStarted }) {
  const [source, setSource] = useState('all')
  const [maxItems, setMaxItems] = useState(500)
  const [targets, setTargets] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const handleStart = async () => {
    setError(null)
    setLoading(true)
    try {
      const targetList = targets.trim()
        ? targets.split(',').map(s => s.trim()).filter(Boolean)
        : []
      await startScan(source, targetList, maxItems)
      setTargets('')
      if (onScanStarted) onScanStarted()
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="surface-card" style={{ padding: 20, marginBottom: 24 }}>
      <div style={{ fontWeight: 600, marginBottom: 16 }}>Start Content Scan</div>

      <div style={{ display: 'flex', gap: 16, marginBottom: 16 }}>
        <div style={{ flex: 1 }}>
          <label style={{ fontSize: 12, color: 'var(--text-secondary)' }}>Source</label>
          <select
            value={source}
            onChange={e => setSource(e.target.value)}
            className="input"
            style={{ width: '100%', marginTop: 4 }}
          >
            {SOURCES.map(s => (
              <option key={s.value} value={s.value}>{s.label}</option>
            ))}
          </select>
          <div style={{ fontSize: 11, color: 'var(--text-secondary)', marginTop: 4 }}>
            {SOURCES.find(s => s.value === source)?.desc}
          </div>
        </div>

        <div style={{ width: 120 }}>
          <label style={{ fontSize: 12, color: 'var(--text-secondary)' }}>Max Items</label>
          <input
            type="number"
            value={maxItems}
            onChange={e => setMaxItems(parseInt(e.target.value) || 500)}
            className="input"
            style={{ width: '100%', marginTop: 4 }}
          />
        </div>
      </div>

      {source !== 'all' && (
        <div style={{ marginBottom: 16 }}>
          <label style={{ fontSize: 12, color: 'var(--text-secondary)' }}>
            {getTargetLabel(source)}
          </label>
          <input
            type="text"
            value={targets}
            onChange={e => setTargets(e.target.value)}
            placeholder={getPlaceholder(source)}
            className="input"
            style={{ width: '100%', marginTop: 4 }}
          />
        </div>
      )}

      {error && (
        <div style={{ color: 'var(--error)', marginBottom: 12 }}>{error}</div>
      )}

      <button
        onClick={handleStart}
        disabled={loading}
        className="btn-primary"
        style={{ width: '100%' }}
      >
        {loading ? 'Starting...' : 'Start Scan'}
      </button>
    </div>
  )
}

function RecentScans({ status }) {
  if (!status) return null

  return (
    <div className="surface-card" style={{ padding: 20 }}>
      <div style={{ fontWeight: 600, marginBottom: 16 }}>Recent Scans</div>

      {status.running?.length > 0 && (
        <div style={{ marginBottom: 16 }}>
          <div style={{ fontSize: 12, color: 'var(--text-secondary)', marginBottom: 8 }}>RUNNING</div>
          {status.running.map(job => (
            <div key={job.id} style={{ padding: 8, background: 'var(--bg-elevated)', borderRadius: 4, marginBottom: 8 }}>
              {job.job_type} — {job.status} ({job.processed_items || 0}/{job.total_items || '?'})
            </div>
          ))}
        </div>
      )}

      {status.recent?.length > 0 && (
        <div>
          <div style={{ fontSize: 12, color: 'var(--text-secondary)', marginBottom: 8 }}>COMPLETED</div>
          {status.recent.slice(0, 5).map(job => (
            <div key={job.id} style={{ padding: 8, background: 'var(--bg-elevated)', borderRadius: 4, marginBottom: 8 }}>
              {job.job_type} — {job.status} — {job.processed_items} items
            </div>
          ))}
        </div>
      )}

      {!status.running?.length && !status.recent?.length && (
        <div style={{ color: 'var(--text-secondary)' }}>No recent scans. Start one above.</div>
      )}
    </div>
  )
}

export default function SourcesPage() {
  const [status, setStatus] = useState(null)
  const [health, setHealth] = useState(null)

  const refreshStatus = () => {
    getScanStatus().then(setStatus).catch(() => {})
  }

  useEffect(() => {
    document.title = 'Content Sources - Thrust Research'
    refreshStatus()
    getSourceHealth().then(setHealth).catch(() => {})
  }, [])

  return (
    <div style={{ padding: '24px 32px', maxWidth: 1200 }}>
      <h1 style={{ fontSize: 20, fontWeight: 700, marginBottom: 4 }}>
        Content Sources
      </h1>
      <p style={{ color: 'var(--text-secondary)', marginBottom: 24 }}>
        Scan content sources across Reddit, forums, and external sites.
      </p>

      <SourceHealthPanel health={health} />
      <ScanForm onScanStarted={refreshStatus} />
      <RecentScans status={status} />
    </div>
  )
}
