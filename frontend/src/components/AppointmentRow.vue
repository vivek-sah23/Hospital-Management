<template>
  <div class="apt-row">
    <div class="date-tile" :class="{ today: isToday(apt.date) }">
      <span class="small text-uppercase">{{ fmtDate(apt.date, { month: 'short' }) }}</span>
      <span class="fs-5 fw-bold fw-num lh-1">{{ fmtDate(apt.date, { day: 'numeric' }) }}</span>
    </div>
    <div class="flex-grow-1 min-w-0">
      <div class="d-flex flex-wrap align-items-center gap-2">
        <span class="fw-semibold text-body-emphasis text-truncate">{{ showDoctor ? apt.doctor.full_name : apt.patient.full_name }}</span>
        <StatusBadge :status="apt.status" />
        <span v-if="apt.payment" class="badge-status text-success-emphasis bg-success-subtle"><i class="bi bi-check2" />Paid</span>
      </div>
      <div class="small text-secondary text-truncate">
        <i class="bi bi-clock me-1" />{{ relativeDay(apt.date) }} · {{ apt.slot_label ?? fmtTime(apt.time) }} {{ apt.slot_range ? `(${apt.slot_range})` : '' }}
        <span v-if="showDoctor"> · {{ apt.doctor.specialization }}</span>
        <span v-else-if="apt.patient.age"> · {{ apt.patient.age }} yrs</span>
      </div>
      <div v-if="apt.reason" class="small text-secondary text-truncate"><i class="bi bi-chat-left-text me-1" />{{ apt.reason }}</div>
    </div>
    <div class="d-flex flex-wrap gap-2 justify-content-end actions"><slot /></div>
  </div>
</template>

<script setup>
import { fmtDate, fmtTime, isToday, relativeDay } from '@/lib/format'
import StatusBadge from './StatusBadge.vue'
defineProps({ apt: { type: Object, required: true }, showDoctor: Boolean })
</script>

<style scoped>
.apt-row { display: flex; min-width: 0; align-items: center; gap: 0.9rem; padding: 0.85rem 0; border-bottom: 1px solid var(--bs-border-color); }
.apt-row:last-child { border-bottom: 0; }
.date-tile { width: 3.2rem; height: 3.4rem; border-radius: 0.7rem; background: var(--app-muted-bg); display: flex; flex-direction: column; align-items: center; justify-content: center; flex-shrink: 0; color: var(--bs-emphasis-color); }
.date-tile .small { font-size: 0.65rem; font-weight: 700; letter-spacing: 0.05em; color: var(--bs-secondary-color); }
.date-tile.today { background: var(--app-accent); color: var(--bs-body-bg); }
.date-tile.today .small { color: inherit; opacity: 0.85; }
.actions { flex-shrink: 0; flex-wrap: nowrap !important; }
@media (max-width: 575px) { .apt-row { flex-wrap: wrap; } .actions { flex-wrap: wrap !important; width: 100%; justify-content: flex-start !important; padding-left: 4.1rem; } }
</style>
