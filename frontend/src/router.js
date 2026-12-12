import { createRouter, createWebHistory } from 'vue-router'
import { auth, homeFor } from './lib/store'
import AppShell from './components/AppShell.vue'
import Landing from './views/public/Landing.vue'
import Login from './views/public/Login.vue'
import Register from './views/public/Register.vue'

const shell = (role, children) => ({ path: `/${role}`, component: AppShell, meta: { role }, children })

export const router = createRouter({
  history: createWebHistory(),
  scrollBehavior: () => ({ top: 0 }),
  routes: [
    { path: '/', component: Landing, meta: { guest: true } },
    { path: '/login', component: Login, meta: { guest: true } },
    { path: '/register', component: Register, meta: { guest: true } },
    shell('patient', [
      { path: '', component: () => import('./views/patient/Dashboard.vue') },
      { path: 'doctors', component: () => import('./views/patient/FindDoctors.vue') },
      { path: 'doctors/:id', component: () => import('./views/patient/DoctorBook.vue') },
      { path: 'departments/:id', component: () => import('./views/patient/Department.vue') },
      { path: 'appointments', component: () => import('./views/patient/Appointments.vue') },
      { path: 'history', component: () => import('./views/patient/History.vue') },
      { path: 'profile', component: () => import('./views/patient/Profile.vue') },
    ]),
    shell('doctor', [
      { path: '', component: () => import('./views/doctor/Dashboard.vue') },
      { path: 'appointments', component: () => import('./views/doctor/Appointments.vue') },
      { path: 'appointments/:id', component: () => import('./views/doctor/Consultation.vue') },
      { path: 'availability', component: () => import('./views/doctor/Availability.vue') },
      { path: 'patients', component: () => import('./views/doctor/Patients.vue') },
      { path: 'patients/:id', component: () => import('./views/doctor/PatientHistory.vue') },
      { path: 'report', component: () => import('./views/doctor/Report.vue') },
    ]),
    shell('admin', [
      { path: '', component: () => import('./views/admin/Dashboard.vue') },
      { path: 'doctors', component: () => import('./views/admin/Doctors.vue') },
      { path: 'patients', component: () => import('./views/admin/Patients.vue') },
      { path: 'appointments', component: () => import('./views/admin/Appointments.vue') },
      { path: 'search', component: () => import('./views/admin/Search.vue') },
    ]),
    { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
})

// Role-based guard (same idea as v1's role_required decorator)
router.beforeEach((to) => {
  const role = to.matched.find((r) => r.meta.role)?.meta.role
  if (role && !auth.user) return { path: '/login', query: { next: to.fullPath } }
  if (role && auth.user.role !== role) return homeFor(auth.user.role)
  if (to.meta.guest && auth.user) return homeFor(auth.user.role)
})
