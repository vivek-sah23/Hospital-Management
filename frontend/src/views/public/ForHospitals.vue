<template>
  <div>
    <site-nav></site-nav>

    <section class="lp-section lp-intro">
      <div class="container">
        <div class="intro-text anim-up">
          <h1 class="lp-h1">One system for patients, doctors and hospital staff.</h1>
          <p class="lead text-2 mb-4">Each person signs in to their own dashboard and sees only what their role needs. Doctor and admin accounts are created by the hospital.</p>
          <router-link to="/login" class="btn btn-primary btn-lg">Log in</router-link>
        </div>
      </div>
    </section>

    <section id="roles" class="lp-section pt-0">
      <div class="container">
        <div class="roles-grid">
          <div v-reveal>
            <h2 class="lp-h2 mb-3">Made for everyone in the hospital</h2>
            <p class="text-2">Each person gets their own dashboard with only what they need.</p>
            <div class="role-tabs mt-4"><div class="segmented" role="tablist" aria-label="Roles">
              <button v-for="(r, key) in ROLES" :key="key" type="button" role="tab" :aria-selected="role === key ? 'true' : 'false'" :class="{ active: role === key }" @click="role = key"><i class="bi" :class="r.icon"></i>{{ r.label }}</button>
            </div></div>
            <ul class="check-list mt-4">
              <li v-for="i in ROLES[role].items" :key="role + i"><i class="bi bi-check-circle-fill"></i><span>{{ i }}</span></li>
            </ul>
          </div>
          <div v-reveal="120">
            <div class="preview-card">
              <div class="preview-chrome"><span></span><span></span><span></span><em>{{ ROLES[role].label }} view</em></div>
              <transition name="swap" mode="out-in"><role-preview :key="role" :role="role" :doctors="doctors" :departments="departments"></role-preview></transition>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="lp-section pt-0">
      <div class="container">
        <h2 class="lp-h2 mb-4" v-reveal>Tools for the people who run the hospital</h2>
        <div class="feature-grid cols-2">
          <div v-for="(f, i) in TOOLS" :key="f.title" class="feature" v-reveal="(i % 2) * 80">
            <span class="feature-ico"><i class="bi" :class="f.icon"></i></span>
            <div><h3>{{ f.title }}</h3><p>{{ f.text }}</p></div>
          </div>
        </div>
      </div>
    </section>

    <site-footer></site-footer>
  </div>
</template>

<script>
import { onMounted, ref } from 'vue'
import RolePreview from '../../components/landing/RolePreview.vue'
import SiteFooter from '../../components/landing/SiteFooter.vue'
import SiteNav from '../../components/landing/SiteNav.vue'
import { api } from '../../lib/api.js'

const ROLES = {
  patient: { label: 'Patients', icon: 'bi-person-heart', items: ['Search doctors by name, specialization or free day', 'Book, reschedule or cancel appointments', 'Pay for completed visits by card or UPI', 'See every diagnosis and prescription, export as CSV'] },
  doctor: { label: 'Doctors', icon: 'bi-clipboard2-pulse', items: ["Today's patients and upcoming visits at a glance", 'Record diagnosis, prescription, notes and next visit', 'Open or close slots for the next 7 days', 'Monthly activity report, in the app and by email'] },
  admin: { label: 'Admins', icon: 'bi-shield-check', items: ['Add, edit, blacklist or remove doctors and patients', 'Search patients by name, ID or phone', 'Charts of appointments by day and by department', 'Run reminders and monthly reports on demand'] },
}
const TOOLS = [
  { icon: 'bi-bar-chart-line', title: 'Reports and charts', text: 'Each doctor gets a monthly activity report in the app and by email. Admins see live charts of appointments by day and by department.' },
  { icon: 'bi-filetype-csv', title: 'CSV export', text: 'Patients can download their full treatment history as a CSV file. The file is prepared in the background.' },
  { icon: 'bi-shield-lock', title: 'Role-based access', text: 'Patients, doctors and admins each see only what they are allowed to. Doctors can open the records of their own patients only.' },
  { icon: 'bi-clock-history', title: 'Scheduled jobs', text: 'Visit-day reminders and monthly doctor reports run on a schedule, and admins can run them on demand.' },
]

// Staff-facing features, moved off the patient landing page.
export default {
  components: { RolePreview, SiteFooter, SiteNav },
  setup() {
    const role = ref('patient')
    const doctors = ref([])
    const departments = ref([])
    onMounted(async () => {
      try { [departments.value, doctors.value] = await Promise.all([api.get('/api/departments'), api.get('/api/public/doctors')]) } catch { /* previews show a placeholder */ }
    })
    return { role, doctors, departments, ROLES, TOOLS }
  },
}
</script>
