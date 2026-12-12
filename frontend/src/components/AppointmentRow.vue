<template>
  <div class="apt-row">
    <div class="apt-date" :class="{ today: isToday(apt.date) }">
      <span class="m">{{ fmtDate(apt.date, { month: 'short' }) }}</span>
      <span class="d">{{ fmtDate(apt.date, { day: 'numeric' }) }}</span>
    </div>
    <div class="apt-main">
      <div class="d-flex flex-wrap align-items-center gap-2">
        <span class="fw-semibold text-strong text-truncate">{{ showDoctor ? apt.doctor.full_name : apt.patient.full_name }}</span>
        <status-badge :status="apt.status"></status-badge>
        <span v-if="apt.payment" class="badge-dot plain tone-gray"><i class="bi bi-check2"></i>Paid</span>
      </div>
      <div class="apt-meta">
        {{ relativeDay(apt.date) }} · {{ apt.slot_label || fmtTime(apt.time) }}<span v-if="apt.slot_range"> ({{ apt.slot_range }})</span>
        <span v-if="showDoctor"> · {{ apt.doctor.specialization }}</span>
        <span v-else-if="apt.patient.age"> · {{ apt.patient.age }} yrs</span>
        <span v-if="apt.reason"> · {{ apt.reason }}</span>
      </div>
    </div>
    <div class="apt-actions"><slot></slot></div>
  </div>
</template>

<script>
import { fmtDate, fmtTime, isToday, relativeDay } from '../lib/format.js'
import StatusBadge from './StatusBadge.vue'

export default {
  components: { StatusBadge },
  props: { apt: { type: Object, required: true }, showDoctor: Boolean },
  setup() { return { fmtDate, fmtTime, isToday, relativeDay } },
}
</script>
