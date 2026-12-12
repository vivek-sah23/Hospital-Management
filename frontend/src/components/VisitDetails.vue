<template>
  <div class="d-grid gap-3">
    <div class="d-grid gap-2" style="grid-template-columns: repeat(auto-fit, minmax(9rem, 1fr))">
      <div class="info"><div class="lbl">Date</div><div class="val">{{ fmtDate(apt.date) }}</div></div>
      <div class="info"><div class="lbl">Time</div><div class="val">{{ apt.slot_label ?? fmtTime(apt.time) }}</div></div>
      <div class="info"><div class="lbl">Doctor</div><div class="val">{{ apt.doctor.full_name }}</div></div>
      <div class="info"><div class="lbl">Department</div><div class="val">{{ apt.department ?? '—' }}</div></div>
    </div>
    <div v-if="apt.reason"><div class="lbl mb-1">Reason for visit</div><div>{{ apt.reason }}</div></div>
    <template v-if="apt.treatment">
      <div class="note"><div class="lbl mb-1"><i class="bi bi-clipboard2-pulse me-1" />Diagnosis</div><div class="text-body-emphasis">{{ apt.treatment.diagnosis }}</div></div>
      <div v-if="apt.treatment.prescription" class="note"><div class="lbl mb-1"><i class="bi bi-capsule me-1" />Prescription</div><div class="pre">{{ apt.treatment.prescription }}</div></div>
      <div v-if="apt.treatment.notes" class="note"><div class="lbl mb-1"><i class="bi bi-journal-text me-1" />Doctor's notes</div><div class="pre">{{ apt.treatment.notes }}</div></div>
      <div v-if="apt.treatment.next_visit" class="small"><i class="bi bi-calendar-event me-1 text-accent" />Next visit suggested on <b>{{ fmtDate(apt.treatment.next_visit) }}</b></div>
    </template>
    <div v-else-if="apt.status === 'completed'" class="small text-secondary">No treatment notes were recorded.</div>
    <div v-if="apt.payment" class="small text-success-emphasis"><i class="bi bi-receipt me-1" />Paid {{ inr(apt.payment.amount) }} by {{ apt.payment.method.toUpperCase() }} · Ref {{ apt.payment.reference }}</div>
  </div>
</template>

<script setup>
import { fmtDate, fmtTime, inr } from '@/lib/format'
defineProps({ apt: { type: Object, required: true } })
</script>

<style scoped>
.info { background: var(--app-muted-bg); border-radius: 0.6rem; padding: 0.6rem 0.75rem; }
.lbl { font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.05em; font-weight: 600; color: var(--bs-secondary-color); }
.val { font-weight: 600; color: var(--bs-emphasis-color); }
.note { border-left: 3px solid var(--app-accent); padding-left: 0.8rem; }
.pre { white-space: pre-line; }
</style>
