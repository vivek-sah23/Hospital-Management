const { createRouter, createWebHistory } = VueRouter
const { reactive } = Vue
import { auth, homeFor } from './lib/store.js'
import AppShell from './components/AppShell.js'
import Landing from './views/public/Landing.js'
import Login from './views/public/Login.js'
import Register from './views/public/Register.js'

const shell = (role, children) => ({ path: '/' + role, component: AppShell, meta: { role }, children })
const pages = []
const page = (path) => { pages.push(path); return () => import('./views/' + path + '.js') }

// Load every page of a role in the background, so moving between pages doesn't wait for files.
export function prefetchPages(role) {
  const run = () => pages.filter((p) => p.startsWith(role + '/')).forEach((p) => import('./views/' + p + '.js').catch(() => {}))
  if ('requestIdleCallback' in window) requestIdleCallback(run, { timeout: 2000 })
  else setTimeout(run, 300)
}

// Thin bar at the top while a page is loading (only shown if it takes longer than 120 ms).
export const navState = reactive({ pending: false })
let navTimer
export const router = createRouter({
  history: createWebHistory(),
  scrollBehavior: (to, from, saved) => saved || { top: 0 },
  routes: [
    { path: '/', component: Landing, meta: { guest: true } },
    { path: '/login', component: Login, meta: { guest: true } },
    { path: '/register', component: Register, meta: { guest: true } },
    shell('patient', [
      { path: '', component: page('patient/Dashboard') },
      { path: 'doctors', component: page('patient/FindDoctors') },
      { path: 'doctors/:id', component: page('patient/DoctorBook') },
      { path: 'departments/:id', component: page('patient/Department') },
      { path: 'appointments', component: page('patient/Appointments') },
      { path: 'history', component: page('patient/History') },
      { path: 'profile', component: page('patient/Profile') },
    ]),
    shell('doctor', [
      { path: '', component: page('doctor/Dashboard') },
      { path: 'appointments', component: page('doctor/Appointments') },
      { path: 'appointments/:id', component: page('doctor/Consultation') },
      { path: 'availability', component: page('doctor/Availability') },
      { path: 'patients', component: page('doctor/Patients') },
      { path: 'patients/:id', component: page('doctor/PatientHistory') },
      { path: 'report', component: page('doctor/Report') },
    ]),
    shell('admin', [
      { path: '', component: page('admin/Dashboard') },
      { path: 'doctors', component: page('admin/Doctors') },
      { path: 'patients', component: page('admin/Patients') },
      { path: 'appointments', component: page('admin/Appointments') },
      { path: 'search', component: page('admin/Search') },
    ]),
    { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
})

// Role-based guard (same idea as the backend's role_required)
router.beforeEach((to) => {
  const match = to.matched.find((r) => r.meta.role)
  const role = match && match.meta.role
  if (role && !auth.user) return { path: '/login', query: { next: to.fullPath } }
  if (role && auth.user.role !== role) return homeFor(auth.user.role)
  if (to.meta.guest && auth.user) return homeFor(auth.user.role)
})

router.beforeEach(() => { clearTimeout(navTimer); navTimer = setTimeout(() => { navState.pending = true }, 120) })
router.afterEach(() => { clearTimeout(navTimer); navState.pending = false })
router.onError(() => { clearTimeout(navTimer); navState.pending = false })
