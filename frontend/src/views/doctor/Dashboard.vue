<template>
  <div class="d-grid gap-4">
    <page-header :title="greeting + ', ' + auth.user.name" :text="subtitle">
      <router-link to="/doctor/availability" class="btn btn-secondary"><i class="bi bi-calendar-week"></i>Availability</router-link>
    </page-header>
    <stat-strip :items="stats"></stat-strip>
    <div class="row g-4">
      <div class="col-xl-8">
        <section class="panel h-100">
          <div class="panel-head"><h2>Upcoming appointments</h2><router-link to="/doctor/appointments" class="small fw-medium">View all</router-link></div>
          <div v-if="loading && !data" class="p-3"><skeleton height="3rem" :rows="3"></skeleton></div>
          <empty-state v-else-if="!data || !data.upcoming.length" icon="bi-calendar-check" title="No upcoming appointments" text="Open more slots so patients can book you."></empty-state>
          <appointment-row v-for="a in data ? data.upcoming.slice(0, 8) : []" :key="a.id" :apt="a">
            <router-link :to="'/doctor/appointments/' + a.id" class="btn btn-sm" :class="isToday(a.date) ? 'btn-outline-primary' : 'btn-secondary'">{{ isToday(a.date) ? 'Start visit' : 'Open' }}</router-link>
          </appointment-row>
        </section>
      </div>
      <div class="col-xl-4">
        <section class="panel h-100">
          <div class="panel-head"><h2>My patients</h2><router-link to="/doctor/patients" class="small fw-medium">All</router-link></div>
          <empty-state v-if="data && !data.patients.length" icon="bi-people" title="No patients yet"></empty-state>
          <router-link v-for="p in data ? data.patients.slice(0, 7) : []" :key="p.id" :to="'/doctor/patients/' + p.id" class="list-row">
            <user-avatar :name="p.full_name" size="2rem"></user-avatar>
            <span class="flex-grow-1 min-w-0"><span class="d-block person-name small">{{ p.full_name }}</span><span class="d-block person-sub">{{ [p.age && p.age + ' yrs', p.gender, p.blood_group].filter(Boolean).join(' · ') || 'No details' }}</span></span>
            <i class="bi bi-chevron-right text-secondary small"></i>
          </router-link>
        </section>
      </div>
    </div>
  </div>
</template>

<script>
import { computed } from 'vue'
import AppointmentRow from '../../components/AppointmentRow.vue'
import EmptyState from '../../components/EmptyState.vue'
import PageHeader from '../../components/PageHeader.vue'
import Skeleton from '../../components/SkeletonBlock.vue'
import StatStrip from '../../components/StatStrip.vue'
import UserAvatar from '../../components/UserAvatar.vue'
import { isToday } from '../../lib/format.js'
import { auth } from '../../lib/store.js'
import { useFetch } from '../../lib/useFetch.js'

export default {
  components: { AppointmentRow, EmptyState, PageHeader, Skeleton, StatStrip, UserAvatar },
  setup() {
    const { data, loading } = useFetch('/api/doctor/dashboard')
    const greeting = computed(() => { const h = new Date().getHours(); return h < 12 ? 'Good morning' : h < 17 ? 'Good afternoon' : 'Good evening' })
    const subtitle = computed(() => !data.value ? 'Loading your day...' : data.value.today_count ? 'You have ' + data.value.today_count + (data.value.today_count === 1 ? ' patient' : ' patients') + ' today.' : 'No patients booked for today.')
    const stats = computed(() => {
      const d = data.value
      return [
        { label: 'Today', icon: 'bi-sun', value: d ? d.today_count : null },
        { label: 'Upcoming', icon: 'bi-calendar2-week', value: d ? d.week_count : null, hint: 'Booked visits' },
        { label: 'Completed', icon: 'bi-check2-circle', value: d ? d.completed_count : null, hint: d ? d.cancelled_count + ' cancelled' : '' },
        { label: 'My patients', icon: 'bi-people', value: d ? d.patients.length : null },
      ]
    })
    return { data, loading, greeting, subtitle, stats, isToday, auth }
  },
}
</script>
