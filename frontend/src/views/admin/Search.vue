<template>
  <div>
    <page-header title="Search" text="Doctors by name or specialization, patients by name, ID or phone, and their appointments."></page-header>
    <div class="input-icon mb-4" style="max-width: 36rem">
      <i class="bi bi-search"></i>
      <input v-model="q" class="form-control form-control-lg" placeholder="Try 'cardio', 'Rahul' or a phone number" aria-label="Search" autofocus />
      <button v-if="q" class="btn btn-ghost btn-icon btn-sm clear" aria-label="Clear" @click="q = ''"><i class="bi bi-x-lg"></i></button>
    </div>
    <empty-state v-if="!dq" icon="bi-search" title="Start typing to search" text="Results appear as you type."></empty-state>
    <skeleton v-else-if="loading && !data" height="3rem" :rows="4"></skeleton>
    <div v-else-if="data" class="d-grid gap-4" :style="{ opacity: loading ? 0.6 : 1, transition: 'opacity .15s' }">
      <div class="row g-4">
        <div class="col-lg-6">
          <section class="panel h-100">
            <div class="panel-head"><h2>Doctors <span class="text-secondary fw-normal num">{{ data.doctors.length }}</span></h2></div>
            <empty-state v-if="!data.doctors.length" icon="bi-person-x" title="No doctors"></empty-state>
            <router-link v-for="d in data.doctors" :key="d.id" :to="{ path: '/admin/doctors', query: { q: d.full_name } }" class="list-row">
              <user-avatar :name="d.full_name" size="2rem"></user-avatar>
              <span class="flex-grow-1 min-w-0"><span class="d-block person-name small">{{ d.full_name }}</span><span class="d-block person-sub">{{ d.specialization }} · {{ d.department || 'No department' }}</span></span>
              <span v-if="d.is_blacklisted" class="badge-dot tone-red">Blacklisted</span>
            </router-link>
          </section>
        </div>
        <div class="col-lg-6">
          <section class="panel h-100">
            <div class="panel-head"><h2>Patients <span class="text-secondary fw-normal num">{{ data.patients.length }}</span></h2></div>
            <empty-state v-if="!data.patients.length" icon="bi-person-x" title="No patients"></empty-state>
            <div v-for="p in data.patients" :key="p.id" class="list-row">
              <user-avatar :name="p.full_name" size="2rem"></user-avatar>
              <span class="flex-grow-1 min-w-0"><span class="d-block person-name small">{{ p.full_name }}</span><span class="d-block person-sub">#{{ p.id }} · {{ p.phone || 'No phone' }}</span></span>
              <span v-if="p.is_blacklisted" class="badge-dot tone-red">Blacklisted</span>
            </div>
          </section>
        </div>
      </div>
      <section class="panel">
        <div class="panel-head"><h2>Appointments <span class="text-secondary fw-normal num">{{ data.appointments.length }}</span></h2></div>
        <empty-state v-if="!data.appointments.length" icon="bi-calendar-x" title="No appointments"></empty-state>
        <appointment-row v-for="a in data.appointments" :key="a.id" :apt="a"><span class="small text-secondary d-none d-sm-inline">{{ a.doctor.full_name }}</span></appointment-row>
      </section>
    </div>
  </div>
</template>

<script>
import { ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import AppointmentRow from '../../components/AppointmentRow.vue'
import EmptyState from '../../components/EmptyState.vue'
import PageHeader from '../../components/PageHeader.vue'
import Skeleton from '../../components/SkeletonBlock.vue'
import UserAvatar from '../../components/UserAvatar.vue'
import { debounced, useFetch } from '../../lib/useFetch.js'

export default {
  components: { AppointmentRow, EmptyState, PageHeader, Skeleton, UserAvatar },
  setup() {
    const route = useRoute()
    const q = ref(route.query.q || '')
    watch(() => route.query.q, (v) => { if (v !== undefined) q.value = v })
    const dq = debounced(() => q.value.trim())
    const { data, loading } = useFetch(() => (dq.value ? '/api/admin/search?q=' + encodeURIComponent(dq.value) : null))
    return { q, dq, data, loading }
  },
}
</script>
