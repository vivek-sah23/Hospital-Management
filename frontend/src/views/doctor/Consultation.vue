<template>
  <div>
    <RouterLink to="/doctor/appointments" class="small text-secondary"><i class="bi bi-arrow-left me-1" />Appointments</RouterLink>
    <SkeletonBlock v-if="!apt" height="20rem" class="mt-3" />
    <div v-else class="row g-4 mt-1">
      <div class="col-lg-4 d-grid gap-4 align-content-start">
        <div class="app-card p-4">
          <div class="d-flex align-items-center gap-3">
            <UserAvatar :name="apt.patient.full_name" size="3.5rem" />
            <div class="min-w-0"><h1 class="h5 fw-bold mb-0 text-truncate">{{ apt.patient.full_name }}</h1><div class="small text-secondary">{{ [apt.patient.age && `${apt.patient.age} yrs`, apt.patient.gender].filter(Boolean).join(' · ') }}</div></div>
          </div>
          <div class="d-grid gap-2 mt-3 small">
            <div class="kv"><i class="bi bi-calendar3" /><span>{{ fmtDate(apt.date, { weekday: 'long', day: 'numeric', month: 'long' }) }}</span></div>
            <div class="kv"><i class="bi bi-clock" /><span>{{ apt.slot_label }} ({{ apt.slot_range }})</span></div>
            <div v-if="apt.patient.phone" class="kv"><i class="bi bi-telephone" /><span>{{ apt.patient.phone }}</span></div>
            <div v-if="apt.reason" class="kv"><i class="bi bi-chat-left-text" /><span>{{ apt.reason }}</span></div>
          </div>
          <div class="d-flex justify-content-between align-items-center mt-3"><StatusBadge :status="apt.status" /><span v-if="apt.payment" class="small text-success-emphasis"><i class="bi bi-check2-circle" /> Paid</span></div>
          <RouterLink :to="`/doctor/patients/${apt.patient.id}`" class="btn btn-outline-secondary w-100 mt-3"><i class="bi bi-clock-history" />Full patient history</RouterLink>
        </div>
      </div>
      <div class="col-lg-8">
        <div class="app-card">
          <div class="app-card-header"><div><h2 class="app-card-title">{{ editable ? 'Consultation notes' : 'Visit record' }}</h2><p class="app-card-sub">{{ editable ? 'Diagnosis is required to mark the visit as completed.' : 'This visit is closed.' }}</p></div></div>
          <div class="app-card-body">
            <form v-if="editable" novalidate class="d-grid gap-3" @submit.prevent="submit('complete')">
              <div><label class="form-label" for="dg">Diagnosis</label><input id="dg" v-model="f.diagnosis" class="form-control" :class="{ 'is-invalid': diagErr }" placeholder="e.g. Viral fever" /><div class="invalid-feedback">{{ diagErr }}</div></div>
              <div><label class="form-label" for="rx">Prescription</label><textarea id="rx" v-model="f.prescription" rows="3" class="form-control" placeholder="Medicine, dose and duration, one per line" /></div>
              <div><label class="form-label" for="nt">Notes</label><textarea id="nt" v-model="f.notes" rows="3" class="form-control" placeholder="Observations, advice, tests ordered" /></div>
              <div class="col-md-6"><label class="form-label" for="nv">Next visit <span class="text-secondary fw-normal">(optional)</span></label><input id="nv" v-model="f.next_visit" type="date" :min="tomorrow" class="form-control" /></div>
              <div class="d-flex flex-column-reverse flex-sm-row justify-content-between gap-2 pt-2 border-top">
                <button type="button" class="btn btn-ghost text-danger-emphasis" @click="cancelOpen = true"><i class="bi bi-x-circle" />Cancel visit</button>
                <button class="btn btn-primary px-4" :disabled="busy"><span v-if="busy" class="spinner-border spinner-border-sm" /><i v-else class="bi bi-check2-circle" />Complete visit</button>
              </div>
            </form>
            <VisitDetails v-else :apt="apt" />
          </div>
        </div>
      </div>
    </div>
    <ConfirmModal :open="cancelOpen" title="Cancel this visit?" confirm-label="Cancel visit" danger :loading="busy" @close="cancelOpen = false" @confirm="submit('cancel')">The patient will be notified and the slot opens up again.</ConfirmModal>
  </div>
</template>

<script setup>
import { computed, reactive, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import ConfirmModal from '@/components/ConfirmModal.vue'
import SkeletonBlock from '@/components/SkeletonBlock.vue'
import StatusBadge from '@/components/StatusBadge.vue'
import UserAvatar from '@/components/UserAvatar.vue'
import VisitDetails from '@/components/VisitDetails.vue'
import { api } from '@/lib/api'
import { fmtDate, isoDate } from '@/lib/format'
import { toast, toastError } from '@/lib/store'
import { useFetch } from '@/lib/useFetch'

const route = useRoute()
const { data: apt } = useFetch(() => `/api/doctor/appointments/${route.params.id}`)
const editable = computed(() => apt.value?.status === 'booked')
const f = reactive({ diagnosis: '', prescription: '', notes: '', next_visit: '' })
const diagErr = ref(''); const busy = ref(false); const cancelOpen = ref(false)
const tomorrow = (() => { const d = new Date(); d.setDate(d.getDate() + 1); return isoDate(d) })()
watch(apt, (a) => { if (a?.treatment) Object.assign(f, { ...a.treatment, next_visit: a.treatment.next_visit ?? '' }) })

async function submit(action) {
  diagErr.value = ''
  if (action === 'complete' && !f.diagnosis.trim()) { diagErr.value = 'Diagnosis is required to complete the visit.'; return }
  busy.value = true
  try {
    apt.value = await api.post(`/api/doctor/appointments/${apt.value.id}/treatment`, { action, ...f, next_visit: f.next_visit || null })
    toast(action === 'complete' ? 'Visit completed and saved to patient history.' : 'Visit cancelled.')
    cancelOpen.value = false
  } catch (e) { toastError(e) } finally { busy.value = false }
}
</script>

<style scoped>
.kv { display: flex; gap: 0.6rem; align-items: flex-start; padding: 0.5rem 0.65rem; border-radius: 0.55rem; background: var(--app-muted-bg); }
.kv i { color: var(--app-accent); }
</style>
