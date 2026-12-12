<template>
  <div>
    <page-header title="Appointments" text="Every appointment across the hospital."></page-header>
    <section class="panel">
      <div class="toolbar">
        <div class="segmented"><button v-for="t in tabs" :key="t.key" :class="{ active: scope === t.key }" @click="scope = t.key">{{ t.label }}</button></div>
        <select v-model="status" class="form-select" style="width: auto" aria-label="Status"><option value="">Any status</option><option value="booked">Booked</option><option value="completed">Completed</option><option value="cancelled">Cancelled</option></select>
        <div class="input-icon ms-md-auto"><i class="bi bi-search"></i><input v-model="q" class="form-control" placeholder="Doctor or patient name" aria-label="Search appointments" /></div>
      </div>
      <div :style="{ visibility: loading && data ? 'visible' : 'hidden' }" class="loading-bar"></div>
      <div v-if="loading && !data" class="p-3"><skeleton height="2.75rem" :rows="5"></skeleton></div>
      <empty-state v-else-if="!data || !data.length" icon="bi-calendar-x" title="No appointments match"></empty-state>
      <div v-else class="table-wrap">
        <table class="table align-middle">
          <thead><tr><th>When</th><th>Patient</th><th class="d-none d-md-table-cell">Doctor</th><th>Status</th><th></th></tr></thead>
          <tbody>
            <tr v-for="a in data" :key="a.id">
              <td><div class="fw-semibold text-strong num">{{ fmtDate(a.date, { day: 'numeric', month: 'short' }) }}</div><div class="xsmall text-secondary">{{ a.slot_label || a.time }}</div></td>
              <td class="fw-medium">{{ a.patient.full_name }}</td>
              <td class="d-none d-md-table-cell"><div>{{ a.doctor.full_name }}</div><div class="xsmall text-secondary">{{ a.department || a.doctor.specialization }}</div></td>
              <td><status-badge :status="a.status"></status-badge></td>
              <td class="text-end text-nowrap">
                <button class="btn btn-sm btn-ghost" @click="viewing = a">View</button>
                <button v-if="a.status === 'booked'" class="btn btn-sm btn-danger-ghost" @click="cancelling = a">Cancel</button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>
    <app-modal :open="!!viewing" title="Appointment details" @close="viewing = null"><visit-details v-if="viewing" :apt="viewing"></visit-details></app-modal>
    <confirm-modal :open="!!cancelling" title="Cancel this appointment?" confirm-label="Cancel appointment" danger :loading="busy" @close="cancelling = null" @confirm="cancel">
      <template v-if="cancelling">{{ cancelling.patient.full_name }} with {{ cancelling.doctor.full_name }}. Both will see it as cancelled.</template>
    </confirm-modal>
  </div>
</template>

<script>
import { ref } from 'vue'
import AppModal from '../../components/AppModal.vue'
import ConfirmModal from '../../components/ConfirmModal.vue'
import VisitDetails from '../../components/VisitDetails.vue'
import EmptyState from '../../components/EmptyState.vue'
import PageHeader from '../../components/PageHeader.vue'
import Skeleton from '../../components/SkeletonBlock.vue'
import StatusBadge from '../../components/StatusBadge.vue'
import { api, qs } from '../../lib/api.js'
import { fmtDate } from '../../lib/format.js'
import { toast, toastError } from '../../lib/store.js'
import { debounced, useFetch } from '../../lib/useFetch.js'

export default {
  components: { AppModal, ConfirmModal, VisitDetails, EmptyState, PageHeader, Skeleton, StatusBadge },
  setup() {
    const scope = ref('upcoming'); const status = ref(''); const q = ref(''); const dq = debounced(() => q.value.trim())
    const tabs = [{ key: 'upcoming', label: 'Upcoming' }, { key: 'past', label: 'Past' }, { key: 'all', label: 'All' }]
    const { data, loading, reload } = useFetch(() => '/api/admin/appointments' + qs({ scope: scope.value, status: status.value, q: dq.value }))
    const viewing = ref(null); const cancelling = ref(null); const busy = ref(false)
    async function cancel() {
      busy.value = true
      try { await api.post('/api/admin/appointments/' + cancelling.value.id + '/cancel'); toast('Appointment cancelled.'); cancelling.value = null; reload() } catch (e) { toastError(e) } finally { busy.value = false }
    }
    return { scope, status, q, tabs, data, loading, viewing, cancelling, busy, cancel, fmtDate }
  },
}
</script>
