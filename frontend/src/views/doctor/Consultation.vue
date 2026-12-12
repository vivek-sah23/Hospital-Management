<template>
  <div>
    <router-link to="/doctor/appointments" class="back-link"><i class="bi bi-arrow-left"></i>Appointments</router-link>
    <empty-state v-if="error" icon="bi-exclamation-triangle" title="Could not open this visit" :text="error.message"></empty-state>
    <skeleton v-else-if="!apt" height="14rem"></skeleton>
    <template v-else>
      <div class="d-flex flex-wrap gap-3 align-items-center mb-4">
        <user-avatar :name="apt.patient.full_name" size="3.25rem"></user-avatar>
        <div class="min-w-0 flex-grow-1">
          <h1 class="h3 mb-1">{{ apt.patient.full_name }}</h1>
          <div class="text-secondary small">{{ [apt.patient.age && apt.patient.age + ' yrs', apt.patient.gender, apt.patient.phone].filter(Boolean).join(' · ') }}</div>
        </div>
        <status-badge :status="apt.status"></status-badge>
        <router-link :to="'/doctor/patients/' + apt.patient.id" class="btn btn-secondary"><i class="bi bi-clock-history"></i>Patient history</router-link>
      </div>
      <div class="row g-4">
        <div class="col-lg-8">
          <section class="panel">
            <div class="panel-head"><div><h2>{{ editable ? 'Consultation notes' : 'Visit record' }}</h2><p class="section-sub">{{ editable ? 'A diagnosis is needed to complete the visit.' : 'This visit is closed.' }}</p></div></div>
            <form v-if="editable" novalidate @submit.prevent="submit('complete')">
              <div class="panel-body d-grid gap-3">
                <div><label class="form-label" for="dg">Diagnosis</label><input id="dg" v-model="f.diagnosis" class="form-control" :class="{ 'is-invalid': diagErr }" placeholder="e.g. Viral fever" /><div class="invalid-feedback">{{ diagErr }}</div></div>
                <div><label class="form-label" for="rx">Prescription</label><textarea id="rx" v-model="f.prescription" rows="3" class="form-control" placeholder="Medicine, dose and duration, one per line"></textarea></div>
                <div><label class="form-label" for="nt">Notes</label><textarea id="nt" v-model="f.notes" rows="3" class="form-control" placeholder="Observations, advice, tests ordered"></textarea></div>
                <div style="max-width: 16rem"><label class="form-label" for="nv">Next visit <span class="text-secondary fw-normal">(optional)</span></label><input id="nv" v-model="f.next_visit" type="date" :min="tomorrow" class="form-control" /></div>
              </div>
              <div class="panel-foot d-flex flex-column-reverse flex-sm-row justify-content-between gap-2">
                <button type="button" class="btn btn-danger-ghost" @click="cancelOpen = true">Cancel visit</button>
                <button type="submit" class="btn btn-primary" :disabled="busy"><span v-if="busy" class="spinner-border spinner-border-sm"></span><i v-else class="bi bi-check2"></i>Complete visit</button>
              </div>
            </form>
            <div v-else class="panel-body"><visit-details :apt="apt"></visit-details></div>
          </section>
        </div>
        <div class="col-lg-4">
          <section class="panel">
            <div class="panel-head"><h2>Appointment</h2></div>
            <div class="panel-body">
              <dl class="mb-0">
                <div class="kv"><dt>Date</dt><dd>{{ fmtDate(apt.date, { weekday: 'short', day: 'numeric', month: 'short' }) }}</dd></div>
                <div class="kv"><dt>Time</dt><dd>{{ apt.slot_label }} <span class="text-secondary fw-normal">{{ apt.slot_range }}</span></dd></div>
                <div class="kv"><dt>Reason</dt><dd>{{ apt.reason || '—' }}</dd></div>
                <div class="kv"><dt>Payment</dt><dd>{{ apt.payment ? 'Paid' : 'Not paid' }}</dd></div>
              </dl>
            </div>
          </section>
        </div>
      </div>
    </template>
    <confirm-modal :open="cancelOpen" title="Cancel this visit?" confirm-label="Cancel visit" danger :loading="busy" @close="cancelOpen = false" @confirm="submit('cancel')">The patient will see it as cancelled and the slot opens up again.</confirm-modal>
  </div>
</template>

<script>
import { computed, reactive, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import ConfirmModal from '../../components/ConfirmModal.vue'
import VisitDetails from '../../components/VisitDetails.vue'
import EmptyState from '../../components/EmptyState.vue'
import Skeleton from '../../components/SkeletonBlock.vue'
import StatusBadge from '../../components/StatusBadge.vue'
import UserAvatar from '../../components/UserAvatar.vue'
import { api } from '../../lib/api.js'
import { fmtDate, isoDate } from '../../lib/format.js'
import { toast, toastError } from '../../lib/store.js'
import { useFetch } from '../../lib/useFetch.js'

export default {
  components: { ConfirmModal, VisitDetails, EmptyState, Skeleton, StatusBadge, UserAvatar },
  setup() {
    const route = useRoute()
    const { data: apt, error } = useFetch(() => '/api/doctor/appointments/' + route.params.id)
    const editable = computed(() => apt.value && apt.value.status === 'booked')
    const f = reactive({ diagnosis: '', prescription: '', notes: '', next_visit: '' })
    const diagErr = ref(''); const busy = ref(false); const cancelOpen = ref(false)
    const tomorrow = (() => { const d = new Date(); d.setDate(d.getDate() + 1); return isoDate(d) })()
    watch(apt, (a) => { if (a && a.treatment) Object.assign(f, { ...a.treatment, next_visit: a.treatment.next_visit || '' }) })
    async function submit(action) {
      diagErr.value = ''
      if (action === 'complete' && !f.diagnosis.trim()) { diagErr.value = 'Diagnosis is required to complete the visit.'; return }
      busy.value = true
      try {
        apt.value = await api.post('/api/doctor/appointments/' + apt.value.id + '/treatment', { action, ...f, next_visit: f.next_visit || null })
        toast(action === 'complete' ? 'Visit completed and saved to the patient history.' : 'Visit cancelled.')
        cancelOpen.value = false
      } catch (e) { toastError(e) } finally { busy.value = false }
    }
    return { apt, error, editable, f, diagErr, busy, cancelOpen, tomorrow, submit, fmtDate }
  },
}
</script>
