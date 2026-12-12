<template>
  <div>
    <PageHeader title="Search" text="Find doctors by name or specialization, patients by name, ID or phone, and their appointments." />
    <form class="app-card p-3 mb-4" @submit.prevent>
      <div class="position-relative"><i class="bi bi-search search-ic" /><input v-model="q" class="form-control form-control-lg ps-5" placeholder="Try 'cardio', 'Rahul' or a phone number" aria-label="Search" autofocus /></div>
    </form>
    <EmptyState v-if="!dq" icon="bi-search" title="Start typing to search" />
    <div v-else-if="loading && !data"><SkeletonBlock height="12rem" /></div>
    <div v-else-if="data" class="row g-4">
      <div class="col-lg-6">
        <div class="app-card h-100">
          <div class="app-card-header"><h2 class="app-card-title">Doctors <span class="text-secondary fw-num">{{ data.doctors.length }}</span></h2></div>
          <div class="app-card-body d-grid gap-1">
            <EmptyState v-if="!data.doctors.length" icon="bi-person-x" title="No doctors" />
            <RouterLink v-for="d in data.doctors" :key="d.id" :to="`/admin/doctors?q=${encodeURIComponent(d.full_name)}`" class="hit">
              <UserAvatar :name="d.full_name" size="2.25rem" />
              <span class="flex-grow-1 min-w-0"><span class="d-block fw-semibold text-body-emphasis">{{ d.full_name }}</span><span class="d-block small text-secondary">{{ d.specialization }} · {{ d.department ?? 'No department' }}</span></span>
              <span v-if="d.is_blacklisted" class="badge-status bg-danger-subtle text-danger-emphasis">Blacklisted</span>
            </RouterLink>
          </div>
        </div>
      </div>
      <div class="col-lg-6">
        <div class="app-card h-100">
          <div class="app-card-header"><h2 class="app-card-title">Patients <span class="text-secondary fw-num">{{ data.patients.length }}</span></h2></div>
          <div class="app-card-body d-grid gap-1">
            <EmptyState v-if="!data.patients.length" icon="bi-person-x" title="No patients" />
            <div v-for="p in data.patients" :key="p.id" class="hit">
              <UserAvatar :name="p.full_name" size="2.25rem" />
              <span class="flex-grow-1 min-w-0"><span class="d-block fw-semibold text-body-emphasis">{{ p.full_name }}</span><span class="d-block small text-secondary">#{{ p.id }} · {{ p.phone ?? 'No phone' }}</span></span>
              <span v-if="p.is_blacklisted" class="badge-status bg-danger-subtle text-danger-emphasis">Blacklisted</span>
            </div>
          </div>
        </div>
      </div>
      <div class="col-12">
        <div class="app-card">
          <div class="app-card-header"><h2 class="app-card-title">Appointments <span class="text-secondary fw-num">{{ data.appointments.length }}</span></h2></div>
          <div class="app-card-body">
            <EmptyState v-if="!data.appointments.length" icon="bi-calendar-x" title="No appointments" />
            <AppointmentRow v-for="a in data.appointments" :key="a.id" :apt="a"><span class="small text-secondary">{{ a.doctor.full_name }}</span></AppointmentRow>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRoute } from 'vue-router'
import AppointmentRow from '@/components/AppointmentRow.vue'
import EmptyState from '@/components/EmptyState.vue'
import PageHeader from '@/components/PageHeader.vue'
import SkeletonBlock from '@/components/SkeletonBlock.vue'
import UserAvatar from '@/components/UserAvatar.vue'
import { debounced, useFetch } from '@/lib/useFetch'

const route = useRoute()
const q = ref(route.query.q ?? ''); const dq = debounced(() => q.value.trim())
const { data, loading } = useFetch(() => (dq.value ? `/api/admin/search?q=${encodeURIComponent(dq.value)}` : null))
</script>

<style scoped>
.search-ic { position: absolute; left: 1rem; top: 50%; transform: translateY(-50%); color: var(--bs-secondary-color); }
.hit { display: flex; align-items: center; gap: 0.75rem; padding: 0.5rem; border-radius: 0.65rem; color: inherit; }
.hit:hover { background: var(--app-muted-bg); }
</style>
