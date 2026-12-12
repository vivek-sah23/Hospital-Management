<template>
  <div>
    <page-header title="My patients" text="Everyone who has booked with you."></page-header>
    <section class="panel">
      <div class="toolbar"><div class="input-icon"><i class="bi bi-search"></i><input v-model="q" class="form-control" placeholder="Search by name or phone" aria-label="Search patients" /></div></div>
      <div v-if="loading && !data" class="p-3"><skeleton height="2.75rem" :rows="4"></skeleton></div>
      <empty-state v-else-if="!shown.length" icon="bi-people" title="No patients found"></empty-state>
      <div v-else class="table-wrap">
        <table class="table align-middle">
          <thead><tr><th>Patient</th><th>Age / gender</th><th class="d-none d-md-table-cell">Phone</th><th class="d-none d-md-table-cell">Blood</th><th></th></tr></thead>
          <tbody>
            <tr v-for="p in shown" :key="p.id">
              <td><div class="person"><user-avatar :name="p.full_name" size="2rem"></user-avatar><span class="person-name">{{ p.full_name }}</span></div></td>
              <td class="text-2">{{ [p.age, p.gender].filter(Boolean).join(' · ') || '—' }}</td>
              <td class="d-none d-md-table-cell num text-2">{{ p.phone || '—' }}</td>
              <td class="d-none d-md-table-cell text-2">{{ p.blood_group || '—' }}</td>
              <td class="text-end"><router-link :to="'/doctor/patients/' + p.id" class="btn btn-sm btn-secondary">History</router-link></td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>
  </div>
</template>

<script>
import { computed, ref } from 'vue'
import EmptyState from '../../components/EmptyState.vue'
import PageHeader from '../../components/PageHeader.vue'
import Skeleton from '../../components/SkeletonBlock.vue'
import UserAvatar from '../../components/UserAvatar.vue'
import { useFetch } from '../../lib/useFetch.js'

export default {
  components: { EmptyState, PageHeader, Skeleton, UserAvatar },
  setup() {
    const { data, loading } = useFetch('/api/doctor/patients')
    const q = ref('')
    const shown = computed(() => (data.value || []).filter((p) => (p.full_name + ' ' + (p.phone || '')).toLowerCase().includes(q.value.trim().toLowerCase())))
    return { data, loading, q, shown }
  },
}
</script>
