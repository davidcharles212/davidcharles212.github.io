import { NavLink } from 'react-router-dom'

const NAV_ITEMS = [
  { to: '/', label: 'Dashboard' },
  { to: '/sources', label: 'Content Sources' },
  { to: '/control-center', label: 'Control Center' },
  { to: '/creators', label: 'Creators' },
  { to: '/coverage', label: 'Coverage Matrix' },
  { to: '/settings', label: 'Settings' },
]

export default function Sidebar() {
  return (
    <nav
      style={{
        width: 220,
        padding: '24px 0',
        borderRight: '1px solid var(--border)',
        minHeight: '100vh',
      }}
    >
      <div style={{ padding: '0 20px', marginBottom: 24 }}>
        <div style={{ fontWeight: 700, fontSize: 16 }}>Thrust Research</div>
      </div>
      <ul style={{ listStyle: 'none', padding: 0, margin: 0 }}>
        {NAV_ITEMS.map(item => (
          <li key={item.to}>
            <NavLink
              to={item.to}
              className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}
              style={{
                display: 'block',
                padding: '8px 20px',
                color: 'var(--text-primary)',
                textDecoration: 'none',
                fontSize: 14,
              }}
            >
              {item.label}
            </NavLink>
          </li>
        ))}
      </ul>
    </nav>
  )
}
