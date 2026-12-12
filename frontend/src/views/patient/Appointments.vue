<template>
  <div>
    <PageHeader title="My appointments" text="Reschedule or cancel upcoming visits, and pay for completed ones.">
      <RouterLink to="/patient/doctors" class="btn btn-primary"><i class="bi bi-plus-lg" />Book appointment</RouterLink>
    </PageHeader>
    <div class="nav-pills-soft mb-3">
      <button v-for="t in tabs" :key="t.key" :class="{ active: tab === t.key }" @click="tab = t.key">{{ t.label }} <span class="fw-num opacity-75">{{ counts[t.key] }}</span></button>
    </div>
    <div class="app-card"><div class="app-card-body pt-2">
      <div v-if="loading && !data" class="d-grid gap-2 pt-2"><SkeletonBlock v-for="i in 4" :key="i" height="3.5rem" /></div>
      <PatientAptList v-else :items="shown" :empty-title="tab === 'upcoming' ? 'No upcoming visits' : 'Nothing here yet'" @changed="reload" />
    </div></div>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import PageHeader from '@/components/PageHeader.vue'
import PatientAptList from '@/components/PatientAptList.vue'
import SkeletonBlock from '@/components/SkeletonBlock.vue'
import { todayIso } from '@/lib/format'
import { useFetch } from '@/lib/useFetch'

const { data, loading, reload } = useFetch('/api/patient/history')
const tab = ref('upcoming')
const tabs = [{ key: 'upcoming', label: 'Upcoming' }, { key: 'completed', label: 'Completed' }, { key: 'cancelled', label: 'Cancelled' }]
const groups = computed(() => {
  const all = data.value ?? []; const t = todayIso()
  return {
    upcoming: all.filter((a) => a.status === 'booked' && a.date >= t).sort((a, b) => (a.date + a.time).localeCompare(b.date + b.time)),
    completed: all.filter((a) => a.status === 'completed' || (a.status === 'booked' && a.date < t)),
    cancelled: all.filter((a) => a.status === 'cancelled'),
  }
})
const counts = computed(() => Object.fromEntries(Object.entries(groups.value).map(([k, v]) => [k, v.length])))
const shown = computed(() => groups.value[tab.value])
</script>
