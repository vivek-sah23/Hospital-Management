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
            <span v-for="(c, i) in [...CHIPS, ...CHIPS]" :key="i" class="chip-lg"><span class="chip-ico"><i class="bi" :class="c.icon"></i></span>{{ c.label }}</span>
          </div>
          <div class="marquee-track reverse">
            <span v-for="(c, i) in [...CHIPS2, ...CHIPS2]" :key="i" class="chip-lg"><span class="chip-ico"><i class="bi" :class="c.icon"></i></span>{{ c.label }}</span>
          </div>
        </div>
      </div>
    </section>

    <div class="container">
      <div class="impact" v-reveal>
        <div v-for="s in stats" :key="s.l" class="impact-item">
          <span class="impact-ico"><i class="bi" :class="s.icon"></i></span>
          <div class="impact-v"><count-up :value="s.v"></count-up></div>
          <div class="impact-l">{{ s.l }}</div>
          <div class="impact-h">{{ s.h }}</div>
        </div>
      </div>
    </div>

    <section id="features" class="lp-section">
      <div class="container">
        <div class="mb-5" style="max-width: 36rem" v-reveal>
          <div class="eyebrow">Features</div>
          <h2 class="lp-h2">Everything a small hospital needs</h2>
          <p class="text-2 mb-0">From the first booking to the follow-up visit, every step is online.</p>
        </div>
        <div class="bento">
          <div v-for="(f, i) in FEATURES" :key="f.title" class="tile" :class="f.wide ? 'wide' : ''" v-reveal="(i % 3) * 90">
            <span class="ico" :class="f.tone"><i class="bi" :class="f.icon"></i></span>
            <h3>{{ f.title }}</h3>
            <p>{{ f.text }}</p>
            <div v-if="f.ui === 'toast'" class="tile-ui">
              <div class="mini-toast"><i class="bi bi-bell-fill"></i><div><b>Reminder: visit today</b><span>Dr. Priya Nair · 4:00 PM - 9:00 PM</span></div></div>
              <div class="mini-toast later"><i class="bi bi-chat-dots-fill"></i><div><b>Sent to Google Chat</b><span>6 patients reminded at 8:00 AM</span></div></div>
            </div>
            <div v-else-if="f.ui === 'chart'" class="tile-ui tile-chart">
              <div v-for="(v, j) in [3, 5, 2, 6, 4, 7, 5, 8, 6, 9]" :key="j" class="mini-bar" :class="{ up: j > 6 }" :style="{ height: v * 10 + '%', animationDelay: j * 50 + 'ms' }"></div>
            </div>
            <div v-else-if="f.ui === 'med'" class="tile-ui"><span class="med-tag"><i class="bi bi-capsule"></i>Aspirin 75 mg · Daily</span></div>
          </div>
        </div>
      </div>
    </section>

    <section id="roles" class="lp-section pt-0">
      <div class="container lp-narrow">
        <div class="roles-grid">
          <div v-reveal>
            <div class="eyebrow">One system, three roles</div>
            <h2 class="lp-h2 mb-3">Made for everyone in the hospital</h2>
            <p class="text-2">Each person gets their own dashboard with only what they need.</p>
            <div class="role-tabs mt-4"><div class="segmented">
              <button v-for="(r, key) in ROLES" :key="key" :class="{ active: role === key }" @click="role = key"><i class="bi" :class="r.icon"></i>{{ r.label }}</button>
            </div></div>
            <ul class="check-list mt-4">
              <li v-for="i in ROLES[role].items.slice(0, 3)" :key="role + i"><i class="bi bi-check-circle-fill"></i><span>{{ i }}</span></li>
            </ul>
          </div>
          <div v-reveal="120">
            <div class="preview-card">
              <div class="preview-chrome"><span></span><span></span><span></span><em>{{ ROLES[role].label }} view</em></div>
              <transition name="swap" mode="out-in"><role-preview :key="role" :role="role"></role-preview></transition>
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
              <div class="flex-grow-1 min-w-0"><div class="fw-semibold text-strong">{{ d.name }}</div><div class="small text-secondary">{{ SHORT[d.name] || 'Expert consultation and follow-up care.' }}</div></div>
              <span class="avatar-stack d-none d-sm-flex"><user-avatar v-for="n in (d.doctor_names || []).slice(0, 3)" :key="n" :name="n" size="1.75rem"></user-avatar></span>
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
import { onBeforeUnmount, onMounted, ref } from 'vue'
import AppLogo from '../../components/AppLogo.vue'
import CountUp from '../../components/CountUp.vue'
import UserAvatar from '../../components/UserAvatar.vue'
import RolePreview from '../../components/landing/RolePreview.vue'
import { api } from '../../lib/api.js'
import { deptIcon } from '../../lib/format.js'
import { theme, toggleTheme } from '../../lib/store.js'

