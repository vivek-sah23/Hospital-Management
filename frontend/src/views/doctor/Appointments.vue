<template>
  <div>
    <page-header title="Appointments" text="Your booked, completed and cancelled visits."></page-header>
    <section class="panel">
      <div class="toolbar"><div class="segmented"><button v-for="t in tabs" :key="t.key" :class="{ active: scope === t.key }" @click="scope = t.key">{{ t.label }}</button></div></div>
      <div :style="{ visibility: loading && data ? 'visible' : 'hidden' }" class="loading-bar"></div>
      <div v-if="loading && !data" class="p-3"><skeleton height="3rem" :rows="4"></skeleton></div>
      <empty-state v-else-if="!data || !data.length" icon="bi-calendar-x" title="No appointments here"></empty-state>
      <template v-else>
        <appointment-row v-for="a in data" :key="a.id" :apt="a">
          <router-link :to="'/doctor/appointments/' + a.id" class="btn btn-sm" :class="a.status === 'booked' ? 'btn-secondary' : 'btn-ghost'">{{ a.status === 'booked' ? 'Consult' : 'View' }}</router-link>
        </appointment-row>
      </template>
    </section>
  </div>
</template>

<script>
import { ref } from 'vue'
import AppointmentRow from '../../components/AppointmentRow.vue'
import EmptyState from '../../components/EmptyState.vue'
import PageHeader from '../../components/PageHeader.vue'
import Skeleton from '../../components/SkeletonBlock.vue'
import { useFetch } from '../../lib/useFetch.js'

export default {
  components: { AppointmentRow, EmptyState, PageHeader, Skeleton },
  setup() {
    const scope = ref('upcoming')
    const tabs = [{ key: 'upcoming', label: 'Upcoming' }, { key: 'past', label: 'Past' }, { key: 'all', label: 'All' }]
    const { data, loading } = useFetch(() => '/api/doctor/appointments?scope=' + scope.value)
    return { scope, tabs, data, loading }
  },
}
</script>
