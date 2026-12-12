<template>
  <app-modal :open="open" :title="doctor ? 'Edit doctor' : 'Add a doctor'" :subtitle="doctor ? '@' + doctor.username : 'Creates a login the doctor can use right away.'" width="600px" @close="$emit('close')">
    <form id="docForm" novalidate class="row g-3" @submit.prevent="submit">
      <div class="col-md-6"><label class="form-label" for="df-n">Full name</label><input id="df-n" v-model="f.full_name" class="form-control" :class="{ 'is-invalid': err.full_name }" placeholder="Dr. Asha Rao" /><div class="invalid-feedback">{{ err.full_name }}</div></div>
      <div class="col-md-6"><label class="form-label" for="df-s">Specialization</label><input id="df-s" v-model="f.specialization" class="form-control" :class="{ 'is-invalid': err.specialization }" placeholder="Cardiologist" /><div class="invalid-feedback">{{ err.specialization }}</div></div>
      <div class="col-md-6"><label class="form-label" for="df-d">Department</label><select id="df-d" v-model="f.department_id" class="form-select"><option :value="null">None</option><option v-for="d in departments" :key="d.id" :value="d.id">{{ d.name }}</option></select></div>
      <div class="col-6 col-md-3"><label class="form-label" for="df-x">Experience</label><input id="df-x" v-model.number="f.experience_years" type="number" min="0" max="70" class="form-control" :class="{ 'is-invalid': err.experience_years }" /><div class="invalid-feedback">{{ err.experience_years }}</div></div>
      <div class="col-6 col-md-3"><label class="form-label" for="df-f">Fee (₹)</label><input id="df-f" v-model.number="f.consultation_fee" type="number" min="0" class="form-control" :class="{ 'is-invalid': err.consultation_fee }" /><div class="invalid-feedback">{{ err.consultation_fee }}</div></div>
      <div class="col-12"><label class="form-label" for="df-q">Qualification</label><input id="df-q" v-model="f.qualification" class="form-control" placeholder="MBBS, MD" /></div>
      <div class="col-12"><label class="form-label" for="df-b">Short bio</label><textarea id="df-b" v-model="f.bio" rows="2" class="form-control"></textarea></div>
      <template v-if="!doctor">
        <div class="col-12"><div class="label-xs pt-2">Login details</div></div>
        <div class="col-md-4"><label class="form-label" for="df-u">Username</label><input id="df-u" v-model="f.username" class="form-control" :class="{ 'is-invalid': err.username }" autocomplete="off" /><div class="invalid-feedback">{{ err.username }}</div></div>
        <div class="col-md-4"><label class="form-label" for="df-p">Password</label><input id="df-p" v-model="f.password" type="password" class="form-control" :class="{ 'is-invalid': err.password }" autocomplete="new-password" /><div class="invalid-feedback">{{ err.password }}</div></div>
        <div class="col-md-4"><label class="form-label" for="df-c">Confirm</label><input id="df-c" v-model="f.confirm_password" type="password" class="form-control" :class="{ 'is-invalid': err.confirm_password }" autocomplete="new-password" /><div class="invalid-feedback">{{ err.confirm_password }}</div></div>
      </template>
    </form>
    <template #footer>
      <button type="button" class="btn btn-secondary" @click="$emit('close')">Cancel</button>
      <button class="btn btn-primary" type="submit" form="docForm" :disabled="busy"><span v-if="busy" class="spinner-border spinner-border-sm"></span>{{ doctor ? 'Save changes' : 'Add doctor' }}</button>
    </template>
  </app-modal>
</template>

<script>
// Add or edit a doctor (admin).
import { reactive, ref, watch } from 'vue'
import { api } from '../lib/api.js'
import { toast, toastError } from '../lib/store.js'
import AppModal from './AppModal.vue'

export default {
  components: { AppModal },
  props: { open: Boolean, doctor: Object, departments: { type: Array, default: () => [] } },
  emits: ['close', 'saved'],
  setup(props, { emit }) {
    const blank = () => ({ full_name: '', specialization: '', department_id: null, experience_years: 0, consultation_fee: 500, qualification: '', bio: '', username: '', password: '', confirm_password: '' })
    const f = reactive(blank())
    const err = reactive({})
    const busy = ref(false)
    const clearErr = () => Object.keys(err).forEach((k) => delete err[k])
    watch(() => props.open, (o) => {
      if (!o) return
      clearErr()
      Object.assign(f, blank(), props.doctor ? { ...props.doctor, qualification: props.doctor.qualification || '', bio: props.doctor.bio || '' } : {})
    })
    function validate() {
      clearErr()
      if (f.full_name.trim().length < 2) err.full_name = 'Enter the full name.'
      if (f.specialization.trim().length < 2) err.specialization = 'Enter a specialization.'
      if (!(f.experience_years >= 0 && f.experience_years <= 70)) err.experience_years = '0 to 70.'
      if (!(f.consultation_fee >= 0)) err.consultation_fee = 'Enter a fee.'
      if (!props.doctor) {
        if (!/^[A-Za-z0-9_.]{3,30}$/.test(f.username)) err.username = '3–30 letters, digits, _ or .'
        if (f.password.length < 6) err.password = 'At least 6 characters.'
        if (f.password !== f.confirm_password) err.confirm_password = 'Passwords do not match.'
      }
      return !Object.keys(err).length
    }
    async function submit() {
      if (!validate()) return
      busy.value = true
      const base = { full_name: f.full_name, specialization: f.specialization, department_id: f.department_id, experience_years: f.experience_years, consultation_fee: f.consultation_fee, qualification: f.qualification || null, bio: f.bio || null }
      try {
        if (props.doctor) await api.put('/api/admin/doctors/' + props.doctor.id, base)
        else await api.post('/api/admin/doctors', { ...base, username: f.username, password: f.password, confirm_password: f.confirm_password })
        toast(props.doctor ? 'Doctor updated.' : 'Doctor added. They can log in now.')
        emit('saved')
      } catch (e) { if (e.field) err[e.field] = e.message; toastError(e) } finally { busy.value = false }
    }
    return { f, err, busy, submit }
  },
}
</script>
