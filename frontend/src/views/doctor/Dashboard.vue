<template>
  <div class="d-grid gap-4">
    <PageHeader :title="`${greeting}, ${auth.user.name}`" :text="data ? (data.today_count ? `You have ${data.today_count} ${data.today_count === 1 ? 'patient' : 'patients'} today.` : 'No patients booked for today.') : 'Loading your day...'">
      <RouterLink to="/doctor/availability" class="btn btn-outline-secondary"><i class="bi bi-calendar-week" />Set availability</RouterLink>
    </PageHeader>
    <div class="row g-3">
      <div class="col-6 col-lg-3"><StatCard label="Today" :value="data?.today_count ?? '–'" icon="bi-sun" tone="teal" /></div>
      <div class="col-6 col-lg-3"><StatCard label="Upcoming" :value="data?.week_count ?? '–'" icon="bi-calendar2-week" tone="blue" /></div>
      <div class="col-6 col-lg-3"><StatCard label="Completed" :value="data?.completed_count ?? '–'" icon="bi-check2-circle" tone="green" /></div>
      <div class="col-6 col-lg-3"><StatCard label="My patients" :value="data?.patients.length ?? '–'" icon="bi-people" tone="amber" /></div>
    </div>
    <div class="row g-4">
      <div class="col-xl-8">
        <div class="app-card h-100">
          <div class="app-card-header"><div><h2 class="app-card-title">Upcoming appointments</h2><p class="app-card-sub">Open one to record diagnosis and prescription</p></div><RouterLink to="/doctor/appointments" class="small fw-semibold">View all</RouterLink></div>
          <div class="app-card-body">
            <div v-if="loading && !data" class="d-grid gap-2"><SkeletonBlock v-for="i in 3" :key="i" height="3.5rem" /></div>
            <EmptyState v-else-if="!data?.upcoming.length" icon="bi-calendar-check" title="No upcoming appointments" text="Open more slots so patients can book you." />
            <AppointmentRow v-for="a in data?.upcoming.slice(0, 8) ?? []" :key="a.id" :apt="a">
              <RouterLink :to="`/doctor/appointments/${a.id}`" class="btn btn-sm" :class="isToday(a.date) ? 'btn-primary' : 'btn-soft'"><i class="bi bi-clipboard2-pulse" />{{ isToday(a.date) ? 'Start visit' : 'Open' }}</RouterLink>
            </AppointmentRow>
          </div>
        </div>
      </div>
      <div class="col-xl-4">
        <div class="app-card h-100">
          <div class="app-card-header"><div><h2 class="app-card-title">My patients</h2><p class="app-card-sub">People you have seen or will see</p></div><RouterLink to="/doctor/patients" class="small fw-semibold">All</RouterLink></div>
          <div class="app-card-body d-grid gap-1">
            <EmptyState v-if="data && !data.patients.length" icon="bi-people" title="No patients yet" />
            <RouterLink v-for="p in data?.patients.slice(0, 7) ?? []" :key="p.id" :to="`/doctor/patients/${p.id}`" class="prow">
              <UserAvatar :name="p.full_name" size="2.25rem" />
              <span class="flex-grow-1 min-w-0"><span class="d-block fw-semibold text-body-emphasis text-truncate">{{ p.full_name }}</span><span class="d-block small text-secondary">{{ [p.age && `${p.age} yrs`, p.gender, p.blood_group].filter(Boolean).join(' · ') || 'No details' }}</span></span>
              <i class="bi bi-chevron-right text-secondary" />
            </RouterLink>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import AppointmentRow from '@/components/AppointmentRow.vue'
import EmptyState from '@/components/EmptyState.vue'
import PageHeader from '@/components/PageHeader.vue'
import SkeletonBlock from '@/components/SkeletonBlock.vue'
import StatCard from '@/components/StatCard.vue'
import UserAvatar from '@/components/UserAvatar.vue'
import { isToday } from '@/lib/format'
import { auth } from '@/lib/store'
import { useFetch } from '@/lib/useFetch'
const { data, loading } = useFetch('/api/doctor/dashboard')
const greeting = computed(() => { const h = new Date().getHours(); return h < 12 ? 'Good morning' : h < 17 ? 'Good afternoon' : 'Good evening' })
</script>

<style scoped>
.prow { display: flex; align-items: center; gap: 0.75rem; padding: 0.5rem; border-radius: 0.65rem; color: inherit; }
.prow:hover { background: var(--app-muted-bg); }
</style>
