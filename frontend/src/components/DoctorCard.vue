<template>
  <RouterLink :to="`/patient/doctors/${doctor.id}`" class="app-card doc-card p-3 d-flex flex-column gap-3 text-reset h-100">
    <div class="d-flex gap-3 align-items-center">
      <UserAvatar :name="doctor.full_name" size="3rem" />
      <div class="min-w-0">
        <div class="fw-semibold text-body-emphasis text-truncate">{{ doctor.full_name }}</div>
        <div class="small text-accent fw-medium text-truncate">{{ doctor.specialization }}</div>
      </div>
    </div>
    <div class="d-flex flex-wrap gap-2 small">
      <span class="chip"><i class="bi bi-briefcase" />{{ doctor.experience_years }} yrs</span>
      <span v-if="doctor.department" class="chip"><i class="bi" :class="deptIcon(doctor.department)" />{{ doctor.department }}</span>
      <span class="chip"><i class="bi bi-currency-rupee" />{{ doctor.consultation_fee }}</span>
    </div>
    <div class="d-flex justify-content-between align-items-center mt-auto pt-2 border-top">
      <span class="small" :class="doctor.free_slots ? 'text-success-emphasis' : 'text-secondary'">
        <i class="bi bi-circle-fill me-1" style="font-size: 0.5rem; vertical-align: 2px" />{{ doctor.free_slots ? `${doctor.free_slots} open slots this week` : 'No open slots' }}
      </span>
      <span class="small fw-semibold text-accent">Book <i class="bi bi-arrow-right" /></span>
    </div>
  </RouterLink>
</template>

<script setup>
import { deptIcon } from '@/lib/format'
import UserAvatar from './UserAvatar.vue'
defineProps({ doctor: { type: Object, required: true } })
</script>

<style scoped>
.doc-card { transition: transform 0.15s, box-shadow 0.15s, border-color 0.15s; }
.doc-card:hover { transform: translateY(-2px); box-shadow: var(--app-shadow-lg); border-color: var(--app-accent); }
.chip { display: inline-flex; align-items: center; gap: 0.3rem; padding: 0.2rem 0.55rem; border-radius: 999px; background: var(--app-muted-bg); color: var(--bs-body-color); }
</style>
