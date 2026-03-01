/**
 * Unified scan API client.
 *
 * Provides functions to trigger and monitor content scans across
 * Reddit, forums, and external sites via the /api/scan endpoints.
 */

function authHeader() {
  const token = localStorage.getItem('token')
  return token ? { Authorization: `Bearer ${token}` } : {}
}

export async function startScan(source = 'all', targets = [], maxItems = 500) {
  const res = await fetch('/api/scan/start', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', ...authHeader() },
    body: JSON.stringify({ source, targets, max_items: maxItems }),
  })
  if (!res.ok) throw new Error(await res.text())
  return res.json()
}

export async function getScanStatus() {
  const res = await fetch('/api/scan/status', { headers: authHeader() })
  if (!res.ok) throw new Error(await res.text())
  return res.json()
}

export async function getSourceHealth() {
  const res = await fetch('/api/scan/sources', { headers: authHeader() })
  if (!res.ok) throw new Error(await res.text())
  return res.json()
}
