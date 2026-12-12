<template>
  <div>
    <empty-state v-if="!items.length" :icon="emptyIcon" :title="emptyTitle" :text="emptyText"><slot name="empty"></slot></empty-state>
    <appointment-row v-for="a in items" :key="a.id" :apt="a" show-doctor>
      <template v-if="a.status === 'booked'">
        <router-link class="btn btn-sm btn-secondary" :to="'/patient/doctors/' + a.doctor.id + '?reschedule=' + a.id"><i class="bi bi-arrow-repeat"></i><span class="d-none d-sm-inline">Reschedule</span></router-link>
        <button class="btn btn-sm btn-danger-ghost" @click="cancelling = a">Cancel</button>
      </template>
      <template v-else>
        <button v-if="a.status === 'completed' && !a.payment" class="btn btn-sm btn-soft" @click="paying = a"><i class="bi bi-credit-card"></i>Pay {{ inr(a.doctor.consultation_fee) }}</button>
        <button class="btn btn-sm btn-ghost" @click="viewing = a">View</button>
      </template>
    </appointment-row>

    <payment-modal :apt="paying" @close="paying = null" @paid="paid"></payment-modal>
    <confirm-modal :open="!!cancelling" title="Cancel this appointment?" confirm-label="Yes, cancel" danger :loading="busy" @close="cancelling = null" @confirm="cancel">
      <template v-if="cancelling">{{ cancelling.doctor.full_name }} on {{ fmtDate(cancelling.date) }} ({{ cancelling.slot_label }}). The slot will be released for other patients.</template>
    </confirm-modal>
    <app-modal :open="!!viewing" title="Visit details" @close="viewing = null"><visit-details v-if="viewing" :apt="viewing"></visit-details></app-modal>
  </div>
</template>

<script>
// A patient's appointments with actions: reschedule/cancel upcoming ones, pay or view finished ones.
import { ref } from 'vue'
import { api } from '../lib/api.js'
import { fmtDate, inr } from '../lib/format.js'
import { toast, toastError } from '../lib/store.js'
import AppModal from './AppModal.vue'
import AppointmentRow from './AppointmentRow.vue'
import ConfirmModal from './ConfirmModal.vue'
import PaymentModal from './PaymentModal.vue'
import VisitDetails from './VisitDetails.vue'
import EmptyState from './EmptyState.vue'

export default {
  components: { AppModal, AppointmentRow, ConfirmModal, PaymentModal, VisitDetails, EmptyState },
  props: { items: { type: Array, default: () => [] }, emptyIcon: { type: String, default: 'bi-calendar-x' }, emptyTitle: String, emptyText: String },
  emits: ['changed'],
  setup(props, { emit }) {
    const paying = ref(null); const cancelling = ref(null); const viewing = ref(null); const busy = ref(false)
    async function cancel() {
      busy.value = true
      try { await api.post('/api/patient/appointments/' + cancelling.value.id + '/cancel'); toast('Appointment cancelled.'); cancelling.value = null; emit('changed') } catch (e) { toastError(e) } finally { busy.value = false }
    }
    const paid = () => { paying.value = null; emit('changed') }
    return { paying, cancelling, viewing, busy, cancel, paid, fmtDate, inr }
  },
}
</script>
