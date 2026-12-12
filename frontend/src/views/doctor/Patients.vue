<template>
  <div>
    <PageHeader title="My patients" text="Everyone who has booked with you." />
    <div class="app-card">
      <div class="p-3 border-bottom"><input v-model="q" class="form-control" placeholder="Search by name or phone" aria-label="Search patients" style="max-width: 22rem" /></div>
      <div v-if="loading" class="p-3"><SkeletonBlock height="10rem" /></div>
      <EmptyState v-else-if="!shown.length" icon="bi-people" title="No patients found" />
      <div v-else class="table-responsive">
        <table class="table align-middle mb-0">
          <thead><tr><th>Patient</th><th>Age / gender</th><th class="d-none d-md-table-cell">Phone</th><th class="d-none d-md-table-cell">Blood</th><th /></tr></thead>
          <tbody>
            <tr v-for="p in shown" :key="p.id">
              <td><div class="d-flex align-items-center gap-2"><UserAvatar :name="p.full_name" size="2rem" /><span class="fw-semibold text-body-emphasis">{{ p.full_name }}</span></div></td>
              <td>{{ [p.age, p.gender].filter(Boolean).join(' · ') || '—' }}</td>
              <td class="d-none d-md-table-cell fw-num">{{ p.phone ?? '—' }}</td>
              <td class="d-none d-md-table-cell">{{ p.blood_group ?? '—' }}</td>
              <td class="text-end"><RouterLink :to="`/doctor/patients/${p.id}`" class="btn btn-sm btn-soft">History</RouterLink></td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import EmptyState from '@/components/EmptyState.vue'
import PageHeader from '@/components/PageHeader.vue'
import SkeletonBlock from '@/components/SkeletonBlock.vue'
import UserAvatar from '@/components/UserAvatar.vue'
import { useFetch } from '@/lib/useFetch'
const { data, loading } = useFetch('/api/doctor/patients')
const q = ref('')
const shown = computed(() => (data.value ?? []).filter((p) => `${p.full_name} ${p.phone ?? ''}`.toLowerCase().includes(q.value.toLowerCase())))
</script>
