<template>
  <div>
    <dl class="mb-3">
      <div class="kv"><dt>Status</dt><dd><status-badge :status="apt.status"></status-badge></dd></div>
      <div class="kv"><dt>Date</dt><dd>{{ fmtDate(apt.date, { weekday: 'short', day: 'numeric', month: 'short', year: 'numeric' }) }}</dd></div>
      <div class="kv"><dt>Time</dt><dd>{{ apt.slot_label || fmtTime(apt.time) }}<span v-if="apt.slot_range" class="text-secondary fw-normal"> · {{ apt.slot_range }}</span></dd></div>
      <div class="kv"><dt>Doctor</dt><dd>{{ apt.doctor.full_name }}</dd></div>
      <div class="kv"><dt>Patient</dt><dd>{{ apt.patient.full_name }}</dd></div>
      <div class="kv"><dt>Department</dt><dd>{{ apt.department || '—' }}</dd></div>
      <div v-if="apt.reason" class="kv"><dt>Reason</dt><dd>{{ apt.reason }}</dd></div>
    </dl>
    <template v-if="apt.treatment">
      <div class="label-xs mb-1">Diagnosis</div>
      <p class="text-strong fw-medium">{{ apt.treatment.diagnosis }}</p>
      <template v-if="apt.treatment.prescription"><div class="label-xs mb-1">Prescription</div><p style="white-space: pre-line">{{ apt.treatment.prescription }}</p></template>
      <template v-if="apt.treatment.notes"><div class="label-xs mb-1">Doctor's notes</div><p style="white-space: pre-line">{{ apt.treatment.notes }}</p></template>
      <p v-if="apt.treatment.next_visit" class="small mb-0"><i class="bi bi-calendar-event me-1 text-accent"></i>Next visit suggested on <b>{{ fmtDate(apt.treatment.next_visit) }}</b></p>
    </template>
    <p v-else-if="apt.status === 'completed'" class="small text-secondary">No treatment notes were recorded.</p>
    <div v-if="apt.payment" class="d-flex align-items-center gap-2 small mt-3 p-2 rounded-2 tone-green"><i class="bi bi-receipt"></i>Paid {{ inr(apt.payment.amount) }} by {{ apt.payment.method.toUpperCase() }} · Ref {{ apt.payment.reference }}</div>
  </div>
</template>

<script>
import { fmtDate, fmtTime, inr } from '../lib/format.js'
import StatusBadge from './StatusBadge.vue'

export default {
  components: { StatusBadge },
  props: { apt: { type: Object, required: true } },
  setup() { return { fmtDate, fmtTime, inr } },
}
</script>
