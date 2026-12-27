import { createRouter, createWebHistory } from 'vue-router'
import { reactive } from 'vue'
import { auth, homeFor } from './lib/store.js'
import AppShell from './components/AppShell.vue'
import Landing from './views/public/Landing.vue'
import Login from './views/public/Login.vue'
import Register from './views/public/Register.vue'

const shell = (role, children) => ({ path: '/' + role, component: AppShell, meta: { role }, children })
const page = (path) => () => import('./views/' + path + '.vue')

// Thin bar at the top while a page is loading (only shown if it takes longer than 120 ms).
export const navState = reactive({ pending: false })
let navTimer
export const router = createRouter({
  history: createWebHistory(),
  // Links like /#departments scroll to that section, below the sticky top bar.
  scrollBehavior: (to, from, saved) => saved || (to.hash ? { el: to.hash, top: 72, behavior: 'smooth' } : { top: 0 }),
  routes: [
    { path: '/', component: Landing, meta: { guest: true } },
    { path: '/login', component: Login, meta: { guest: true } },
    { path: '/register', component: Register, meta: { guest: true } },
    { path: '/for-hospitals', component: page('public/ForHospitals') },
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
