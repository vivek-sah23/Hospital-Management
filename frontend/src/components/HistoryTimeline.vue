<template>
  <EmptyState v-if="!items.length" icon="bi-clock-history" title="No visits yet" text="Completed and past visits will appear here." />
  <ol v-else class="timeline list-unstyled mb-0">
    <li v-for="a in items" :key="a.id" class="tl-item">
      <span class="tl-dot" :class="a.status" />
      <div class="app-card p-3">
        <div class="d-flex flex-wrap justify-content-between gap-2 mb-1">
          <div>
            <div class="fw-semibold text-body-emphasis">{{ a.treatment?.diagnosis ?? a.reason ?? 'Consultation' }}</div>
            <div class="small text-secondary">{{ fmtDate(a.date) }} · {{ a.slot_label ?? fmtTime(a.time) }} · {{ a.doctor.full_name }} <span v-if="a.department">({{ a.department }})</span></div>
          </div>
          <div class="d-flex align-items-start gap-2"><StatusBadge :status="a.status" /><button class="btn btn-sm btn-ghost" @click="$emit('open', a)">Details <i class="bi bi-chevron-right" /></button></div>
        </div>
        <div v-if="a.treatment?.prescription" class="small mt-2"><i class="bi bi-capsule me-1 text-accent" />{{ a.treatment.prescription }}</div>
      </div>
    </li>
  </ol>
</template>

<script setup>
import { fmtDate, fmtTime } from '@/lib/format'
import EmptyState from './EmptyState.vue'
import StatusBadge from './StatusBadge.vue'
defineProps({ items: { type: Array, default: () => [] } })
defineEmits(['open'])
</script>

<style scoped>
.timeline { position: relative; padding-left: 1.5rem; }
.timeline::before { content: ''; position: absolute; left: 0.4rem; top: 0.5rem; bottom: 0.5rem; width: 2px; background: var(--bs-border-color); }
.tl-item { position: relative; margin-bottom: 0.85rem; }
.tl-dot { position: absolute; left: -1.5rem; top: 1.1rem; width: 0.85rem; height: 0.85rem; border-radius: 50%; background: var(--bs-secondary-color); border: 3px solid var(--bs-body-bg); }
.tl-dot.completed { background: var(--stat-green); }
.tl-dot.booked { background: var(--stat-blue); }
.tl-dot.cancelled { background: var(--bs-danger); }
</style>
