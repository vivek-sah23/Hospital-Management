<template>
  <div>
    <EmptyState v-if="!items.length" :icon="emptyIcon" :title="emptyTitle" :text="emptyText"><slot name="empty" /></EmptyState>
    <AppointmentRow v-for="a in items" :key="a.id" :apt="a" show-doctor>
      <template v-if="a.status === 'booked'">
        <RouterLink class="btn btn-sm btn-outline-secondary" :to="`/patient/doctors/${a.doctor.id}?reschedule=${a.id}`"><i class="bi bi-arrow-repeat" />Reschedule</RouterLink>
        <button class="btn btn-sm btn-ghost text-danger-emphasis" @click="cancelling = a">Cancel</button>
      </template>
      <template v-else>
        <button v-if="a.status === 'completed' && !a.payment" class="btn btn-sm btn-soft" @click="paying = a"><i class="bi bi-credit-card" />Pay {{ inr(a.doctor.consultation_fee) }}</button>
        <button class="btn btn-sm btn-ghost" @click="viewing = a">Details <i class="bi bi-chevron-right" /></button>
      </template>
    </AppointmentRow>

    <PaymentModal :apt="paying" @close="paying = null" @paid="paying = null; $emit('changed')" />
    <ConfirmModal :open="!!cancelling" title="Cancel this appointment?" confirm-label="Yes, cancel" danger :loading="busy" @close="cancelling = null" @confirm="cancel">
      {{ cancelling?.doctor.full_name }} on {{ cancelling && fmtDate(cancelling.date) }} ({{ cancelling?.slot_label }}). The slot will be released for other patients.
    </ConfirmModal>
    <AppModal :open="!!viewing" title="Visit details" @close="viewing = null"><VisitDetails v-if="viewing" :apt="viewing" /></AppModal>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { api } from '@/lib/api'
import { fmtDate, inr } from '@/lib/format'
import { toast, toastError } from '@/lib/store'
import AppModal from './AppModal.vue'
import AppointmentRow from './AppointmentRow.vue'
import ConfirmModal from './ConfirmModal.vue'
import EmptyState from './EmptyState.vue'
import PaymentModal from './PaymentModal.vue'
import VisitDetails from './VisitDetails.vue'

defineProps({ items: { type: Array, default: () => [] }, emptyIcon: { type: String, default: 'bi-calendar-x' }, emptyTitle: String, emptyText: String })
const emit = defineEmits(['changed'])
const paying = ref(null); const cancelling = ref(null); const viewing = ref(null); const busy = ref(false)

async function cancel() {
  busy.value = true
  try { await api.post(`/api/patient/appointments/${cancelling.value.id}/cancel`); toast('Appointment cancelled.'); cancelling.value = null; emit('changed') } catch (e) { toastError(e) } finally { busy.value = false }
}
</script>
