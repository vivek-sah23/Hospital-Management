<template>
  <div class="mini">
    <!-- Patient: 7-day slot picker -->
    <div v-if="role === 'patient'">
      <div class="mini-head">
        <span class="mini-avatar">AM</span>
        <div class="min-w-0"><div class="mini-title">Dr. Aarav Mehta</div><div class="mini-sub">Interventional Cardiologist · ₹800</div></div>
        <span class="badge-dot tone-green ms-auto">11 open slots</span>
      </div>
      <div class="mini-slots">
        <div></div>
        <div v-for="d in days" :key="d.d" class="mini-day"><b>{{ d.d }}</b><span>{{ d.n }}</span></div>
        <template v-for="row in slots" :key="row.label">
          <div class="mini-slot-label">{{ row.label }}</div>
          <button v-for="(s, i) in row.cells" :key="i" type="button" class="mini-slot" :class="[s, { picked: picked === row.label + i }]" :disabled="s !== 'open'" @click="picked = row.label + i">
            {{ s === 'booked' ? 'Booked' : s === 'off' ? '–' : picked === row.label + i ? 'Selected' : 'Open' }}
          </button>
        </template>
      </div>
      <div class="mini-foot">
        <span class="xsmall text-secondary">{{ picked ? 'Slot selected. Ready to book.' : 'Pick an open slot.' }}</span>
        <span class="mini-btn" :class="{ on: picked }">Confirm booking</span>
      </div>
    </div>

    <!-- Doctor: completed visit record -->
    <div v-else-if="role === 'doctor'">
      <div class="mini-head">
        <span class="mini-avatar tone-violet">AV</span>
        <div class="min-w-0"><div class="mini-title">Ananya Verma</div><div class="mini-sub">Today · Morning (8:00 AM - 12:00 PM)</div></div>
        <span class="badge-dot tone-green ms-auto">Completed</span>
      </div>
      <div class="mini-kv">
        <div><span>Diagnosis</span><b>Hypertension, stage 1</b></div>
        <div><span>Prescription</span><b><span class="med-tag"><i class="bi bi-capsule"></i>Amlodipine 5 mg · Daily</span><span class="med-tag"><i class="bi bi-capsule"></i>Aspirin 75 mg · Daily</span></b></div>
        <div><span>Notes</span><b>Low-salt diet, walk 30 min a day.</b></div>
        <div><span>Next visit</span><b class="num">In 4 weeks</b></div>
      </div>
    </div>

    <!-- Admin: appointments chart and scheduled jobs -->
    <div v-else>
      <div class="mini-head">
        <div class="min-w-0"><div class="mini-title">Appointments per day</div><div class="mini-sub">Last 7 days and the coming week</div></div>
        <span class="badge-dot tone-accent ms-auto num">46 total</span>
      </div>
      <div class="mini-chart">
        <div v-for="(v, i) in bars" :key="i" class="mini-bar" :class="{ up: i >= 7 }" :style="{ height: v * 18 + '%', animationDelay: i * 40 + 'ms' }"></div>
      </div>
      <div class="mini-job">
        <span class="ico tone-amber"><i class="bi bi-bell"></i></span>
        <div class="min-w-0 flex-grow-1"><div class="mini-title">Daily reminders</div><div class="mini-sub">Every day at 8:00 AM · email and Google Chat</div></div>
        <span class="badge-dot tone-green">Ran · 6 sent</span>
      </div>
    </div>
  </div>
</template>

<script>
import { ref } from 'vue'

// Small, static previews of each role's screen for the landing page.
export default {
  name: 'RolePreview',
  props: { role: { type: String, required: true } },
  setup() {
    const days = [{ d: 'Mon', n: 14 }, { d: 'Tue', n: 15 }, { d: 'Wed', n: 16 }, { d: 'Thu', n: 17 }, { d: 'Fri', n: 18 }]
    const slots = [
      { label: 'Morning', cells: ['open', 'booked', 'open', 'off', 'open'] },
      { label: 'Evening', cells: ['open', 'open', 'booked', 'open', 'open'] },
    ]
    const picked = ref('Morning2')
    const bars = [2, 3, 1, 4, 3, 5, 2, 3, 4, 2, 5, 3, 4, 2]
    return { days, slots, picked, bars }
  },
}
</script>
