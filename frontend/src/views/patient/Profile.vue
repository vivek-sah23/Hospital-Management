<template>
  <div>
    <PageHeader title="My profile" text="Keep your contact details up to date so reminders reach you." />
    <div class="row g-4">
      <div class="col-lg-4">
        <div class="app-card p-4 text-center">
          <UserAvatar :name="f.full_name || auth.user.name" size="5rem" class="mx-auto" />
          <h2 class="h5 fw-bold mt-3 mb-0">{{ f.full_name }}</h2>
          <div class="small text-secondary">@{{ auth.user.username }} · Patient ID <span class="fw-num">#{{ data?.id }}</span></div>
          <div class="d-flex justify-content-center gap-2 mt-3 flex-wrap">
            <span v-if="f.blood_group" class="badge-status bg-danger-subtle text-danger-emphasis"><i class="bi bi-droplet-fill" />{{ f.blood_group }}</span>
            <span v-if="f.age" class="badge-status bg-primary-subtle text-primary-emphasis">{{ f.age }} yrs</span>
          </div>
        </div>
      </div>
      <div class="col-lg-8">
        <form class="app-card" novalidate @submit.prevent="save">
          <div class="app-card-header"><div><h2 class="app-card-title">Personal details</h2></div></div>
          <div class="app-card-body">
            <SkeletonBlock v-if="!data" height="16rem" />
            <PatientFields v-else v-model="f" :err="err" />
            <div class="d-flex justify-content-end mt-4"><button class="btn btn-primary" :disabled="busy || !data"><span v-if="busy" class="spinner-border spinner-border-sm" />Save changes</button></div>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref, watch } from 'vue'
import PageHeader from '@/components/PageHeader.vue'
import PatientFields from '@/components/PatientFields.vue'
import SkeletonBlock from '@/components/SkeletonBlock.vue'
import UserAvatar from '@/components/UserAvatar.vue'
import { api } from '@/lib/api'
import { auth, toast, toastError } from '@/lib/store'
import { useFetch } from '@/lib/useFetch'
import { validatePatient, patientBody } from '@/lib/patientForm'

const { data } = useFetch('/api/patient/profile')
const f = ref({}); const err = reactive({}); const busy = ref(false)
watch(data, (d) => { if (d) f.value = { ...d } })

async function save() {
  if (!validatePatient(f.value, err)) return
  busy.value = true
  try { const r = await api.put('/api/patient/profile', patientBody(f.value)); f.value = { ...r }; auth.user.name = r.full_name; toast('Profile updated.') } catch (e) { if (e.field) err[e.field] = e.message; toastError(e) } finally { busy.value = false }
}
</script>
