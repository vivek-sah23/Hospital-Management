<template>
  <div>
    <PageHeader title="Find a doctor" text="Search by name or specialization, or filter by department and the day you are free." />
    <div class="app-card p-3 mb-4">
      <div class="row g-2">
        <div class="col-md-5"><div class="position-relative"><i class="bi bi-search search-ic" /><input v-model="q" class="form-control ps-5" placeholder="e.g. cardiologist or Dr. Priya" aria-label="Search doctors" /></div></div>
        <div class="col-6 col-md-4"><select v-model="dep" class="form-select" aria-label="Department"><option value="">All departments</option><option v-for="d in deps ?? []" :key="d.id" :value="d.id">{{ d.name }}</option></select></div>
        <div class="col-6 col-md-3"><select v-model="day" class="form-select" aria-label="Available on"><option value="">Any day</option><option v-for="d in days" :key="d" :value="d">{{ relativeDay(d) }}</option></select></div>
      </div>
    </div>
    <div class="d-flex justify-content-between align-items-center mb-3">
      <span class="small text-secondary"><span class="fw-num fw-semibold">{{ data?.length ?? 0 }}</span> doctors found</span>
      <button v-if="q || dep || day" class="btn btn-sm btn-ghost" @click="q = ''; dep = ''; day = ''"><i class="bi bi-x" />Clear filters</button>
    </div>
    <div v-if="loading && !data" class="row g-3"><div v-for="i in 6" :key="i" class="col-md-6 col-xl-4"><SkeletonBlock height="11rem" /></div></div>
    <EmptyState v-else-if="!data?.length" icon="bi-person-x" title="No doctors match" text="Try another specialization or pick a different day." />
    <div v-else class="row g-3"><div v-for="d in data" :key="d.id" class="col-md-6 col-xl-4"><DoctorCard :doctor="d" /></div></div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import DoctorCard from '@/components/DoctorCard.vue'
import EmptyState from '@/components/EmptyState.vue'
import PageHeader from '@/components/PageHeader.vue'
import SkeletonBlock from '@/components/SkeletonBlock.vue'
import { qs } from '@/lib/api'
import { isoDate, relativeDay } from '@/lib/format'
import { debounced, useFetch } from '@/lib/useFetch'

const q = ref(''); const dep = ref(''); const day = ref('')
const dq = debounced(() => q.value)
const days = Array.from({ length: 7 }, (_, i) => { const d = new Date(); d.setDate(d.getDate() + i); return isoDate(d) })
const { data: deps } = useFetch('/api/departments')
const { data, loading } = useFetch(() => `/api/doctors${qs({ q: dq.value, department_id: dep.value, available_on: day.value })}`)
</script>

<style scoped>
.search-ic { position: absolute; left: 1rem; top: 50%; transform: translateY(-50%); color: var(--bs-secondary-color); }
</style>
