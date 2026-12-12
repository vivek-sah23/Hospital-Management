<template>
  <div class="d-grid gap-4">
    <PageHeader title="Hospital overview" text="Live numbers across doctors, patients and appointments.">
      <RouterLink to="/admin/doctors" class="btn btn-primary"><i class="bi bi-person-plus" />Add doctor</RouterLink>
    </PageHeader>
    <div class="row g-3">
      <div class="col-6 col-xl-3"><StatCard label="Doctors" :value="s?.doctor_count ?? '–'" icon="bi-clipboard2-pulse" tone="teal" /></div>
      <div class="col-6 col-xl-3"><StatCard label="Patients" :value="s?.patient_count ?? '–'" icon="bi-people" tone="blue" /></div>
      <div class="col-6 col-xl-3"><StatCard label="Upcoming" :value="s?.upcoming_count ?? '–'" icon="bi-calendar2-week" tone="amber" :hint="s ? `${s.appointment_count} appointments in total` : ''" /></div>
      <div class="col-6 col-xl-3"><StatCard label="Completed" :value="s?.completed_count ?? '–'" icon="bi-check2-circle" tone="green" :hint="s ? `${s.cancelled_count} cancelled` : ''" /></div>
    </div>
    <div class="row g-4">
      <div class="col-xl-8">
        <div class="app-card h-100">
          <div class="app-card-header">
            <div><h2 class="app-card-title">Appointments per day</h2><p class="app-card-sub">Last 14 days and the coming week</p></div>
            <div class="d-flex gap-3 small text-secondary"><span><span class="sw" style="background: var(--chart-1)" />Past</span><span><span class="sw" style="background: var(--chart-2)" />Upcoming</span></div>
          </div>
          <div class="app-card-body"><SkeletonBlock v-if="!s" height="260px" /><BarChart v-else :labels="dayLabels" :values="s.by_day.map((d) => d.count)" :colors="dayColors" height="260px" /></div>
        </div>
      </div>
      <div class="col-xl-4">
        <div class="app-card h-100">
          <div class="app-card-header"><div><h2 class="app-card-title">By department</h2><p class="app-card-sub">All-time appointments</p></div></div>
          <div class="app-card-body">
            <SkeletonBlock v-if="!s" height="260px" />
            <EmptyState v-else-if="!s.by_department.length" icon="bi-bar-chart" title="No appointments yet" />
            <BarChart v-else horizontal :labels="s.by_department.map((d) => d.department ?? 'None')" :values="s.by_department.map((d) => d.count)" :colors="s.by_department.map(() => '--chart-1')" height="260px" />
          </div>
        </div>
      </div>
    </div>
    <div class="row g-4">
      <div class="col-xl-8">
        <div class="app-card h-100">
          <div class="app-card-header"><div><h2 class="app-card-title">Next appointments</h2><p class="app-card-sub">Booked visits coming up</p></div><RouterLink to="/admin/appointments" class="small fw-semibold">View all</RouterLink></div>
          <div class="app-card-body">
            <EmptyState v-if="next && !next.length" icon="bi-calendar" title="Nothing booked" />
            <AppointmentRow v-for="a in next ?? []" :key="a.id" :apt="a"><span class="small text-secondary text-truncate" style="max-width: 10rem">{{ a.doctor.full_name }}</span></AppointmentRow>
          </div>
        </div>
      </div>
      <div class="col-xl-4">
        <div class="app-card h-100">
          <div class="app-card-header"><div><h2 class="app-card-title">Scheduled jobs</h2><p class="app-card-sub">These run automatically. Run them now to test.</p></div></div>
          <div class="app-card-body d-grid gap-2">
            <div v-for="j in jobList" :key="j.key" class="job">
              <span class="icon-tile"><i class="bi" :class="j.icon" /></span>
              <div class="flex-grow-1 min-w-0"><div class="fw-semibold small text-body-emphasis">{{ j.title }}</div><div class="small text-secondary">{{ j.when }}</div></div>
              <button class="btn btn-sm btn-soft" :disabled="running === j.key" @click="run(j)"><span v-if="running === j.key" class="spinner-border spinner-border-sm" /><i v-else class="bi bi-play-fill" />Run</button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import AppointmentRow from '@/components/AppointmentRow.vue'
import BarChart from '@/components/BarChart.vue'
import EmptyState from '@/components/EmptyState.vue'
import PageHeader from '@/components/PageHeader.vue'
import SkeletonBlock from '@/components/SkeletonBlock.vue'
import StatCard from '@/components/StatCard.vue'
import { api } from '@/lib/api'
import { fmtDate, todayIso } from '@/lib/format'
import { toast, toastError } from '@/lib/store'
import { useFetch } from '@/lib/useFetch'

const { data: s } = useFetch('/api/admin/stats')
const { data: next } = useFetch('/api/admin/appointments?scope=upcoming&limit=6')
const dayLabels = computed(() => s.value.by_day.map((d) => fmtDate(d.date, { day: 'numeric', month: 'short' })))
const dayColors = computed(() => s.value.by_day.map((d) => (d.date < todayIso() ? '--chart-1' : '--chart-2')))
const jobList = [
  { key: 'reminders', title: 'Daily reminders', when: 'Every day at 8 AM · email / Google Chat', icon: 'bi-bell' },
  { key: 'monthly-reports', title: 'Monthly doctor reports', when: '1st of each month · HTML email', icon: 'bi-envelope-paper' },
]
const running = ref('')
async function run(j) {
  running.value = j.key
  try { toast((await api.post(`/api/admin/jobs/${j.key}`)).message) } catch (e) { toastError(e) } finally { running.value = '' }
}
</script>

<style scoped>
.sw { display: inline-block; width: 0.7rem; height: 0.7rem; border-radius: 0.2rem; margin-right: 0.35rem; vertical-align: -1px; }
.job { display: flex; align-items: center; gap: 0.75rem; padding: 0.75rem; border-radius: 0.75rem; border: 1px solid var(--bs-border-color); }
</style>
