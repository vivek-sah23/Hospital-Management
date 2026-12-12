<template>
  <div class="d-grid gap-4">
    <page-header title="Overview" text="Live numbers across doctors, patients and appointments.">
      <router-link to="/admin/doctors" class="btn btn-primary"><i class="bi bi-plus-lg"></i>Add doctor</router-link>
    </page-header>
    <stat-strip :items="stats"></stat-strip>
    <div class="row g-4">
      <div class="col-xl-8">
        <section class="panel h-100">
          <div class="panel-head">
            <div><h2>Appointments per day</h2><p class="section-sub">Last 14 days and the coming week</p></div>
            <div class="d-flex gap-3 xsmall text-secondary"><span><span class="legend" style="background: var(--chart-1)"></span>Past</span><span><span class="legend" style="background: var(--chart-2)"></span>Upcoming</span></div>
          </div>
          <div class="panel-body"><skeleton v-if="!s" height="250px"></skeleton><bar-chart v-else :labels="dayLabels" :values="dayValues" :colors="dayColors" height="250px"></bar-chart></div>
        </section>
      </div>
      <div class="col-xl-4">
        <section class="panel h-100">
          <div class="panel-head"><div><h2>By department</h2><p class="section-sub">All-time appointments</p></div></div>
          <div class="panel-body">
            <skeleton v-if="!s" height="250px"></skeleton>
            <empty-state v-else-if="!s.by_department.length" icon="bi-bar-chart" title="No appointments yet"></empty-state>
            <bar-chart v-else horizontal :labels="depLabels" :values="depValues" height="250px"></bar-chart>
          </div>
        </section>
      </div>
    </div>
    <div class="row g-4">
      <div class="col-xl-8">
        <section class="panel h-100">
          <div class="panel-head"><h2>Next appointments</h2><router-link to="/admin/appointments" class="small fw-medium">View all</router-link></div>
          <div v-if="!next" class="p-3"><skeleton height="3rem" :rows="3"></skeleton></div>
          <empty-state v-else-if="!next.length" icon="bi-calendar" title="Nothing booked"></empty-state>
          <appointment-row v-for="a in next || []" :key="a.id" :apt="a"><span class="small text-secondary text-truncate d-none d-sm-inline" style="max-width: 10rem">{{ a.doctor.full_name }}</span></appointment-row>
        </section>
      </div>
      <div class="col-xl-4">
        <section class="panel h-100">
          <div class="panel-head"><div><h2>Scheduled jobs</h2><p class="section-sub">Run automatically. Run now to test.</p></div></div>
          <div v-for="j in jobList" :key="j.key" class="list-row">
            <span class="ico tone-gray"><i class="bi" :class="j.icon"></i></span>
            <div class="flex-grow-1 min-w-0"><div class="small fw-semibold text-strong">{{ j.title }}</div><div class="xsmall text-secondary">{{ j.when }}</div></div>
            <button class="btn btn-sm btn-secondary" :disabled="running === j.key" @click="run(j)"><span v-if="running === j.key" class="spinner-border spinner-border-sm"></span><i v-else class="bi bi-play-fill"></i>Run</button>
          </div>
        </section>
      </div>
    </div>
  </div>
</template>

<script>
import { computed, ref } from 'vue'
import AppointmentRow from '../../components/AppointmentRow.vue'
import BarChart from '../../components/BarChart.vue'
import EmptyState from '../../components/EmptyState.vue'
import PageHeader from '../../components/PageHeader.vue'
import Skeleton from '../../components/SkeletonBlock.vue'
import StatStrip from '../../components/StatStrip.vue'
import { api } from '../../lib/api.js'
import { fmtDate, todayIso } from '../../lib/format.js'
import { toast, toastError } from '../../lib/store.js'
import { useFetch } from '../../lib/useFetch.js'

export default {
  components: { AppointmentRow, BarChart, EmptyState, PageHeader, Skeleton, StatStrip },
  setup() {
    const { data: s } = useFetch('/api/admin/stats')
    const { data: next } = useFetch('/api/admin/appointments?scope=upcoming&limit=6')
    const stats = computed(() => {
      const d = s.value
      return [
        { label: 'Doctors', icon: 'bi-person-badge', value: d ? d.doctor_count : null },
        { label: 'Patients', icon: 'bi-people', value: d ? d.patient_count : null },
        { label: 'Upcoming', icon: 'bi-calendar2-week', value: d ? d.upcoming_count : null, hint: d ? d.appointment_count + ' appointments in total' : '' },
        { label: 'Completed', icon: 'bi-check2-circle', value: d ? d.completed_count : null, hint: d ? d.cancelled_count + ' cancelled' : '' },
      ]
    })
    const dayLabels = computed(() => s.value.by_day.map((d) => fmtDate(d.date, { day: 'numeric', month: 'short' })))
    const dayValues = computed(() => s.value.by_day.map((d) => d.count))
    const dayColors = computed(() => s.value.by_day.map((d) => (d.date < todayIso() ? '--chart-1' : '--chart-2')))
    const depLabels = computed(() => s.value.by_department.map((d) => d.department || 'None'))
    const depValues = computed(() => s.value.by_department.map((d) => d.count))
    const jobList = [
      { key: 'reminders', title: 'Daily reminders', when: 'Every day at 8 AM · email / Google Chat', icon: 'bi-bell' },
      { key: 'monthly-reports', title: 'Monthly doctor reports', when: '1st of each month · HTML email', icon: 'bi-envelope-paper' },
    ]
    const running = ref('')
    async function run(j) {
      running.value = j.key
      try { toast((await api.post('/api/admin/jobs/' + j.key)).message) } catch (e) { toastError(e) } finally { running.value = '' }
    }
    return { s, next, stats, dayLabels, dayValues, dayColors, depLabels, depValues, jobList, running, run }
  },
}
</script>
