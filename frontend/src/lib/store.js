// App-wide state: logged-in user, theme and toasts. Plain Vue reactivity, no extra libraries.
import { reactive, watch } from 'vue'
import { api, setUnauthorizedHandler, token } from './api.js'

export const auth = reactive({ user: null, ready: false })

export async function loadUser() {
  if (!token.get()) { auth.ready = true; return }
  try { auth.user = await api.get('/api/auth/me') } catch { logout() }
  auth.ready = true
}

export async function login(username, password) {
  const res = await api.post('/api/auth/login', { username, password })
  token.set(res.token)
  auth.user = res.user
  return res
}

export function logout() {
  token.clear()
  auth.user = null
}

setUnauthorizedHandler(() => { logout(); window.location.href = '/login' })

export const homeFor = (role) => ({ admin: '/admin', doctor: '/doctor', patient: '/patient' })[role] ?? '/login'

// ---- theme ----
const saved = localStorage.getItem('hms_theme')
export const theme = reactive({ mode: saved ?? (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light') })
const apply = () => { document.documentElement.setAttribute('data-bs-theme', theme.mode); localStorage.setItem('hms_theme', theme.mode) }
apply()
watch(() => theme.mode, apply)
export const toggleTheme = () => { theme.mode = theme.mode === 'dark' ? 'light' : 'dark' }

// ---- toasts ----
export const toasts = reactive([])
let nextId = 1
export function toast(message, type = 'success') {
  const id = nextId++
  toasts.push({ id, message, type })
  setTimeout(() => { const i = toasts.findIndex((t) => t.id === id); if (i >= 0) toasts.splice(i, 1) }, 4000)
}
export const toastError = (e) => toast(e?.message ?? 'Something went wrong.', 'danger')
