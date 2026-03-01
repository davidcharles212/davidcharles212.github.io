import { startScan } from '../api/scan'

const ACTIONS = [
  {
    label: 'Start Scan — All Sources',
    description: 'Scan Reddit, forums, and external sites',
    action: () => startScan('all'),
  },
  {
    label: 'Start Scan — Reddit',
    description: 'Scan Reddit for creator content',
    action: () => startScan('reddit'),
  },
  {
    label: 'Start Scan — Forums',
    description: 'Scan SMG, Simpcity, Nudostar',
    action: () => startScan('forums'),
  },
  {
    label: 'Start Scan — External',
    description: 'Crawl Coomer, Fapello, Erome, Kemono',
    action: () => startScan('external'),
  },
]

export default function QuickActions({ onActionComplete }) {
  const handleAction = async (action) => {
    try {
      await action()
      if (onActionComplete) onActionComplete()
    } catch {
      // Error handled by caller
    }
  }

  return (
    <div className="surface-card" style={{ padding: 20 }}>
      <div style={{ fontWeight: 600, marginBottom: 12 }}>Quick Actions</div>
      <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
        {ACTIONS.map(a => (
          <button
            key={a.label}
            onClick={() => handleAction(a.action)}
            className="btn-secondary"
            title={a.description}
          >
            {a.label}
          </button>
        ))}
      </div>
    </div>
  )
}
