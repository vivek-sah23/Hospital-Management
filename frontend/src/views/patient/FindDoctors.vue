<template>
  <div>
    <page-header title="Find a doctor" text="Search by name or specialization, or filter by department and the day you are free."></page-header>
    <section class="panel">
      <div class="toolbar">
        <div class="input-icon"><i class="bi bi-search"></i><input v-model="q" class="form-control" placeholder="Name or specialization" aria-label="Search doctors" /></div>
        <select v-model="dep" class="form-select" style="width: auto" aria-label="Department"><option value="">All departments</option><option v-for="d in deps || []" :key="d.id" :value="d.id">{{ d.name }}</option></select>
        <select v-model="day" class="form-select" style="width: auto" aria-label="Available on"><option value="">Any day</option><option v-for="d in days" :key="d" :value="d">{{ relativeDay(d) }}</option></select>
        <button v-if="q || dep || day" class="btn btn-ghost btn-sm" @click="clear"><i class="bi bi-x"></i>Clear</button>
        <span class="ms-auto small text-secondary"><span class="num fw-semibold text-strong">{{ data ? data.length : 0 }}</span> found</span>
      </div>
      <div :style="{ visibility: loading && data ? 'visible' : 'hidden' }" class="loading-bar"></div>
      <div v-if="loading && !data" class="p-3"><skeleton height="3.25rem" :rows="5"></skeleton></div>
      <empty-state v-else-if="!data || !data.length" icon="bi-person-x" title="No doctors match" text="Try another specialization or pick a different day."></empty-state>
      <div v-else><doctor-card v-for="d in data" :key="d.id" :doctor="d"></doctor-card></div>
    </section>
  </div>
</template>

<script>
import { ref } from 'vue'
import DoctorCard from '../../components/DoctorCard.vue'
import EmptyState from '../../components/EmptyState.vue'
import PageHeader from '../../components/PageHeader.vue'
import Skeleton from '../../components/SkeletonBlock.vue'
import { qs } from '../../lib/api.js'
import { isoDate, relativeDay } from '../../lib/format.js'
import { debounced, useFetch } from '../../lib/useFetch.js'

export default {
  components: { DoctorCard, EmptyState, PageHeader, Skeleton },
  setup() {
    const q = ref(''); const dep = ref(''); const day = ref('')
    const dq = debounced(() => q.value.trim())
    const days = Array.from({ length: 7 }, (_, i) => { const d = new Date(); d.setDate(d.getDate() + i); return isoDate(d) })
    const { data: deps } = useFetch('/api/departments')
    const { data, loading } = useFetch(() => '/api/doctors' + qs({ q: dq.value, department_id: dep.value, available_on: day.value }))
    const clear = () => { q.value = ''; dep.value = ''; day.value = '' }
    return { q, dep, day, days, deps, data, loading, clear, relativeDay }
  },
}
</script>
