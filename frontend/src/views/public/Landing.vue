<template>
  <div class="landing">
    <!-- nav -->
    <header class="lp-nav" :class="{ scrolled }">
      <div class="container d-flex align-items-center gap-3 py-3">
        <AppLogo :light="!scrolled" />
        <nav class="d-none d-md-flex gap-4 ms-4 small fw-medium">
          <a href="#departments">Departments</a><a href="#how">How it works</a><a href="#features">Features</a>
        </nav>
        <div class="ms-auto d-flex align-items-center gap-2">
          <button class="btn btn-icon theme-btn" :aria-label="theme.mode === 'dark' ? 'Switch to light theme' : 'Switch to dark theme'" @click="toggleTheme"><i class="bi" :class="theme.mode === 'dark' ? 'bi-sun' : 'bi-moon-stars'" /></button>
          <RouterLink to="/login" class="btn login-btn d-none d-sm-inline-flex">Log in</RouterLink>
          <RouterLink to="/register" class="btn cta-btn">Get started</RouterLink>
        </div>
      </div>
    </header>

    <!-- hero -->
    <section class="hero">
      <div class="blob b1" /><div class="blob b2" /><div class="grid-bg" />
      <div class="container position-relative text-center hero-inner">
        <span class="pill"><i class="bi bi-stars" />Book a doctor in under a minute</span>
        <h1 class="display-4 fw-bold mt-3 mb-3">Healthcare that fits<br /><span class="grad-text">around your day.</span></h1>
        <p class="lead hero-lead mx-auto">Find the right specialist, pick a morning or evening slot, and keep every diagnosis and prescription in one place. Built for patients, doctors and hospital staff.</p>
        <div class="d-flex flex-wrap justify-content-center gap-2 mt-4">
          <RouterLink to="/register" class="btn btn-lg cta-btn px-4">Create free account <i class="bi bi-arrow-right" /></RouterLink>
          <RouterLink to="/login" class="btn btn-lg ghost-btn px-4"><i class="bi bi-box-arrow-in-right" />I have an account</RouterLink>
        </div>
        <div class="trust mt-5">
          <div v-for="s in stats" :key="s.label" class="trust-item">
            <div class="fs-2 fw-bold fw-num">{{ s.value }}</div>
            <div class="small">{{ s.label }}</div>
          </div>
        </div>
      </div>
      <!-- floating feature chips -->
      <div class="container position-relative d-none d-lg-block">
        <div class="float-row">
          <div v-for="(c, i) in chips" :key="c.title" class="float-chip" :style="{ animationDelay: `${i * 0.6}s` }">
            <span class="icon-tile" :style="{ background: c.bg, color: c.fg }"><i class="bi" :class="c.icon" /></span>
            <div class="text-start"><div class="fw-semibold small">{{ c.title }}</div><div class="small opacity-75">{{ c.text }}</div></div>
          </div>
        </div>
      </div>
    </section>

    <!-- departments -->
    <section id="departments" class="py-5">
      <div class="container py-lg-4">
        <div class="text-center mb-5">
          <div class="eyebrow">Departments</div>
          <h2 class="fw-bold">Specialists for every need</h2>
          <p class="text-secondary mx-auto" style="max-width: 34rem">Browse departments, compare doctors by experience and fee, and see open slots for the next seven days.</p>
        </div>
        <div class="row g-3">
          <div v-for="(d, i) in departments" :key="d.id" class="col-sm-6 col-lg-4">
            <RouterLink to="/register" class="dept-card app-card h-100" :style="{ '--tone': tones[i % tones.length] }">
              <span class="dept-icon"><i class="bi" :class="deptIcon(d.name)" /></span>
              <div class="flex-grow-1">
                <div class="d-flex justify-content-between align-items-center"><h3 class="h6 fw-semibold mb-0 text-body-emphasis">{{ d.name }}</h3><span class="count fw-num">{{ d.doctor_count }} {{ d.doctor_count === 1 ? 'doctor' : 'doctors' }}</span></div>
                <p class="small text-secondary mb-0 mt-1">{{ d.description || 'Expert consultation and follow-up care.' }}</p>
              </div>
            </RouterLink>
          </div>
          <div v-if="!departments.length" class="col-12 text-center text-secondary small">Departments will appear here once the server is running.</div>
        </div>
      </div>
    </section>

    <!-- how it works -->
    <section id="how" class="py-5 bg-band">
      <div class="container py-lg-4">
        <div class="text-center mb-5"><div class="eyebrow">How it works</div><h2 class="fw-bold">Three steps to your appointment</h2></div>
        <div class="row g-4 steps">
          <div v-for="(s, i) in steps" :key="s.title" class="col-md-4">
            <div class="step">
              <div class="step-num">{{ i + 1 }}</div>
              <i class="bi step-icon" :class="s.icon" />
              <h3 class="h5 fw-semibold mt-3 text-body-emphasis">{{ s.title }}</h3>
              <p class="text-secondary mb-0">{{ s.text }}</p>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- features per role -->
    <section id="features" class="py-5">
      <div class="container py-lg-4">
        <div class="text-center mb-5"><div class="eyebrow">One system, three roles</div><h2 class="fw-bold">Everyone gets the tools they need</h2></div>
        <div class="row g-4">
          <div v-for="r in roles" :key="r.title" class="col-lg-4">
            <div class="role-card app-card h-100 p-4" :style="{ '--tone': r.tone }">
              <span class="role-icon"><i class="bi" :class="r.icon" /></span>
              <h3 class="h5 fw-semibold mt-3 text-body-emphasis">{{ r.title }}</h3>
              <ul class="list-unstyled d-grid gap-2 mb-0 mt-3">
                <li v-for="f in r.items" :key="f" class="d-flex gap-2"><i class="bi bi-check-circle-fill tick" /><span>{{ f }}</span></li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- cta band -->
    <section class="pb-5">
      <div class="container">
        <div class="cta-band">
          <div class="blob b3" />
          <div class="position-relative">
            <h2 class="fw-bold mb-2">Your next appointment is a few clicks away.</h2>
            <p class="mb-4 opacity-75">Free to sign up. Reminders on the day of your visit, and your full history whenever you need it.</p>
            <div class="d-flex flex-wrap gap-2 justify-content-center">
              <RouterLink to="/register" class="btn btn-lg btn-light fw-semibold px-4 text-dark">Get started</RouterLink>
              <RouterLink to="/login" class="btn btn-lg ghost-btn px-4">Log in</RouterLink>
            </div>
          </div>
        </div>
      </div>
    </section>

    <footer class="border-top py-4">
      <div class="container d-flex flex-column flex-sm-row gap-2 justify-content-between align-items-center small text-secondary">
        <AppLogo />
        <span>Hospital Management System · Flask + Vue · {{ new Date().getFullYear() }}</span>
      </div>
    </footer>
  </div>