const FEATURES = [
  { icon: 'bi-calendar2-check', tone: 'tone-accent', title: 'Book in seconds', text: 'See open morning and evening slots for the next 7 days and book with one click.' },
  { icon: 'bi-bell', tone: 'tone-amber', title: 'Daily reminders', text: 'Patients get a reminder by email or Google Chat on the day of their visit.', wide: true, ui: 'toast' },
  { icon: 'bi-bar-chart-line', tone: 'tone-blue', title: 'Reports and charts', text: 'Monthly activity reports for doctors and live charts for the admin.', wide: true, ui: 'chart' },
  { icon: 'bi-arrow-repeat', tone: 'tone-violet', title: 'Reschedule or cancel', text: 'Plans changed? Move or cancel a visit, and the slot opens up for someone else.' },
  { icon: 'bi-journal-medical', tone: 'tone-green', title: 'Full treatment history', text: 'Diagnosis, prescriptions and notes from every visit, in one timeline.', ui: 'med' },
  { icon: 'bi-filetype-csv', tone: 'tone-red', title: 'Export as CSV', text: 'Download your full history. The file is prepared in the background.' },
  { icon: 'bi-shield-check', tone: 'tone-accent', title: 'Role-based access', text: 'Patients, doctors and admins each see only what they are allowed to.' },
]
const SHORT = {
  Cardiology: 'Heart and blood vessel care, from checkups to procedures.',
  Neurology: 'Brain, spine and nerve conditions, including epilepsy.',
  Oncology: 'Cancer diagnosis, treatment plans and follow-up care.',
  Orthopedics: 'Bones, joints and sports injuries, surgery to rehab.',
  Pediatrics: 'Healthcare for infants, children and teenagers.',
}
const CHIPS = [
  { icon: 'bi-calendar2-check', label: 'Online booking' }, { icon: 'bi-bell', label: 'Daily reminders' },
  { icon: 'bi-capsule', label: 'Digital prescriptions' }, { icon: 'bi-arrow-repeat', label: 'Easy rescheduling' },
  { icon: 'bi-credit-card', label: 'Card and UPI payments' }, { icon: 'bi-filetype-csv', label: 'CSV export' },
  { icon: 'bi-bar-chart-line', label: 'Live charts' }, { icon: 'bi-shield-check', label: 'Role-based access' },
  { icon: 'bi-phone', label: 'Works on mobile' }, { icon: 'bi-moon-stars', label: 'Dark mode' },
]
const CHIPS2 = CHIPS.slice(5).concat(CHIPS.slice(0, 5))
const ROLES = {
  patient: { label: 'Patients', icon: 'bi-person-heart', items: ['Search doctors by name, specialization or free day', 'Book, reschedule or cancel appointments', 'Pay for completed visits by card or UPI (demo)', 'See every diagnosis and prescription, export as CSV'] },
  doctor: { label: 'Doctors', icon: 'bi-clipboard2-pulse', items: ["Today's patients and upcoming visits at a glance", 'Record diagnosis, prescription, notes and next visit', 'Open or close slots for the next 7 days', 'Monthly activity report, in the app and by email'] },
  admin: { label: 'Admins', icon: 'bi-shield-check', items: ['Add, edit, blacklist or remove doctors and patients', 'Search patients by name, ID or phone', 'Charts of appointments by day and by department', 'Run reminders and monthly reports on demand'] },
}

export default {
  components: { AppLogo, CountUp, UserAvatar, RolePreview },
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
    const stats = [
      { v: '< 30 sec', l: 'To book a visit', h: 'Pick a doctor, pick a slot, done.', icon: 'bi-lightning-charge' },
      { v: '100%', l: 'Digital records', h: 'Every diagnosis and prescription saved.', icon: 'bi-journal-medical' },
      { v: '3', l: 'Role-based portals', h: 'Patients, doctors and admins.', icon: 'bi-people' },
      { v: '0', l: 'Double bookings', h: 'One patient per slot, always.', icon: 'bi-shield-check' },
    ]
    // rotating word in the hero pill
    const WORDS = ['Cardiology', 'Neurology', 'Oncology', 'Orthopedics', 'Pediatrics']
    const word = ref(WORDS[0])
    let wi = 0, wordTimer
    onMounted(() => { wordTimer = setInterval(() => { wi = (wi + 1) % WORDS.length; word.value = WORDS[wi] }, 2200) })
    onBeforeUnmount(() => clearInterval(wordTimer))
    const tones = ['tone-red', 'tone-violet', 'tone-blue', 'tone-amber', 'tone-green', 'tone-accent']
    return { departments, scrolled, role, stats, word, CHIPS, CHIPS2, SHORT, tones, theme, toggleTheme, deptIcon, FEATURES, ROLES, year: new Date().getFullYear() }
  },
}
</script>
