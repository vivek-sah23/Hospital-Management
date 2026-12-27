<template>
  <div class="mini">
    <!-- Patient: a real doctor's open slots this week -->
    <div v-if="role === 'patient'">
      <template v-if="doctor">
        <div class="mini-head">
          <user-avatar :name="doctor.full_name" size="2.5rem"></user-avatar>
          <div class="min-w-0"><div class="mini-title">Dr. {{ doctor.full_name }}</div><div class="mini-sub">{{ doctor.specialization }} · {{ inr(doctor.consultation_fee) }}</div></div>
          <span class="badge-dot ms-auto" :class="openCount ? 'tone-green' : 'tone-gray'">{{ openCount }} open {{ openCount === 1 ? 'slot' : 'slots' }}</span>
        </div>
        <div class="mini-slots">
          <div></div>
          <div v-for="d in days" :key="d.date" class="mini-day"><b>{{ d.weekday }}</b><span>{{ dayNum(d.date) }}</span></div>
          <template v-for="key in ['morning', 'evening']" :key="key">
            <div class="mini-slot-label">{{ key === 'morning' ? 'Morning' : 'Evening' }}</div>
            <button v-for="d in days" :key="d.date + key" type="button" class="mini-slot" :class="[cls(d[key]), { picked: picked === d.date + key }]" :disabled="d[key] !== 'available'" @click="picked = d.date + key">
              {{ d[key] === 'booked' ? 'Booked' : d[key] !== 'available' ? '–' : picked === d.date + key ? 'Selected' : 'Open' }}
            </button>
          </template>
        </div>
        <div class="mini-foot">
          <span class="xsmall text-secondary">{{ picked ? 'Slot selected. Ready to book.' : 'Pick an open slot.' }}</span>
          <span class="mini-btn" :class="{ on: picked }">Confirm booking</span>
        </div>
      </template>
      <div v-else class="small text-secondary py-5 text-center">Open slots appear here once the server is running.</div>
    </div>

    <!-- Doctor: the consultation form a doctor fills in after each visit -->
    <div v-else-if="role === 'doctor'">
      <div class="mini-head">
        <span class="ico tone-accent"><i class="bi bi-clipboard2-pulse"></i></span>
        <div class="min-w-0"><div class="mini-title">Consultation record</div><div class="mini-sub">Saved to the patient's history when the visit is completed</div></div>
      </div>
      <div class="mini-kv">
        <div v-for="f in ['Diagnosis', 'Prescription', 'Notes', 'Next visit']" :key="f"><span>{{ f }}</span><b class="mini-line"></b></div>
      </div>
    </div>

    <!-- Admin: doctors per department, from the live data -->
    <div v-else>
      <div class="mini-head">
        <div class="min-w-0"><div class="mini-title">Doctors by department</div><div class="mini-sub">From the hospital's current staff list</div></div>
        <span class="badge-dot tone-accent ms-auto num">{{ totalDoctors }} doctors</span>
      </div>
      <div class="mini-chart">
        <div v-for="d in departments" :key="d.id" class="mini-col">
          <div class="mini-bar" :style="{ height: (d.doctor_count / maxCount) * 100 + '%' }" :title="d.name + ': ' + d.doctor_count"></div>
          <span class="mini-col-label">{{ d.name.slice(0, 4) }}</span>
        </div>
      </div>
      <div class="mini-job">
        <span class="ico tone-accent"><i class="bi bi-bell"></i></span>
        <div class="min-w-0 flex-grow-1"><div class="mini-title">Daily reminders</div><div class="mini-sub">Patients are reminded on the day of their visit</div></div>
      </div>
    </div>
  </div>
</template>

<script>
import { computed, ref } from 'vue'
import UserAvatar from '../UserAvatar.vue'
import { inr, parseDate } from '../../lib/format.js'

// Small previews of each role's screen for the For hospitals page, built from real data.
export default {
  name: 'RolePreview',
  components: { UserAvatar },
  props: { role: { type: String, required: true }, doctors: { type: Array, default: () => [] }, departments: { type: Array, default: () => [] } },
  setup(props) {
    const doctor = computed(() => [...props.doctors].sort((a, b) => b.free_slots - a.free_slots)[0] || null)
    const days = computed(() => (doctor.value ? doctor.value.week.slice(0, 5) : []))
    // the badge counts only the slots shown in the preview
    const openCount = computed(() => days.value.reduce((n, d) => n + (d.morning === 'available') + (d.evening === 'available'), 0))
    const picked = ref(null)
    const cls = (s) => ({ available: 'open', booked: 'booked' })[s] || 'off'
    const dayNum = (iso) => parseDate(iso).getDate()
    const totalDoctors = computed(() => props.departments.reduce((n, d) => n + d.doctor_count, 0))
    const maxCount = computed(() => Math.max(1, ...props.departments.map((d) => d.doctor_count)))
    return { doctor, days, openCount, picked, cls, dayNum, inr, totalDoctors, maxCount }
  },
}
</script>
