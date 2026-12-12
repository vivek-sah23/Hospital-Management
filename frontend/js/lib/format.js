export const parseDate = (iso) => { const [y, m, d] = iso.split('-').map(Number); return new Date(y, m - 1, d) }
export const fmtDate = (iso, opts = { day: 'numeric', month: 'short', year: 'numeric' }) => parseDate(iso).toLocaleDateString('en-IN', opts)
export const fmtDay = (iso) => parseDate(iso).toLocaleDateString('en-IN', { weekday: 'short', day: 'numeric', month: 'short' })
export const fmtTime = (hhmm) => { const [h, m] = hhmm.split(':').map(Number); const d = new Date(); d.setHours(h, m); return d.toLocaleTimeString('en-IN', { hour: 'numeric', minute: '2-digit' }) }
export const fmtDateTime = (iso) => new Date(iso).toLocaleString('en-IN', { day: 'numeric', month: 'short', hour: 'numeric', minute: '2-digit' })
export const isoDate = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
export const todayIso = () => isoDate(new Date())
export const isToday = (iso) => iso === todayIso()
export function relativeDay(iso) {
  const t = new Date(); t.setHours(0, 0, 0, 0)
  const diff = Math.round((parseDate(iso) - t) / 86400000)
  return diff === 0 ? 'Today' : diff === 1 ? 'Tomorrow' : diff === -1 ? 'Yesterday' : fmtDay(iso)
}
export const inr = (n) => new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(n ?? 0)
export const initials = (name = '') => name.replace(/^dr\.?\s+/i, '').split(/\s+/).slice(0, 2).map((p) => p[0]?.toUpperCase() ?? '').join('')
export const deptIcon = (name) => ({ Cardiology: 'bi-heart-pulse', Neurology: 'bi-lightning-charge', Oncology: 'bi-virus', Orthopedics: 'bi-person-walking', Pediatrics: 'bi-balloon-heart' })[name] ?? 'bi-hospital'
