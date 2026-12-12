<template>
  <div class="d-grid gap-4">
    <section class="welcome">
      <div class="position-relative">
        <div class="small opacity-75">{{ greeting }}</div>
        <h1 class="h3 fw-bold text-white mb-2">{{ auth.user.name }}</h1>
        <p class="mb-3 opacity-75">{{ next ? `Your next visit is ${relativeDay(next.date).toLowerCase()} with ${next.doctor.full_name}.` : 'You have no upcoming visits. Book one in a few clicks.' }}</p>
        <div class="d-flex flex-wrap gap-2">
          <RouterLink to="/patient/doctors" class="btn btn-light fw-semibold text-dark"><i class="bi bi-search" />Find a doctor</RouterLink>
          <RouterLink to="/patient/history" class="btn btn-outline-light"><i class="bi bi-clock-history" />My history</RouterLink>
        </div>
      </div>
    </section>

    <div class="row g-3">
      <div class="col-6 col-lg-3"><StatCard label="Upcoming" :value="data?.upcoming.length ?? '–'" icon="bi-calendar2-week" tone="blue" /></div>
      <div class="col-6 col-lg-3"><StatCard label="Completed" :value="completed" icon="bi-check2-circle" tone="green" /></div>
      <div class="col-6 col-lg-3"><StatCard label="Unpaid" :value="unpaid" icon="bi-wallet2" tone="amber" hint="Pay after your visit" /></div>
      <div class="col-6 col-lg-3"><StatCard label="Departments" :value="deps?.length ?? '–'" icon="bi-hospital" tone="teal" /></div>
    </div>

    <div class="row g-4">
      <div class="col-xl-7">
        <div class="app-card h-100">
          <div class="app-card-header"><div><h2 class="app-card-title">Upcoming appointments</h2><p class="app-card-sub">Reschedule or cancel</p></div><RouterLink to="/patient/appointments" class="small fw-semibold">View all</RouterLink></div>
          <div class="app-card-body">
            <div v-if="loading && !data" class="d-grid gap-2"><SkeletonBlock v-for="i in 3" :key="i" height="3.5rem" /></div>
            <PatientAptList v-else :items="data?.upcoming ?? []" empty-title="No upcoming visits" empty-text="Pick a department or search for a doctor to book." @changed="reload">
              <template #empty><RouterLink to="/patient/doctors" class="btn btn-primary btn-sm mt-2">Book now</RouterLink></template>
            </PatientAptList>
          </div>
        </div>
      </div>
      <div class="col-xl-5">
        <div class="app-card h-100">
          <div class="app-card-header"><div><h2 class="app-card-title">Departments</h2><p class="app-card-sub">Browse specialists by area</p></div></div>
          <div class="app-card-body d-grid gap-2">
            <RouterLink v-for="(d, i) in deps ?? []" :key="d.id" :to="`/patient/departments/${d.id}`" class="dept" :style="{ '--tone': tones[i % tones.length] }">
              <span class="dept-ic"><i class="bi" :class="deptIcon(d.name)" /></span>
              <span class="flex-grow-1 min-w-0"><span class="d-block fw-semibold text-body-emphasis">{{ d.name }}</span><span class="d-block small text-secondary text-truncate">{{ d.description }}</span></span>
              <span class="small fw-semibold fw-num" :style="{ color: 'var(--tone)' }">{{ d.doctor_count }}</span><i class="bi bi-chevron-right text-secondary" />
            </RouterLink>
          </div>
        </div>
      </div>
    </div>

    <div class="app-card">
      <div class="app-card-header"><div><h2 class="app-card-title">Recent visits</h2><p class="app-card-sub">Your last completed or cancelled appointments</p></div><RouterLink to="/patient/history" class="small fw-semibold">Full history</RouterLink></div>
      <div class="app-card-body"><PatientAptList :items="data?.past ?? []" empty-icon="bi-clock-history" empty-title="No past visits yet" @changed="reload" /></div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import PatientAptList from '@/components/PatientAptList.vue'
import SkeletonBlock from '@/components/SkeletonBlock.vue'
import StatCard from '@/components/StatCard.vue'
import { deptIcon, relativeDay } from '@/lib/format'
import { auth } from '@/lib/store'
import { useFetch } from '@/lib/useFetch'

const { data, loading, reload } = useFetch('/api/patient/dashboard')
const { data: deps } = useFetch('/api/departments')
const next = computed(() => data.value?.upcoming[0])
const completed = computed(() => data.value ? data.value.past.filter((a) => a.status === 'completed').length : '–')
const unpaid = computed(() => data.value ? data.value.past.filter((a) => a.status === 'completed' && !a.payment).length : '–')
const tones = ['#f43f5e', '#8b5cf6', '#0ea5e9', '#f59e0b', '#10b981']
const greeting = computed(() => { const h = new Date().getHours(); return h < 12 ? 'Good morning,' : h < 17 ? 'Good afternoon,' : 'Good evening,' })
</script>

<style scoped>
.welcome { position: relative; overflow: hidden; border-radius: 1.1rem; padding: 1.75rem; color: #fff; background: radial-gradient(ellipse at top right, #2dd4bf55, transparent 60%), var(--app-hero); }
.welcome::after { content: ''; position: absolute; width: 16rem; height: 16rem; right: -4rem; bottom: -8rem; border-radius: 50%; background: rgba(255, 255, 255, 0.08); }
.dept { display: flex; align-items: center; gap: 0.75rem; padding: 0.65rem 0.75rem; border-radius: 0.75rem; color: inherit; transition: background 0.15s; }
.dept:hover { background: var(--app-muted-bg); }
.dept-ic { width: 2.4rem; height: 2.4rem; border-radius: 0.65rem; display: inline-flex; align-items: center; justify-content: center; color: var(--tone); background: color-mix(in srgb, var(--tone) 15%, transparent); flex-shrink: 0; }
</style>
