<template>
  <div>
    <RouterLink :to="rescheduleId ? '/patient/appointments' : '/patient/doctors'" class="small text-secondary"><i class="bi bi-arrow-left me-1" />{{ rescheduleId ? 'My appointments' : 'All doctors' }}</RouterLink>
    <div v-if="loading && !data" class="row g-4 mt-1"><div class="col-lg-4"><SkeletonBlock height="18rem" /></div><div class="col-lg-8"><SkeletonBlock height="18rem" /></div></div>
    <EmptyState v-else-if="error" icon="bi-exclamation-triangle" title="Could not load doctor" :text="error.message" />
    <div v-else-if="data" class="row g-4 mt-1">
      <div class="col-lg-4">
        <div class="app-card overflow-hidden">
          <div class="doc-banner" />
          <div class="px-4 pb-4" style="margin-top: -2.5rem">
            <UserAvatar :name="d.full_name" size="5rem" class="ring" />
            <h1 class="h4 fw-bold mt-3 mb-0">{{ d.full_name }}</h1>
            <div class="text-accent fw-medium">{{ d.specialization }}</div>
            <div class="d-grid gap-2 mt-3 small">
              <div class="kv"><i class="bi bi-briefcase" /><span>Experience</span><b class="fw-num">{{ d.experience_years }} years</b></div>
              <div v-if="d.department" class="kv"><i class="bi" :class="deptIcon(d.department)" /><span>Department</span><b>{{ d.department }}</b></div>
              <div v-if="d.qualification" class="kv"><i class="bi bi-mortarboard" /><span>Qualification</span><b>{{ d.qualification }}</b></div>
              <div class="kv"><i class="bi bi-currency-rupee" /><span>Consultation fee</span><b class="fw-num">{{ inr(d.consultation_fee) }}</b></div>
            </div>
            <p v-if="d.bio" class="small text-secondary mt-3 mb-0">{{ d.bio }}</p>
          </div>
        </div>
      </div>
      <div class="col-lg-8">
        <div class="app-card">
          <div class="app-card-header">
            <div><h2 class="app-card-title">{{ rescheduleId ? 'Pick a new slot' : 'Choose a slot' }}</h2><p class="app-card-sub">Next 7 days · morning 08:00–12:00, evening 16:00–21:00</p></div>
            <span v-if="rescheduleId" class="badge-status bg-warning-subtle text-warning-emphasis">Rescheduling</span>
          </div>
          <div class="app-card-body">
            <SlotPicker v-model="pick" :week="data.week" />
            <form class="mt-4 pt-3 border-top" @submit.prevent="confirm">
              <div v-if="!rescheduleId" class="mb-3">
                <label class="form-label" for="reason">Reason for visit <span class="text-secondary fw-normal">(optional)</span></label>
                <input id="reason" v-model="reason" maxlength="255" class="form-control" placeholder="e.g. chest pain for two days, follow-up" />
              </div>
              <div class="d-flex flex-column flex-sm-row align-items-sm-center gap-3">
                <div class="flex-grow-1 small">
                  <template v-if="pick"><i class="bi bi-calendar-check text-accent me-1" />You picked <b class="text-body-emphasis">{{ relativeDay(pick.date) }}, {{ pick.label }}</b> ({{ pick.range }})</template>
                  <span v-else class="text-secondary">Select an available slot above.</span>
                </div>
                <button class="btn btn-primary px-4" :disabled="!pick || busy"><span v-if="busy" class="spinner-border spinner-border-sm" />{{ rescheduleId ? 'Confirm new time' : 'Confirm booking' }}</button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import EmptyState from '@/components/EmptyState.vue'
import SkeletonBlock from '@/components/SkeletonBlock.vue'
import SlotPicker from '@/components/SlotPicker.vue'
import UserAvatar from '@/components/UserAvatar.vue'
import { api, qs } from '@/lib/api'
import { deptIcon, inr, relativeDay } from '@/lib/format'
import { toast, toastError } from '@/lib/store'
import { useFetch } from '@/lib/useFetch'

const route = useRoute(); const router = useRouter()
const rescheduleId = route.query.reschedule
const { data, loading, error, reload } = useFetch(() => `/api/doctors/${route.params.id}${qs({ exclude_appointment: rescheduleId })}`)
const d = computed(() => data.value.doctor)
const pick = ref(null); const reason = ref(''); const busy = ref(false)

async function confirm() {
  busy.value = true
  try {
    if (rescheduleId) {
      await api.post(`/api/patient/appointments/${rescheduleId}/reschedule`, { date: pick.value.date, slot: pick.value.slot })
      toast('Appointment rescheduled.')
    } else {
      await api.post('/api/patient/appointments', { doctor_id: d.value.id, date: pick.value.date, slot: pick.value.slot, reason: reason.value || null })
      toast(`Booked with ${d.value.full_name}. You will get a reminder on the day.`)
    }
    router.push('/patient/appointments')
  } catch (e) { toastError(e); pick.value = null; reload() } finally { busy.value = false }
}
</script>

<style scoped>
.doc-banner { height: 5.5rem; background: var(--app-hero); }
.ring { box-shadow: 0 0 0 4px var(--app-card); }
.kv { display: grid; grid-template-columns: 1.25rem 1fr auto; gap: 0.5rem; align-items: center; padding: 0.5rem 0.65rem; border-radius: 0.55rem; background: var(--app-muted-bg); }
.kv i { color: var(--app-accent); }
.kv span { color: var(--bs-secondary-color); }
.kv b { color: var(--bs-emphasis-color); font-weight: 600; }
</style>
