<template>
  <div>
    <site-nav></site-nav>

    <section class="hero">
      <div class="container hero-grid">
        <div class="hero-text">
          <h1 class="anim-up" style="--i: 0">Book a specialist for this week. Pay after your visit.</h1>
          <p class="lead anim-up" style="--i: 1">Pick a doctor, choose a morning or evening slot in the next 7 days, and pay the fee only once you have been seen.</p>
          <router-link to="/register" class="btn btn-primary btn-lg anim-up" style="--i: 2">Book a visit</router-link>
        </div>
        <div class="anim-up" style="--i: 2"><hero-booking :doctors="doctors"></hero-booking></div>
      </div>
    </section>

    <section id="departments" class="lp-section">
      <div class="container">
        <div class="section-head" v-reveal>
          <h2 class="lp-h2">Departments and doctors</h2>
          <p class="text-2 mb-0">Each doctor's experience, fee and next free slot, straight from the booking system.</p>
        </div>
        <div v-if="groups.length" class="dept-grid">
          <div v-for="(g, i) in groups" :key="g.name" class="panel dept-card" v-reveal="(i % 2) * 80">
            <div class="dept-card-head">
              <span class="feature-ico"><i class="bi" :class="deptIcon(g.name)"></i></span>
              <div class="min-w-0"><h3>{{ g.name }}</h3><p>{{ SHORT[g.name] || 'Consultation and follow-up care.' }}</p></div>
            </div>
            <router-link v-for="d in g.doctors" :key="d.id" to="/register" class="doc-row">
              <user-avatar :name="d.full_name" size="2.5rem"></user-avatar>
              <div class="min-w-0 flex-grow-1">
                <div class="doc-name">Dr. {{ d.full_name }}</div>
                <div class="doc-meta">{{ d.specialization }} · {{ d.experience_years }} {{ d.experience_years === 1 ? 'year' : 'years' }} experience</div>
              </div>
              <div class="doc-side">
                <div class="doc-fee">{{ inr(d.consultation_fee) }}</div>
                <div class="doc-next" :class="{ none: !d.next_slot }">{{ d.next_slot ? 'Next: ' + relativeDay(d.next_slot.date) + ', ' + d.next_slot.label.toLowerCase() : 'No free slots this week' }}</div>
              </div>
            </router-link>
          </div>
        </div>
        <div v-else class="small text-secondary py-4">Departments and doctors appear here once the server is running.</div>
      </div>
    </section>

    <section id="how-it-works" class="lp-section pt-0">
      <div class="container">
        <div class="section-head" v-reveal><h2 class="lp-h2">How it works</h2></div>
        <ol class="steps">
          <li v-for="(st, i) in STEPS" :key="st.title" class="step" v-reveal="i * 80">
            <span class="step-num">{{ i + 1 }}</span>
            <h3>{{ st.title }}</h3>
            <p>{{ st.text }}</p>
          </li>
        </ol>
      </div>
    </section>

    <section id="features" class="lp-section pt-0">
      <div class="container">
        <div class="section-head" v-reveal><h2 class="lp-h2">Made for patients</h2></div>
        <div class="feature-grid">
          <div v-for="(f, i) in FEATURES" :key="f.title" class="feature" v-reveal="i * 80">
            <span class="feature-ico"><i class="bi" :class="f.icon"></i></span>
            <div><h3>{{ f.title }}</h3><p>{{ f.text }}</p></div>
          </div>
        </div>
      </div>
    </section>

    <section id="questions" class="lp-section pt-0">
      <div class="container">
        <div class="faq-wrap">
          <h2 class="lp-h2" v-reveal>Common questions</h2>
          <div class="faq">
            <details v-for="q in FAQ" :key="q.q" class="faq-item">
              <summary>{{ q.q }}<i class="bi bi-chevron-down" aria-hidden="true"></i></summary>
              <p>{{ q.a }}</p>
            </details>
          </div>
        </div>
      </div>
    </section>

    <section class="closing">
      <div class="container text-center" v-reveal>
        <h2 class="lp-h2 mb-3">Your next appointment is<br />a few clicks away.</h2>
        <p class="text-2 mb-4">Free to sign up. No queues, no phone calls.</p>
        <div class="d-flex flex-wrap gap-2 justify-content-center">
          <router-link to="/register" class="btn btn-primary btn-lg">Get started <i class="bi bi-arrow-right"></i></router-link>
          <router-link to="/login" class="btn btn-text btn-lg">Log in</router-link>
        </div>
      </div>
    </section>

    <site-footer></site-footer>
  </div>
