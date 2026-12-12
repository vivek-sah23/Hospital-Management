<template>
  <div>
    <header class="lp-nav" :class="{ scrolled: scrolled }">
      <div class="container d-flex align-items-center gap-4" style="height: 3.75rem">
        <app-logo></app-logo>
        <nav class="d-none d-md-flex gap-4">
          <a class="nav-a" href="#features">Features</a><a class="nav-a" href="#roles">For you</a><a class="nav-a" href="#departments">Departments</a>
        </nav>
        <div class="ms-auto d-flex align-items-center gap-2">
          <button class="btn btn-ghost btn-icon" :aria-label="theme.mode === 'dark' ? 'Switch to light theme' : 'Switch to dark theme'" @click="toggleTheme"><i class="bi" :class="theme.mode === 'dark' ? 'bi-sun' : 'bi-moon'"></i></button>
          <router-link to="/login" class="btn btn-ghost d-none d-sm-inline-flex">Log in</router-link>
          <router-link to="/register" class="btn btn-primary">Get started</router-link>
        </div>
      </div>
    </header>

    <section class="hero">
      <div class="blob b1"></div><div class="blob b2"></div><div class="blob b3"></div><div class="grid-bg"></div>
      <div class="container position-relative text-center">
        <span class="pill anim-up" style="--i: 0"><span class="tag">Live</span>Now booking<transition name="word" mode="out-in"><b :key="word" class="pill-word">{{ word }}</b></transition></span>
        <h1 class="mt-4 mb-3 anim-up" style="--i: 1">Hospital care,<br /><span class="grad-text">without the waiting room.</span></h1>
        <p class="lead mb-4 anim-up" style="--i: 2">Find the right specialist, pick a morning or evening slot, and keep every diagnosis and prescription in one place. Built for patients, doctors and hospital staff.</p>
        <div class="d-flex flex-wrap justify-content-center gap-2 anim-up" style="--i: 3">
          <router-link to="/register" class="btn btn-primary btn-lg">Book your first visit <i class="bi bi-arrow-right"></i></router-link>
          <router-link to="/login" class="btn btn-secondary btn-lg">Log in</router-link>
        </div>
        <div class="marquee anim-up" style="--i: 4" aria-hidden="true">
          <div class="marquee-track">
            <span v-for="(c, i) in [...CHIPS, ...CHIPS]" :key="i" class="chip-lg"><i class="bi" :class="c.icon"></i>{{ c.label }}</span>
          </div>
        </div>
      </div>
    </section>

    <div class="container"><div class="stats-row" v-reveal><div v-for="s in stats" :key="s.l"><div class="v"><count-up :value="s.v"></count-up></div><div class="l">{{ s.l }}</div></div></div></div>

    <section id="features" class="lp-section">
      <div class="container">
        <div class="mb-5" style="max-width: 36rem" v-reveal>
          <div class="eyebrow">Features</div>
          <h2 class="lp-h2">Everything a small hospital needs</h2>
          <p class="text-2 mb-0">From the first booking to the follow-up visit, every step is online.</p>
        </div>
        <div class="feature-grid">
          <div v-for="(f, i) in FEATURES" :key="f.title" v-reveal="(i % 3) * 90">
            <span class="ico" :class="f.tone"><i class="bi" :class="f.icon"></i></span>
            <h3>{{ f.title }}</h3>
            <p>{{ f.text }}</p>
          </div>
        </div>
      </div>
    </section>

    <section id="roles" class="lp-section pt-0">
      <div class="container">
        <div class="row g-5 align-items-center">
          <div class="col-lg-5" v-reveal>
            <div class="eyebrow">One system, three roles</div>
            <h2 class="lp-h2 mb-3">Made for everyone in the hospital</h2>
            <p class="text-2">Each person gets their own dashboard with only what they need.</p>
            <div class="role-tabs mt-4"><div class="segmented">
              <button v-for="(r, key) in ROLES" :key="key" :class="{ active: role === key }" @click="role = key"><i class="bi" :class="r.icon"></i>{{ r.label }}</button>
            </div></div>
          </div>
          <div class="col-lg-7" v-reveal="120">
            <div class="panel p-4 p-lg-5">
              <transition name="modal" mode="out-in">
                <div :key="role">
                  <div class="d-flex align-items-center gap-3 mb-4"><span class="ico tone-accent" style="width: 2.75rem; height: 2.75rem; font-size: 1.25rem"><i class="bi" :class="ROLES[role].icon"></i></span><h3 class="h5 mb-0">For {{ ROLES[role].label.toLowerCase() }}</h3></div>
                  <ul class="check-list"><li v-for="i in ROLES[role].items" :key="i"><i class="bi bi-check-circle-fill"></i><span>{{ i }}</span></li></ul>
                </div>
              </transition>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section id="departments" class="lp-section pt-0">
      <div class="container">
        <div class="row g-5">
          <div class="col-lg-5" v-reveal>
            <div class="eyebrow">Departments</div>
            <h2 class="lp-h2 mb-3">Specialists for every need</h2>
            <p class="text-2">Compare doctors by experience and fee, and see their free slots for the week.</p>
            <div class="d-grid gap-3 mt-4">
              <div class="d-flex gap-3"><span class="step-num">1</span><div><div class="fw-semibold text-strong">Create an account</div><div class="small text-secondary">Name, username and password. That's it.</div></div></div>
              <div class="d-flex gap-3"><span class="step-num">2</span><div><div class="fw-semibold text-strong">Pick a doctor and a slot</div><div class="small text-secondary">Morning 08:00–12:00 or evening 16:00–21:00.</div></div></div>
              <div class="d-flex gap-3"><span class="step-num">3</span><div><div class="fw-semibold text-strong">Visit and get your notes</div><div class="small text-secondary">Diagnosis and prescription are saved to your history.</div></div></div>
            </div>
          </div>
          <div class="col-lg-7">
            <router-link v-for="(d, i) in departments" :key="d.id" to="/register" class="dept-link" v-reveal="i * 70">
              <span class="ico" :class="tones[i % tones.length]"><i class="bi" :class="deptIcon(d.name)"></i></span>
              <div class="flex-grow-1 min-w-0"><div class="fw-semibold text-strong">{{ d.name }}</div><div class="small text-secondary text-truncate">{{ d.description || 'Expert consultation and follow-up care.' }}</div></div>
              <span class="small text-secondary num text-nowrap">{{ d.doctor_count }} {{ d.doctor_count === 1 ? 'doctor' : 'doctors' }}</span>
              <i class="bi bi-arrow-right arrow"></i>
            </router-link>
            <div v-if="!departments.length" class="small text-secondary py-4">Departments appear here once the server is running.</div>
          </div>
        </div>
      </div>
    </section>

    <section class="closing">
      <div class="container text-center" v-reveal>
        <h2 class="lp-h2 mb-3">Your next appointment is<br /><span class="grad-text">a few clicks away.</span></h2>
        <p class="text-2 mb-4">Free to sign up. No queues, no phone calls.</p>
        <div class="d-flex flex-wrap gap-2 justify-content-center">
          <router-link to="/register" class="btn btn-primary btn-lg">Get started <i class="bi bi-arrow-right"></i></router-link>
          <router-link to="/login" class="btn btn-secondary btn-lg">Log in</router-link>
        </div>
      </div>
    </section>

    <footer class="lp-foot py-4 mt-4">
      <div class="container small text-secondary">
        <div>Designed &amp; Developed by <span class="fw-semibold text-strong">Vivek</span></div>
        <div class="xsmall mt-1">&copy; {{ year }} All rights reserved.</div>
      </div>
    </footer>
  </div>
