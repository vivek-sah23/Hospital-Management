<template>
  <div>
    <page-header title="Appointments" text="Reschedule or cancel upcoming visits, and pay for completed ones.">
      <router-link to="/patient/doctors" class="btn btn-primary"><i class="bi bi-plus-lg"></i>Book appointment</router-link>
    </page-header>
    <section class="panel">
      <div class="toolbar">
        <div class="segmented">
          <button v-for="t in tabs" :key="t.key" :class="{ active: tab === t.key }" @click="tab = t.key">{{ t.label }} <span class="count">{{ groups[t.key].length }}</span></button>
        </div>
      </div>
      <div v-if="loading && !data" class="p-3"><skeleton height="3rem" :rows="4"></skeleton></div>
      <patient-apt-list v-else :items="groups[tab]" :empty-title="tab === 'upcoming' ? 'No upcoming visits' : 'Nothing here yet'" @changed="reload"></patient-apt-list>
    </section>
  </div>
</template>

<script>
import { computed, ref } from 'vue'
import PatientAptList from '../../components/PatientAptList.vue'
import PageHeader from '../../components/PageHeader.vue'
import Skeleton from '../../components/SkeletonBlock.vue'
import { todayIso } from '../../lib/format.js'
import { useFetch } from '../../lib/useFetch.js'

export default {
  components: { PatientAptList, PageHeader, Skeleton },
  setup() {
    const { data, loading, reload } = useFetch('/api/patient/history')
    const tab = ref('upcoming')
    const tabs = [{ key: 'upcoming', label: 'Upcoming' }, { key: 'completed', label: 'Completed' }, { key: 'cancelled', label: 'Cancelled' }]
    const groups = computed(() => {
      const all = data.value || []; const t = todayIso()
      return {
        upcoming: all.filter((a) => a.status === 'booked' && a.date >= t).sort((a, b) => (a.date + a.time).localeCompare(b.date + b.time)),
        completed: all.filter((a) => a.status === 'completed' || (a.status === 'booked' && a.date < t)),
        cancelled: all.filter((a) => a.status === 'cancelled'),
      }
    })
    return { data, loading, reload, tab, tabs, groups }
  },
}
</script>