</template>

<script>
import { computed, onMounted, ref } from 'vue'
import HeroBooking from '../../components/landing/HeroBooking.vue'
import SiteFooter from '../../components/landing/SiteFooter.vue'
import SiteNav from '../../components/landing/SiteNav.vue'
import UserAvatar from '../../components/UserAvatar.vue'
import { api } from '../../lib/api.js'
import { deptIcon, inr, relativeDay } from '../../lib/format.js'

const FEATURES = [
  { icon: 'bi-calendar2-check', title: 'Easy booking', text: 'See every open slot for the next 7 days and book in a few taps. Plans changed? Reschedule or cancel from your appointments.' },
  { icon: 'bi-bell', title: 'Visit reminders', text: 'On the day of your visit you get a reminder in your notifications, and by email if your profile has one.' },
  { icon: 'bi-journal-medical', title: 'Treatment history', text: 'Every diagnosis, prescription and doctor\'s note in one timeline, which you can download as a CSV file.' },
]
const STEPS = [
  { title: 'Create a free account', text: 'All you need is your name, a username and a password. Age, phone and email are optional.' },
  { title: 'Pick a doctor and a slot', text: 'Choose a morning slot (8:00 AM - 12:00 PM) or an evening slot (4:00 PM - 9:00 PM) in the next 7 days.' },
  { title: 'Visit, then pay', text: 'After the visit, pay the fee online by card or UPI. Your diagnosis and prescription are saved to your history.' },
]
// Answers describe only what the app does today.
const FAQ = [
  { q: 'When and how do I pay?', a: "You pay after your visit, once the doctor has marked it complete. Pay the consultation fee by card or UPI from your appointments page. Each doctor's fee is shown before you book." },
  { q: 'Can I reschedule or cancel?', a: 'Yes. While a visit is still booked, you can move it to another open slot or cancel it from your appointments page. The old slot then opens up for other patients.' },
  { q: 'Will I get a reminder?', a: 'Yes. On the day of your visit, MediCare sends a reminder to your notifications, and by email if you added an email address to your profile.' },
  { q: 'Who can see my medical records?', a: 'You, the doctors you have booked with, and the hospital admins. A doctor cannot open the records of patients who have not booked with them.' },
]
const SHORT = {
  Cardiology: 'Heart and blood vessel care, from checkups to procedures.',
  Neurology: 'Brain, spine and nerve conditions, including epilepsy.',
  Oncology: 'Cancer diagnosis, treatment plans and follow-up care.',
  Orthopedics: 'Bones, joints and sports injuries, surgery to rehab.',
  Pediatrics: 'Healthcare for infants, children and teenagers.',
}

export default {
  components: { HeroBooking, SiteFooter, SiteNav, UserAvatar },
  setup() {
    const doctors = ref([])
    onMounted(async () => {
      try { doctors.value = await api.get('/api/public/doctors') } catch { /* the page still works without the API */ }
    })
    // doctors grouped by department, departments in name order
    const groups = computed(() => {
      const map = {}
      for (const d of doctors.value) (map[d.department || 'Other'] ||= []).push(d)
      return Object.keys(map).sort().map((name) => ({ name, doctors: map[name] }))
    })
    return { doctors, groups, STEPS, FAQ, SHORT, deptIcon, inr, relativeDay, FEATURES }
  },
}
</script>