</template>

<script>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import AppLogo from '../../components/AppLogo.vue'
import CountUp from '../../components/CountUp.vue'
import { api } from '../../lib/api.js'
import { deptIcon } from '../../lib/format.js'
import { theme, toggleTheme } from '../../lib/store.js'

const FEATURES = [
  { icon: 'bi-calendar2-check', tone: 'tone-accent', title: 'Book in seconds', text: 'See open morning and evening slots for the next 7 days and book with one click.' },
  { icon: 'bi-arrow-repeat', tone: 'tone-blue', title: 'Reschedule or cancel', text: 'Plans changed? Move or cancel a visit, and the slot opens up for someone else.' },
  { icon: 'bi-bell', tone: 'tone-amber', title: 'Daily reminders', text: 'Patients get a reminder by email or Google Chat on the day of their visit.' },
  { icon: 'bi-journal-medical', tone: 'tone-violet', title: 'Full treatment history', text: 'Diagnosis, prescriptions and notes from every visit, in one timeline.' },
  { icon: 'bi-filetype-csv', tone: 'tone-green', title: 'Export as CSV', text: 'Download your full history. The file is prepared in the background.' },
  { icon: 'bi-bar-chart-line', tone: 'tone-red', title: 'Reports and charts', text: 'Monthly activity reports for doctors and live charts for the admin.' },
]
const CHIPS = [
  { icon: 'bi-calendar2-check', label: 'Online booking' }, { icon: 'bi-bell', label: 'Daily reminders' },
  { icon: 'bi-capsule', label: 'Digital prescriptions' }, { icon: 'bi-arrow-repeat', label: 'Easy rescheduling' },
  { icon: 'bi-credit-card', label: 'Card and UPI payments' }, { icon: 'bi-filetype-csv', label: 'CSV export' },
  { icon: 'bi-bar-chart-line', label: 'Live charts' }, { icon: 'bi-shield-check', label: 'Role-based access' },
  { icon: 'bi-phone', label: 'Works on mobile' }, { icon: 'bi-moon-stars', label: 'Dark mode' },
]
const ROLES = {
  patient: { label: 'Patients', icon: 'bi-person-heart', items: ['Search doctors by name, specialization or free day', 'Book, reschedule or cancel appointments', 'Pay for completed visits by card or UPI (demo)', 'See every diagnosis and prescription, export as CSV'] },
  doctor: { label: 'Doctors', icon: 'bi-clipboard2-pulse', items: ["Today's patients and upcoming visits at a glance", 'Record diagnosis, prescription, notes and next visit', 'Open or close slots for the next 7 days', 'Monthly activity report, in the app and by email'] },
  admin: { label: 'Admins', icon: 'bi-shield-check', items: ['Add, edit, blacklist or remove doctors and patients', 'Search patients by name, ID or phone', 'Charts of appointments by day and by department', 'Run reminders and monthly reports on demand'] },
}

