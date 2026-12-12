<template>
  <div>
    <page-header title="Profile" text="Keep your details up to date so reminders reach you."></page-header>
    <section class="panel" style="max-width: 760px">
      <div class="panel-head">
        <div class="person">
          <user-avatar :name="(f && f.full_name) || auth.user.name" size="2.75rem"></user-avatar>
          <div class="min-w-0"><div class="person-name">{{ (f && f.full_name) || auth.user.name }}</div><div class="person-sub">@{{ auth.user.username }}<span v-if="data"> · Patient ID #{{ data.id }}</span></div></div>
        </div>
        <span v-if="f && f.blood_group" class="badge-dot plain tone-red"><i class="bi bi-droplet-fill"></i>{{ f.blood_group }}</span>
      </div>
      <form novalidate @submit.prevent="save">
        <div class="panel-body">
          <skeleton v-if="!f" height="2.5rem" :rows="4"></skeleton>
          <patient-fields v-else :model-value="f" :err="err"></patient-fields>
        </div>
        <div class="panel-foot d-flex justify-content-end"><button type="submit" class="btn btn-primary" :disabled="busy || !f"><span v-if="busy" class="spinner-border spinner-border-sm"></span>Save changes</button></div>
      </form>
    </section>
  </div>
</template>

<script>
import { reactive, ref, watch } from 'vue'
import PatientFields from '../../components/PatientFields.vue'
import PageHeader from '../../components/PageHeader.vue'
import Skeleton from '../../components/SkeletonBlock.vue'
import UserAvatar from '../../components/UserAvatar.vue'
import { api } from '../../lib/api.js'
import { patientBody, validatePatient } from '../../lib/patientForm.js'
import { auth, toast, toastError } from '../../lib/store.js'
import { useFetch } from '../../lib/useFetch.js'

export default {
  components: { PatientFields, PageHeader, Skeleton, UserAvatar },
  setup() {
    const { data } = useFetch('/api/patient/profile')
    const f = ref(null); const err = reactive({}); const busy = ref(false)
    watch(data, (d) => { if (d) f.value = reactive({ ...d }) })
    async function save() {
      if (!validatePatient(f.value, err)) return
      busy.value = true
      try { const r = await api.put('/api/patient/profile', patientBody(f.value)); f.value = reactive({ ...r }); auth.user.name = r.full_name; toast('Profile updated.') } catch (e) { if (e.field) err[e.field] = e.message; toastError(e) } finally { busy.value = false }
    }
    return { data, f, err, busy, save, auth }
  },
}
</script>