</template>

<script setup>
import { onBeforeUnmount, onMounted, ref, computed } from 'vue'
import AppLogo from '@/components/AppLogo.vue'
import { api } from '@/lib/api'
import { deptIcon } from '@/lib/format'
import { theme, toggleTheme } from '@/lib/store'

const departments = ref([])
const scrolled = ref(false)
const onScroll = () => { scrolled.value = window.scrollY > 40 }
onMounted(async () => {
  window.addEventListener('scroll', onScroll, { passive: true })
  try { departments.value = await api.get('/api/departments') } catch { /* landing still works offline */ }
})
onBeforeUnmount(() => window.removeEventListener('scroll', onScroll))

const doctorTotal = computed(() => departments.value.reduce((n, d) => n + d.doctor_count, 0))
const stats = computed(() => [
  { value: departments.value.length || '5+', label: 'Departments' },
  { value: doctorTotal.value || '8+', label: 'Specialists' },
  { value: '7 days', label: 'Booking window' },
  { value: '24/7', label: 'Online access' },
])
const tones = ['#f43f5e', '#8b5cf6', '#0ea5e9', '#f59e0b', '#10b981', '#ec4899']
const chips = [
  { icon: 'bi-calendar2-check', title: 'Instant booking', text: 'Morning & evening slots', bg: 'rgba(16,185,129,.18)', fg: '#34d399' },
  { icon: 'bi-bell', title: 'Daily reminders', text: 'Email or Google Chat', bg: 'rgba(245,158,11,.18)', fg: '#fbbf24' },
  { icon: 'bi-file-earmark-medical', title: 'Visit history', text: 'Export as CSV anytime', bg: 'rgba(139,92,246,.2)', fg: '#c4b5fd' },
  { icon: 'bi-credit-card-2-front', title: 'Pay online', text: 'Card or UPI', bg: 'rgba(14,165,233,.2)', fg: '#7dd3fc' },
]
const steps = [
  { icon: 'bi-person-plus', title: 'Create your account', text: 'Sign up in seconds with your name and a password. Add phone and email for reminders.' },
  { icon: 'bi-search-heart', title: 'Find a specialist', text: 'Search by name or specialization, filter by department or by the day you are free.' },
  { icon: 'bi-calendar-heart', title: 'Book & visit', text: 'Pick an open slot, pay online if you like, and get a reminder on the day.' },
]
const roles = [
  { icon: 'bi-person-heart', title: 'Patients', tone: '#10b981', items: ['Book, reschedule or cancel visits', 'Diagnosis, prescriptions and notes in one timeline', 'Download your history as CSV', 'Dummy card / UPI payment'] },
  { icon: 'bi-clipboard2-pulse', title: 'Doctors', tone: '#0ea5e9', items: ['Today and upcoming appointments at a glance', 'Record diagnosis, prescription and next visit', 'Set availability for the next 7 days', 'Monthly activity report by email'] },
  { icon: 'bi-shield-check', title: 'Admins', tone: '#8b5cf6', items: ['Add, edit and blacklist doctors and patients', 'Search by name, ID, phone or specialization', 'Charts of appointments by day and department', 'Run reminders and reports on demand'] },
]
</script>

