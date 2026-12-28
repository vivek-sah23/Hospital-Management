<template>
  <div>
    <router-link :to="rescheduleId ? '/patient/appointments' : '/patient/doctors'" class="back-link"><i class="bi bi-arrow-left"></i>{{ rescheduleId ? 'My appointments' : 'All doctors' }}</router-link>
    <skeleton v-if="loading && !data" height="14rem"></skeleton>
    <empty-state v-else-if="error" icon="bi-exclamation-triangle" title="Could not load doctor" :text="error.message"></empty-state>
    <template v-else-if="data">
      <div class="d-flex flex-wrap gap-3 align-items-center mb-4">
        <user-avatar :name="d.full_name" size="3.5rem"></user-avatar>
        <div class="min-w-0 flex-grow-1">
          <h1 class="h3 mb-1">{{ d.full_name }}</h1>
          <div class="text-secondary">{{ d.specialization }}<span v-if="d.department"> · {{ d.department }}</span></div>
        </div>
        <span v-if="rescheduleId" class="badge-dot tone-amber">Rescheduling</span>
      </div>
      <div class="row g-4">
        <div class="col-lg-8 order-lg-2">
          <section class="panel">
            <div class="panel-head"><div><h2>{{ rescheduleId ? 'Pick a new time' : 'Choose a time' }}</h2><p class="section-sub">Next 7 days</p></div></div>
            <div class="panel-body"><slot-picker v-model="pick" :week="data.week" :locked="busy"></slot-picker></div>
            <form class="panel-foot" @submit.prevent="confirm">
              <div v-if="!rescheduleId" class="mb-3">
                <label class="form-label" for="reason">Reason for visit <span class="text-secondary fw-normal">(optional)</span></label>
                <input id="reason" v-model="reason" :disabled="busy" maxlength="255" class="form-control" placeholder="e.g. chest pain for two days, follow-up" />
              </div>
              <div class="d-flex flex-column flex-sm-row align-items-sm-center gap-3">
                <div class="flex-grow-1 small">
                  <template v-if="pick"><i class="bi bi-calendar-check text-accent me-1"></i><b class="text-strong">{{ relativeDay(pick.date) }}, {{ pick.label }}</b> <span class="text-secondary">({{ pick.range }})</span></template>
                  <span v-else class="text-secondary">Select an available slot above.</span>
                </div>
                <button type="submit" class="btn btn-primary" :disabled="!pick || busy" :aria-busy="busy"><span v-if="busy" class="spinner-border spinner-border-sm" aria-hidden="true"></span>{{ busy ? (rescheduleId ? 'Saving new time…' : 'Booking…') : (rescheduleId ? 'Confirm new time' : 'Confirm booking') }}</button>
              </div>
            </form>
          </section>
        </div>
        <div class="col-lg-4 order-lg-1">
          <section class="panel">
            <div class="panel-head"><h2>About</h2></div>
            <div class="panel-body">
              <dl class="mb-0">
                <div class="kv"><dt>Experience</dt><dd class="num">{{ d.experience_years }} years</dd></div>
                <div v-if="d.qualification" class="kv"><dt>Qualification</dt><dd>{{ d.qualification }}</dd></div>
                <div class="kv"><dt>Consultation fee</dt><dd class="num">{{ inr(d.consultation_fee) }}</dd></div>
                <div class="kv"><dt>Payment</dt><dd>After the visit</dd></div>
              </dl>
              <p v-if="d.bio" class="small text-2 mt-3 mb-0">{{ d.bio }}</p>
            </div>
          </section>
        </div>
      </div>
    </template>
  </div>
</template>

<script>
import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import SlotPicker from '../../components/SlotPicker.vue'
import EmptyState from '../../components/EmptyState.vue'
import Skeleton from '../../components/SkeletonBlock.vue'
import UserAvatar from '../../components/UserAvatar.vue'
import { api, qs } from '../../lib/api.js'
import { inr, relativeDay } from '../../lib/format.js'
import { toast, toastError } from '../../lib/store.js'
import { useFetch } from '../../lib/useFetch.js'

export default {
  components: { SlotPicker, EmptyState, Skeleton, UserAvatar },
  setup() {
    const route = useRoute(); const router = useRouter()
    const rescheduleId = route.query.reschedule
    const { data, loading, error, reload } = useFetch(() => '/api/doctors/' + route.params.id + qs({ exclude_appointment: rescheduleId }))
    const d = computed(() => data.value.doctor)
    const pick = ref(null); const reason = ref(''); const busy = ref(false)
    async function confirm() {
      busy.value = true
      try {
        if (rescheduleId) {
          await api.post('/api/patient/appointments/' + rescheduleId + '/reschedule', { date: pick.value.date, slot: pick.value.slot })
          toast('Appointment rescheduled.')
        } else {
          await api.post('/api/patient/appointments', { doctor_id: d.value.id, date: pick.value.date, slot: pick.value.slot, reason: reason.value || null })
          toast('Booked with ' + d.value.full_name + '. You will get a reminder on the day.')
        }
        router.push('/patient/appointments')
      } catch (e) { toastError(e); pick.value = null; reload() } finally { busy.value = false }
    }
    return { rescheduleId, data, loading, error, d, pick, reason, busy, confirm, inr, relativeDay }
  },
}
</script>
