<template>
  <div class="hb panel" aria-label="Booking preview">
    <div v-if="!doctor" class="hb-empty small text-secondary">Open slots appear here once the server is running.</div>

    <template v-else-if="!confirmed">
      <div class="hb-head">
        <user-avatar :name="doctor.full_name" size="2.75rem"></user-avatar>
        <div class="min-w-0">
          <div class="hb-name">Dr. {{ doctor.full_name }}</div>
          <div class="hb-sub">{{ doctor.specialization }} · {{ inr(doctor.consultation_fee) }}</div>
        </div>
        <span class="badge-dot ms-auto" :class="openCount ? 'tone-green' : 'tone-gray'">{{ openCount }} open {{ openCount === 1 ? 'slot' : 'slots' }}</span>
      </div>

      <!-- wide screens: five days side by side -->
      <div class="hb-grid">
        <div></div>
        <div v-for="d in days" :key="d.date" class="hb-day"><b>{{ d.weekday }}</b><span>{{ dayNum(d.date) }}</span></div>
        <template v-for="b in BLOCKS" :key="b.key">
          <div class="hb-label"><i class="bi" :class="b.icon"></i>{{ b.label }}</div>
          <button v-for="d in days" :key="d.date + b.key" type="button" class="hb-slot" :class="[d[b.key], { selected: isPicked(d, b) }]"
            :disabled="d[b.key] !== 'available'" :aria-pressed="isPicked(d, b) ? 'true' : 'false'"
            :aria-label="d.weekday + ' ' + dayNum(d.date) + ', ' + b.label + ': ' + statusText(d, b)" @click="pick(d, b)">{{ statusText(d, b) }}</button>
        </template>
      </div>

      <!-- phones: one day at a time, full-width slots -->
      <div class="hb-phone">
        <div class="hb-tabs" role="tablist" aria-label="Day">
          <button v-for="(d, i) in days" :key="d.date" type="button" role="tab" class="hb-tab" :class="{ active: dayIdx === i }" :aria-selected="dayIdx === i ? 'true' : 'false'" @click="dayIdx = i">
            <b>{{ d.weekday }}</b><span>{{ dayNum(d.date) }}</span>
          </button>
        </div>
        <div class="d-grid gap-2">
          <button v-for="b in BLOCKS" :key="b.key" type="button" class="hb-row" :class="[days[dayIdx][b.key], { selected: isPicked(days[dayIdx], b) }]"
            :disabled="days[dayIdx][b.key] !== 'available'" :aria-pressed="isPicked(days[dayIdx], b) ? 'true' : 'false'" @click="pick(days[dayIdx], b)">
            <i class="bi" :class="b.icon"></i>
            <span class="text-start"><b>{{ b.label }}</b><span class="d-block">{{ b.range }}</span></span>
            <span class="ms-auto">{{ statusText(days[dayIdx], b) }}</span>
          </button>
        </div>
      </div>

      <div class="hb-foot">
        <span class="small text-secondary">{{ picked ? fmtDay(picked.date) + ' · ' + picked.label + ', ' + picked.range : 'Pick an open slot.' }}</span>
        <button type="button" class="btn btn-outline-primary btn-sm" :disabled="!picked" @click="confirmed = true">Confirm booking</button>
      </div>
    </template>

    <div v-else class="hb-done">
      <svg class="hb-check" viewBox="0 0 52 52" aria-hidden="true"><circle cx="26" cy="26" r="24" /><path d="M15 27l7 7 15-16" /></svg>
      <h3 class="hb-done-title">Booking confirmed</h3>
      <dl class="hb-done-list">
        <div class="kv"><dt>Doctor</dt><dd>Dr. {{ doctor.full_name }}</dd></div>
        <div class="kv"><dt>When</dt><dd>{{ fmtDay(picked.date) }} · {{ picked.label }}, {{ picked.range }}</dd></div>
        <div class="kv"><dt>Payment</dt><dd>{{ inr(doctor.consultation_fee) }}, after your visit</dd></div>
      </dl>
      <p class="small text-secondary mb-2">This is a preview. Create a free account to book a real visit.</p>
      <div class="d-flex flex-wrap justify-content-center gap-1">
        <router-link to="/register" class="btn btn-text btn-sm">Create an account</router-link>
        <button type="button" class="btn btn-ghost btn-sm" @click="reset">Pick another time</button>
      </div>
    </div>
  </div>
</template>

<script>
import { computed, ref } from 'vue'
import UserAvatar from '../UserAvatar.vue'
import { fmtDay, inr, parseDate } from '../../lib/format.js'

const BLOCKS = [
  { key: 'morning', label: 'Morning', range: '8:00 AM - 12:00 PM', icon: 'bi-sunrise' },
  { key: 'evening', label: 'Evening', range: '4:00 PM - 9:00 PM', icon: 'bi-moon-stars' },
]

// Hero preview: a real doctor's open slots, from pick to "Booking confirmed". Nothing is booked.
export default {
  name: 'HeroBooking',
  components: { UserAvatar },
  props: { doctors: { type: Array, default: () => [] } },
  setup(props) {
    const doctor = computed(() => [...props.doctors].sort((a, b) => b.free_slots - a.free_slots)[0] || null)
    const days = computed(() => (doctor.value ? doctor.value.week.slice(0, 5) : []))
    // count only the slots on screen, so the badge always matches what you see
    const openCount = computed(() => days.value.reduce((n, d) => n + (d.morning === 'available') + (d.evening === 'available'), 0))
    const picked = ref(null)
    const confirmed = ref(false)
    const firstOpenDay = computed(() => Math.max(0, days.value.findIndex((d) => d.morning === 'available' || d.evening === 'available')))
    const dayIdx = ref(null)
    const isPicked = (d, b) => !!picked.value && picked.value.date === d.date && picked.value.key === b.key
    const statusText = (d, b) => (isPicked(d, b) ? 'Selected' : { available: 'Open', booked: 'Booked' }[d[b.key]] || 'Closed')
    const pick = (d, b) => { picked.value = { date: d.date, key: b.key, label: b.label, range: b.range } }
    const reset = () => { picked.value = null; confirmed.value = false }
    const dayNum = (iso) => parseDate(iso).getDate()
    return {
      BLOCKS, doctor, days, openCount, picked, confirmed, isPicked, statusText, pick, reset, dayNum, fmtDay, inr,
      dayIdx: computed({ get: () => (dayIdx.value ?? firstOpenDay.value), set: (v) => { dayIdx.value = v } }),
    }
  },
}
</script>
