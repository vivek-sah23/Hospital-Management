<template>
  <div>
    <PageHeader title="Appointments" text="Every appointment across the hospital." />
    <div class="app-card">
      <div class="p-3 border-bottom d-flex flex-wrap gap-2 align-items-center">
        <div class="nav-pills-soft"><button v-for="t in tabs" :key="t.key" :class="{ active: scope === t.key }" @click="scope = t.key">{{ t.label }}</button></div>
        <select v-model="status" class="form-select" style="width: auto" aria-label="Status"><option value="">Any status</option><option value="booked">Booked</option><option value="completed">Completed</option><option value="cancelled">Cancelled</option></select>
        <input v-model="q" class="form-control ms-md-auto" style="max-width: 18rem" placeholder="Doctor or patient name" aria-label="Search appointments" />
      </div>
      <div v-if="loading && !data" class="p-3"><SkeletonBlock height="12rem" /></div>
      <EmptyState v-else-if="!data?.length" icon="bi-calendar-x" title="No appointments match" />
      <div v-else class="table-responsive">
        <table class="table align-middle mb-0">
          <thead><tr><th>When</th><th>Patient</th><th class="d-none d-md-table-cell">Doctor</th><th>Status</th><th /></tr></thead>
          <tbody>
            <tr v-for="a in data" :key="a.id">
              <td><div class="fw-semibold text-body-emphasis fw-num">{{ fmtDate(a.date, { day: 'numeric', month: 'short' }) }}</div><div class="small text-secondary">{{ a.slot_label ?? a.time }}</div></td>
              <td class="fw-medium">{{ a.patient.full_name }}</td>
              <td class="d-none d-md-table-cell"><div>{{ a.doctor.full_name }}</div><div class="small text-secondary">{{ a.department ?? a.doctor.specialization }}</div></td>
              <td><StatusBadge :status="a.status" /></td>
              <td class="text-end text-nowrap">
                <button class="btn btn-sm btn-ghost" @click="viewing = a">View</button>
                <button v-if="a.status === 'booked'" class="btn btn-sm btn-ghost text-danger-emphasis" @click="cancelling = a">Cancel</button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
    <AppModal :open="!!viewing" title="Appointment details" :subtitle="viewing ? `Patient: ${viewing.patient.full_name}` : ''" @close="viewing = null"><VisitDetails v-if="viewing" :apt="viewing" /></AppModal>
    <ConfirmModal :open="!!cancelling" title="Cancel this appointment?" confirm-label="Cancel appointment" danger :loading="busy" @close="cancelling = null" @confirm="cancel">
      {{ cancelling?.patient.full_name }} with {{ cancelling?.doctor.full_name }}. Both will see it as cancelled.
    </ConfirmModal>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import AppModal from '@/components/AppModal.vue'
import ConfirmModal from '@/components/ConfirmModal.vue'
import EmptyState from '@/components/EmptyState.vue'
import PageHeader from '@/components/PageHeader.vue'
import SkeletonBlock from '@/components/SkeletonBlock.vue'
import StatusBadge from '@/components/StatusBadge.vue'
import VisitDetails from '@/components/VisitDetails.vue'
import { api, qs } from '@/lib/api'
import { fmtDate } from '@/lib/format'
import { toast, toastError } from '@/lib/store'
import { debounced, useFetch } from '@/lib/useFetch'

const scope = ref('upcoming'); const status = ref(''); const q = ref(''); const dq = debounced(() => q.value)
const tabs = [{ key: 'upcoming', label: 'Upcoming' }, { key: 'past', label: 'Past' }, { key: 'all', label: 'All' }]
const { data, loading, reload } = useFetch(() => `/api/admin/appointments${qs({ scope: scope.value, status: status.value, q: dq.value })}`)
const viewing = ref(null); const cancelling = ref(null); const busy = ref(false)
async function cancel() {
  busy.value = true
  try { await api.post(`/api/admin/appointments/${cancelling.value.id}/cancel`); toast('Appointment cancelled.'); cancelling.value = null; reload() } catch (e) { toastError(e) } finally { busy.value = false }
}
</script>
