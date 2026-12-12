// Small fetch wrapper: adds the JWT and turns errors into readable messages.
const TOKEN_KEY = 'hms_token'
let onUnauthorized = null

// Last response for each GET url. Pages show it instantly when you come back,
// then refresh in the background. Any change (POST/PUT/DELETE) or login/logout empties it.
export const responseCache = new Map()

export const token = {
  get: () => localStorage.getItem(TOKEN_KEY),
  set: (t) => { responseCache.clear(); localStorage.setItem(TOKEN_KEY, t) },
  clear: () => { responseCache.clear(); localStorage.removeItem(TOKEN_KEY) },
}
export const setUnauthorizedHandler = (fn) => { onUnauthorized = fn }

export class ApiError extends Error {
  constructor(message, status, field) { super(message); this.status = status; this.field = field }
}

async function request(method, path, body) {
  const headers = {}
  const t = token.get()
  if (t) headers.Authorization = 'Bearer ' + t
  if (body !== undefined) headers['Content-Type'] = 'application/json'
  if (method !== 'GET') responseCache.clear()
  let res
  try {
    res = await fetch(path, { method, headers, body: body !== undefined ? JSON.stringify(body) : undefined })
  } catch {
    throw new ApiError('Cannot reach the server. Is the backend running?', 0)
  }
  const isJson = (res.headers.get('content-type') || '').includes('application/json')
  const data = isJson ? await res.json() : await res.text()
  if (!res.ok) {
    if (res.status === 401 && t && onUnauthorized) onUnauthorized()
    throw new ApiError(isJson && data && data.detail ? data.detail : 'Something went wrong.', res.status, isJson && data ? data.field : null)
  }
  if (method !== 'GET') responseCache.clear()
  else if (isJson) responseCache.set(path, data)
  return data
}

export const api = {
  get: (p) => request('GET', p),
  post: (p, b = {}) => request('POST', p, b),
  put: (p, b) => request('PUT', p, b),
  del: (p) => request('DELETE', p),
  async download(path, filename) {
    const res = await fetch(path, { headers: { Authorization: 'Bearer ' + token.get() } })
    if (!res.ok) throw new ApiError('Download failed.', res.status)
    const url = URL.createObjectURL(await res.blob())
    Object.assign(document.createElement('a'), { href: url, download: filename }).click()
    URL.revokeObjectURL(url)
  },
}

export function qs(params) {
  const s = new URLSearchParams()
  Object.entries(params).forEach(([k, v]) => { if (v !== undefined && v !== null && v !== '') s.set(k, v) })
  const str = s.toString()
  return str ? '?' + str : ''
}
