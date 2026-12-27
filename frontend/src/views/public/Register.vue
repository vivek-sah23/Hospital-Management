<template>
  <auth-layout side-title="Your health, organised." side-text="Create a free patient account and book your first visit today." :points="['Open slots for the next 7 days', 'A reminder on the day of your visit', 'Diagnosis and prescriptions saved to your history']">
    <h1 class="h3 mb-1">Create your account</h1>
    <p class="text-secondary mb-4">It takes less than a minute.</p>
    <form novalidate class="row g-3" @submit.prevent="submit">
      <div class="col-12"><label class="form-label" for="r-n">Full name</label><input id="r-n" v-model="f.full_name" class="form-control" :class="{ 'is-invalid': err.full_name }" autocomplete="name" /><div class="invalid-feedback">{{ err.full_name }}</div></div>
      <div class="col-12"><label class="form-label" for="r-u">Username</label><input id="r-u" v-model.trim="f.username" class="form-control" :class="{ 'is-invalid': err.username }" autocomplete="username" /><div class="invalid-feedback">{{ err.username }}</div><div v-if="!err.username" class="form-text">3–30 letters, digits, dot or underscore.</div></div>
      <div class="col-sm-6"><label class="form-label" for="r-p">Password</label><input id="r-p" v-model="f.password" type="password" class="form-control" :class="{ 'is-invalid': err.password }" autocomplete="new-password" /><div class="invalid-feedback">{{ err.password }}</div>
        <div class="d-grid gap-1 mt-2" style="grid-template-columns: repeat(4, 1fr)"><span v-for="i in 4" :key="i" style="height: 3px; border-radius: 2px" :style="{ background: strength >= i ? strengthColor : 'var(--border)' }"></span></div>
      </div>
      <div class="col-sm-6"><label class="form-label" for="r-c">Confirm password</label><input id="r-c" v-model="f.confirm_password" type="password" class="form-control" :class="{ 'is-invalid': err.confirm_password }" autocomplete="new-password" /><div class="invalid-feedback">{{ err.confirm_password }}</div></div>
      <div class="col-5"><label class="form-label" for="r-a">Age</label><input id="r-a" v-model.number="f.age" type="number" min="0" max="130" class="form-control" :class="{ 'is-invalid': err.age }" /><div class="invalid-feedback">{{ err.age }}</div></div>
      <div class="col-7"><label class="form-label" for="r-g">Gender</label><select id="r-g" v-model="f.gender" class="form-select"><option :value="null">Prefer not to say</option><option value="male">Male</option><option value="female">Female</option><option value="other">Other</option></select></div>
      <div class="col-sm-6"><label class="form-label" for="r-ph">Phone <span class="text-secondary fw-normal">(optional)</span></label><input id="r-ph" v-model="f.phone" class="form-control" :class="{ 'is-invalid': err.phone }" autocomplete="tel" /><div class="invalid-feedback">{{ err.phone }}</div></div>
      <div class="col-sm-6"><label class="form-label" for="r-e">Email <span class="text-secondary fw-normal">(optional)</span></label><input id="r-e" v-model="f.email" type="email" class="form-control" :class="{ 'is-invalid': err.email }" autocomplete="email" /><div class="invalid-feedback">{{ err.email }}</div></div>
      <div class="col-12 pt-1"><button type="submit" class="btn btn-primary w-100" :disabled="busy"><span v-if="busy" class="spinner-border spinner-border-sm"></span>Create account</button></div>
    </form>
    <p class="text-center small text-secondary mt-4 mb-0">Already registered? <router-link to="/login" class="fw-semibold">Log in</router-link></p>
  </auth-layout>
</template>

<script>
import { computed, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '../../lib/api.js'
import { toast } from '../../lib/store.js'
import AuthLayout from './AuthLayout.vue'

export default {
  components: { AuthLayout },
  setup() {
    const router = useRouter()
    const f = reactive({ full_name: '', username: '', password: '', confirm_password: '', age: null, gender: null, phone: '', email: '' })
    const err = reactive({}); const busy = ref(false)
    const strength = computed(() => { const p = f.password; return !p ? 0 : [p.length >= 6, p.length >= 10, /[A-Z]/.test(p) && /[a-z]/.test(p), /\d|[^\w]/.test(p)].filter(Boolean).length })
    const strengthColor = computed(() => ['var(--red)', 'var(--red)', 'var(--amber)', 'var(--green)', 'var(--accent)'][strength.value])
    function validate() {
      Object.keys(err).forEach((k) => delete err[k])
      if (f.full_name.trim().length < 2) err.full_name = 'Enter your full name.'
      if (!/^[A-Za-z0-9_.]{3,30}$/.test(f.username)) err.username = 'Use 3–30 letters, digits, dot or underscore.'
      if (f.password.length < 6) err.password = 'At least 6 characters.'
      if (f.password !== f.confirm_password) err.confirm_password = 'Passwords do not match.'
      if (f.age !== null && f.age !== '' && !(f.age >= 0 && f.age <= 130)) err.age = '0 to 130.'
      if (f.phone && !/^[0-9+\- ]{7,20}$/.test(f.phone)) err.phone = 'Enter a valid phone number.'
      if (f.email && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(f.email)) err.email = 'Enter a valid email.'
      return !Object.keys(err).length
    }
    async function submit() {
      if (!validate()) return
      busy.value = true
      try {
        const r = await api.post('/api/auth/register', { ...f, age: f.age === '' ? null : f.age, phone: f.phone || null, email: f.email || null })
        toast(r.message); router.push('/login')
      } catch (e) { if (e.field) err[e.field] = e.message; else toast(e.message, 'danger') } finally { busy.value = false }
    }
    return { f, err, busy, strength, strengthColor, submit }
  },
}
</script>
