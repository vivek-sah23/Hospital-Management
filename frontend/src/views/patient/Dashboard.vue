<template>
  <div class="d-grid gap-4">
    <page-header :title="greeting + ', ' + firstName" :text="subtitle">
      <router-link to="/patient/history" class="btn btn-secondary"><i class="bi bi-clock-history"></i>History</router-link>
      <router-link to="/patient/doctors" class="btn btn-primary"><i class="bi bi-plus-lg"></i>Book appointment</router-link>
    </page-header>

    <stat-strip :items="stats"></stat-strip>

    <div class="row g-4">
      <div class="col-xl-8">
        <section class="panel h-100">
          <div class="panel-head"><h2>Upcoming appointments</h2><router-link to="/patient/appointments" class="small fw-medium">View all</router-link></div>
          <div v-if="loading && !data" class="p-3"><skeleton height="3rem" :rows="3"></skeleton></div>
          <patient-apt-list v-else :items="data ? data.upcoming : []" empty-title="No upcoming visits" empty-text="Pick a department or search for a doctor." @changed="reload">
            <template #empty><router-link to="/patient/doctors" class="btn btn-secondary btn-sm">Find a doctor</router-link></template>
          </patient-apt-list>
        </section>
      </div>
      <div class="col-xl-4">
        <section class="panel h-100">
          <div class="panel-head"><h2>Browse departments</h2></div>
          <router-link v-for="(d, i) in deps || []" :key="d.id" :to="'/patient/departments/' + d.id" class="list-row">
            <span class="ico" :class="tones[i % tones.length]"><i class="bi" :class="deptIcon(d.name)"></i></span>
            <span class="flex-grow-1 min-w-0 fw-medium text-strong">{{ d.name }}</span>
            <span class="xsmall text-secondary num">{{ d.doctor_count }}</span><i class="bi bi-chevron-right text-secondary small"></i>
          </router-link>
        </section>
      </div>
    </div>

    <section class="panel">
      <div class="panel-head"><h2>Recent visits</h2><router-link to="/patient/history" class="small fw-medium">Full history</router-link></div>
      <patient-apt-list :items="data ? data.past : []" empty-icon="bi-clock-history" empty-title="No past visits yet" @changed="reload"></patient-apt-list>
    </section>
  </div>
</template>

<script>
import { computed } from 'vue'
import PatientAptList from '../../components/PatientAptList.vue'
import PageHeader from '../../components/PageHeader.vue'
import Skeleton from '../../components/SkeletonBlock.vue'
import StatStrip from '../../components/StatStrip.vue'
import { deptIcon, relativeDay } from '../../lib/format.js'
import { auth } from '../../lib/store.js'
import { useFetch } from '../../lib/useFetch.js'

export default {
  components: { PatientAptList, PageHeader, Skeleton, StatStrip },
  setup() {
    const { data, loading, reload } = useFetch('/api/patient/dashboard')
    const { data: deps } = useFetch('/api/departments')
    const next = computed(() => data.value && data.value.upcoming[0])
    const greeting = computed(() => { const h = new Date().getHours(); return h < 12 ? 'Good morning' : h < 17 ? 'Good afternoon' : 'Good evening' })
    const subtitle = computed(() => {
      if (!data.value) return 'Loading your visits...'
      return next.value ? 'Your next visit is ' + relativeDay(next.value.date).toLowerCase() + ' with ' + next.value.doctor.full_name + ' (' + next.value.slot_label + ').' : 'You have no upcoming visits. Book one in a few clicks.'
    })
    const stats = computed(() => {
      const d = data.value
      return [
        { label: 'Upcoming visits', icon: 'bi-calendar2-week', value: d ? d.upcoming.length : null },
        { label: 'Completed', icon: 'bi-check2-circle', value: d ? d.past.filter((a) => a.status === 'completed').length : null, hint: 'Recent visits' },
        { label: 'To pay', icon: 'bi-wallet2', value: d ? d.past.filter((a) => a.status === 'completed' && !a.payment).length : null, hint: 'Completed, not paid' },
        { label: 'Departments', icon: 'bi-hospital', value: deps.value ? deps.value.length : null },
      ]
    })
    const firstName = computed(() => auth.user.name.split(' ')[0])
    const tones = ['tone-red', 'tone-violet', 'tone-blue', 'tone-amber', 'tone-green']
    return { data, loading, reload, deps, greeting, subtitle, stats, firstName, tones, deptIcon }
  },
}
</script>
