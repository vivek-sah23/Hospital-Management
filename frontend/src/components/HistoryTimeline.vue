<template>
  <empty-state v-if="!items.length" icon="bi-clock-history" title="No visits yet" text="Completed and past visits will appear here."></empty-state>
  <ol v-else class="timeline">
    <li v-for="a in items" :key="a.id" class="tl-item">
      <span class="tl-dot" :class="a.status"></span>
      <div class="d-flex flex-wrap justify-content-between gap-2">
        <div class="min-w-0">
          <div class="fw-semibold text-strong">{{ (a.treatment && a.treatment.diagnosis) || a.reason || 'Consultation' }}</div>
          <div class="small text-secondary">{{ fmtDate(a.date) }} · {{ a.slot_label || fmtTime(a.time) }} · {{ a.doctor.full_name }}<span v-if="a.department"> ({{ a.department }})</span></div>
          <div v-if="a.treatment && a.treatment.prescription" class="small text-2 mt-1"><i class="bi bi-capsule me-1 text-accent"></i>{{ a.treatment.prescription }}</div>
        </div>
        <div class="d-flex align-items-start gap-2"><status-badge :status="a.status"></status-badge><button class="btn btn-sm btn-ghost" @click="$emit('open', a)">View</button></div>
      </div>
    </li>
  </ol>
</template>

<script>
import { fmtDate, fmtTime } from '../lib/format.js'
import EmptyState from './EmptyState.vue'
import StatusBadge from './StatusBadge.vue'

export default {
  components: { EmptyState, StatusBadge },
  props: { items: { type: Array, default: () => [] } },
  emits: ['open'],
  setup() { return { fmtDate, fmtTime } },
}
</script>
