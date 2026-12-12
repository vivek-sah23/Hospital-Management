<template>
  <div>
    <PageHeader title="Appointments" text="Your booked, completed and cancelled visits." />
    <div class="nav-pills-soft mb-3">
      <button v-for="t in tabs" :key="t.key" :class="{ active: scope === t.key }" @click="scope = t.key">{{ t.label }}</button>
    </div>
    <div class="app-card"><div class="app-card-body pt-2">
      <div v-if="loading" class="d-grid gap-2 pt-2"><SkeletonBlock v-for="i in 4" :key="i" height="3.5rem" /></div>
      <EmptyState v-else-if="!data?.length" icon="bi-calendar-x" title="No appointments here" />
      <template v-else>
        <AppointmentRow v-for="a in data" :key="a.id" :apt="a">
          <RouterLink :to="`/doctor/appointments/${a.id}`" class="btn btn-sm" :class="a.status === 'booked' ? 'btn-soft' : 'btn-ghost'">
            <template v-if="a.status === 'booked'"><i class="bi bi-clipboard2-pulse" />Consult</template><template v-else>View <i class="bi bi-chevron-right" /></template>
          </RouterLink>
        </AppointmentRow>
      </template>
    </div></div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import AppointmentRow from '@/components/AppointmentRow.vue'
import EmptyState from '@/components/EmptyState.vue'
import PageHeader from '@/components/PageHeader.vue'
import SkeletonBlock from '@/components/SkeletonBlock.vue'
import { useFetch } from '@/lib/useFetch'
const scope = ref('upcoming')
const tabs = [{ key: 'upcoming', label: 'Upcoming' }, { key: 'past', label: 'Past' }, { key: 'all', label: 'All' }]
const { data, loading } = useFetch(() => `/api/doctor/appointments?scope=${scope.value}`)
</script>