export default {
  components: { AppLogo, CountUp },
  setup() {
    const departments = ref([])
    const scrolled = ref(false)
    const role = ref('patient')
    const onScroll = () => { scrolled.value = window.scrollY > 8 }
    onMounted(async () => {
      window.addEventListener('scroll', onScroll, { passive: true })
      try { departments.value = await api.get('/api/departments') } catch { /* the page still works without the API */ }
    })
    onBeforeUnmount(() => window.removeEventListener('scroll', onScroll))
    const doctorTotal = computed(() => departments.value.reduce((n, d) => n + d.doctor_count, 0))
    const stats = computed(() => [
      { v: departments.value.length || '5', l: 'Departments' },
      { v: doctorTotal.value || '8', l: 'Specialists' },
      { v: '7 days', l: 'Booking window' },
      { v: '2 slots', l: 'Every day' },
    ])
    // rotating word in the hero pill
    const WORDS = ['Cardiology', 'Neurology', 'Oncology', 'Orthopedics', 'Pediatrics']
    const word = ref(WORDS[0])
    let wi = 0, wordTimer
    onMounted(() => { wordTimer = setInterval(() => { wi = (wi + 1) % WORDS.length; word.value = WORDS[wi] }, 2200) })
    onBeforeUnmount(() => clearInterval(wordTimer))
    const tones = ['tone-red', 'tone-violet', 'tone-blue', 'tone-amber', 'tone-green', 'tone-accent']
    return { departments, scrolled, role, stats, word, CHIPS, tones, theme, toggleTheme, deptIcon, FEATURES, ROLES, year: new Date().getFullYear() }
  },
}
</script>
