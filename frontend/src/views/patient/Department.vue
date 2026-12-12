<template>
  <div>
    <RouterLink to="/patient" class="small text-secondary"><i class="bi bi-arrow-left me-1" />Dashboard</RouterLink>
    <div v-if="loading && !data" class="mt-3"><SkeletonBlock height="8rem" /></div>
    <template v-else-if="data">
      <div class="dep-hero my-3">
        <span class="dep-ic"><i class="bi" :class="deptIcon(data.department.name)" /></span>
        <div>
          <h1 class="h3 fw-bold mb-1">{{ data.department.name }}</h1>
          <p class="text-secondary mb-0">{{ data.department.description || 'Expert consultation and follow-up care.' }}</p>
          <div class="small mt-2 fw-semibold text-accent"><span class="fw-num">{{ data.department.doctor_count }}</span> doctors available</div>
        </div>
      </div>
      <EmptyState v-if="!data.doctors.length" icon="bi-person-x" title="No doctors yet" text="Doctors in this department will appear here." />
      <div v-else class="row g-3"><div v-for="d in data.doctors" :key="d.id" class="col-md-6 col-xl-4"><DoctorCard :doctor="d" /></div></div>
    </template>
    <EmptyState v-else-if="error" icon="bi-exclamation-triangle" title="Could not load department" :text="error.message" />
  </div>
</template>

<script setup>
import { useRoute } from 'vue-router'
import DoctorCard from '@/components/DoctorCard.vue'
import EmptyState from '@/components/EmptyState.vue'
import SkeletonBlock from '@/components/SkeletonBlock.vue'
import { deptIcon } from '@/lib/format'
import { useFetch } from '@/lib/useFetch'
const route = useRoute()
const { data, loading, error } = useFetch(() => `/api/departments/${route.params.id}`)
</script>

<style scoped>
.dep-hero { display: flex; gap: 1.25rem; align-items: center; padding: 1.5rem; border-radius: 1rem; background: var(--app-accent-soft); }
.dep-ic { width: 4rem; height: 4rem; border-radius: 1rem; background: var(--app-hero); color: #fff; font-size: 1.75rem; display: inline-flex; align-items: center; justify-content: center; flex-shrink: 0; }
</style>