<style scoped>
.landing { --hero-text: #f8fafc; overflow-x: hidden; }
.lp-nav { position: fixed; inset: 0 0 auto 0; z-index: 50; transition: background 0.2s, box-shadow 0.2s; }
.lp-nav a { color: rgba(255, 255, 255, 0.85); }
.lp-nav a:hover { color: #fff; }
.lp-nav .theme-btn, .lp-nav .login-btn { color: #fff; border: 0; }
.lp-nav .theme-btn:hover, .lp-nav .login-btn:hover { background: rgba(255, 255, 255, 0.12); }
.lp-nav.scrolled { background: color-mix(in srgb, var(--bs-body-bg) 88%, transparent); backdrop-filter: blur(12px); box-shadow: 0 1px 0 var(--bs-border-color); }
.lp-nav.scrolled a, .lp-nav.scrolled .theme-btn, .lp-nav.scrolled .login-btn { color: var(--bs-body-color); }
.lp-nav.scrolled .theme-btn:hover, .lp-nav.scrolled .login-btn:hover { background: var(--app-muted-bg); }

.cta-btn { background: linear-gradient(135deg, #2dd4bf, #22d3ee); color: #042f2e; font-weight: 600; border: 0; box-shadow: 0 8px 24px -8px rgba(45, 212, 191, 0.7); }
.cta-btn:hover { color: #042f2e; filter: brightness(1.08); transform: translateY(-1px); }
.ghost-btn { color: #fff; border: 1px solid rgba(255, 255, 255, 0.35); background: rgba(255, 255, 255, 0.06); }
.ghost-btn:hover { color: #fff; background: rgba(255, 255, 255, 0.14); }

.hero { position: relative; background: radial-gradient(ellipse at top, #134e4a 0%, #0b1324 55%, #070c18 100%); color: var(--hero-text); padding: 9rem 0 5rem; overflow: hidden; }
.hero-inner { z-index: 2; }
.grid-bg { position: absolute; inset: 0; background-image: linear-gradient(rgba(255,255,255,.04) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,.04) 1px, transparent 1px); background-size: 48px 48px; mask-image: radial-gradient(ellipse at center, #000 30%, transparent 75%); }
.blob { position: absolute; border-radius: 50%; filter: blur(80px); opacity: 0.55; animation: drift 14s ease-in-out infinite alternate; }
.b1 { width: 28rem; height: 28rem; background: #14b8a6; top: -8rem; left: -6rem; }
.b2 { width: 24rem; height: 24rem; background: #6366f1; bottom: -10rem; right: -6rem; animation-delay: -5s; }
@keyframes drift { to { transform: translate(3rem, 2rem) scale(1.1); } }
.pill { display: inline-flex; align-items: center; gap: 0.45rem; padding: 0.4rem 0.9rem; border-radius: 999px; background: rgba(255, 255, 255, 0.08); border: 1px solid rgba(255, 255, 255, 0.15); font-size: 0.85rem; color: #ccfbf1; }
.hero h1 { color: #fff; letter-spacing: -0.02em; }
.grad-text { background: linear-gradient(90deg, #5eead4, #67e8f9, #a5b4fc); -webkit-background-clip: text; background-clip: text; color: transparent; }
.hero-lead { color: #cbd5e1; max-width: 40rem; }
.trust { display: inline-grid; grid-template-columns: repeat(4, auto); gap: 0; border: 1px solid rgba(255, 255, 255, 0.12); border-radius: 1rem; background: rgba(255, 255, 255, 0.04); backdrop-filter: blur(6px); }
.trust-item { padding: 1rem 1.75rem; }
.trust-item + .trust-item { border-left: 1px solid rgba(255, 255, 255, 0.12); }
.trust-item .fw-num { color: #fff; }
.trust-item .small { color: #94a3b8; }
@media (max-width: 767px) { .trust { grid-template-columns: repeat(2, auto); } .trust-item:nth-child(3) { border-left: 0; } .trust-item:nth-child(n + 3) { border-top: 1px solid rgba(255, 255, 255, 0.12); } .hero { padding-top: 7.5rem; } }
.float-row { display: grid; grid-template-columns: repeat(4, 1fr); gap: 1rem; margin-top: 3.5rem; }
.float-chip { display: flex; align-items: center; gap: 0.75rem; padding: 0.9rem 1rem; border-radius: 0.9rem; background: rgba(255, 255, 255, 0.06); border: 1px solid rgba(255, 255, 255, 0.12); color: #fff; backdrop-filter: blur(8px); animation: bob 5s ease-in-out infinite; }
@keyframes bob { 50% { transform: translateY(-6px); } }

.eyebrow { color: var(--app-accent); font-weight: 700; font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.12em; margin-bottom: 0.5rem; }
.dept-card { display: flex; gap: 1rem; padding: 1.25rem; color: inherit; transition: transform 0.2s, box-shadow 0.2s, border-color 0.2s; }
.dept-card:hover { transform: translateY(-3px); box-shadow: var(--app-shadow-lg); border-color: var(--tone); }
.dept-icon { width: 3rem; height: 3rem; flex-shrink: 0; border-radius: 0.85rem; display: inline-flex; align-items: center; justify-content: center; font-size: 1.35rem; color: var(--tone); background: color-mix(in srgb, var(--tone) 15%, transparent); }
.count { font-size: 0.75rem; font-weight: 600; color: var(--tone); background: color-mix(in srgb, var(--tone) 12%, transparent); padding: 0.15rem 0.55rem; border-radius: 999px; }

.bg-band { background: var(--app-muted-bg); }
.step { position: relative; padding: 2rem 1.5rem 1.5rem; border-radius: 1rem; background: var(--app-card); border: 1px solid var(--bs-border-color); height: 100%; }
.step-num { position: absolute; top: -1rem; left: 1.5rem; width: 2rem; height: 2rem; border-radius: 50%; background: var(--app-hero); color: #fff; font-weight: 700; display: flex; align-items: center; justify-content: center; box-shadow: 0 6px 16px -6px var(--app-accent); }
.step-icon { font-size: 2rem; color: var(--app-accent); }

.role-card { border-top: 4px solid var(--tone); transition: transform 0.2s; }
.role-card:hover { transform: translateY(-3px); }
.role-icon { width: 3.25rem; height: 3.25rem; border-radius: 0.9rem; display: inline-flex; align-items: center; justify-content: center; font-size: 1.5rem; color: var(--tone); background: color-mix(in srgb, var(--tone) 15%, transparent); }
.tick { color: var(--tone); margin-top: 0.15rem; }

.cta-band { position: relative; overflow: hidden; text-align: center; padding: 3.5rem 1.5rem; border-radius: 1.5rem; background: linear-gradient(135deg, #0f766e, #155e75 60%, #3730a3); color: #fff; }
.cta-band h2 { color: #fff; }
.b3 { width: 22rem; height: 22rem; background: #2dd4bf; top: -10rem; right: -5rem; opacity: 0.35; }
@media (prefers-reduced-motion: reduce) { .blob, .float-chip { animation: none; } }
</style>
