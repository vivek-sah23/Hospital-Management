<template>
  <AuthLayout side-title="Welcome back." side-text="Log in to manage appointments, consultations and records." :points="['Patients: book and track visits', 'Doctors: consultations and availability', 'Admins: staff, patients and reports']">
    <h1 class="h3 fw-bold mb-1">Log in</h1>
    <p class="text-secondary mb-4">Use the account you registered with, or one given by the admin.</p>
    <form novalidate class="d-grid gap-3" @submit.prevent="submit">
      <div>
        <label class="form-label" for="username">Username</label>
        <div class="input-icon"><i class="bi bi-person" /><input id="username" v-model.trim="f.username" class="form-control form-control-lg" :class="{ 'is-invalid': err.username }" autocomplete="username" autofocus /></div>
        <div v-if="err.username" class="invalid-feedback d-block">{{ err.username }}</div>
      </div>
      <div>
        <label class="form-label" for="password">Password</label>
        <div class="input-icon">
          <i class="bi bi-lock" />
          <input id="password" v-model="f.password" :type="show ? 'text' : 'password'" class="form-control form-control-lg pe-5" :class="{ 'is-invalid': err.password }" autocomplete="current-password" />
          <button type="button" class="btn btn-ghost btn-icon eye" :aria-label="show ? 'Hide password' : 'Show password'" @click="show = !show"><i class="bi" :class="show ? 'bi-eye-slash' : 'bi-eye'" /></button>
        </div>
        <div v-if="err.password" class="invalid-feedback d-block">{{ err.password }}</div>
      </div>
      <div v-if="error" class="alert alert-danger py-2 small mb-0"><i class="bi bi-exclamation-circle me-1" />{{ error }}</div>
      <button type="submit" class="btn btn-primary btn-lg" :disabled="busy"><span v-if="busy" class="spinner-border spinner-border-sm" />Log in</button>
    </form>
    <p class="text-center small text-secondary mt-4 mb-0">New here? <RouterLink to="/register" class="fw-semibold">Create a patient account</RouterLink></p>
    <details class="demo mt-4">
      <summary class="small text-secondary">Demo accounts</summary>
      <div class="d-grid gap-2 mt-2">
        <button v-for="d in demos" :key="d.u" type="button" class="btn btn-sm btn-outline-secondary justify-content-between" @click="fill(d)"><span><i class="bi me-1" :class="d.icon" />{{ d.role }}</span><code>{{ d.u }} / {{ d.p }}</code></button>
      </div>
    </details>
  </AuthLayout>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { homeFor, login } from '@/lib/store'
import AuthLayout from './AuthLayout.vue'

const router = useRouter(); const route = useRoute()
const f = reactive({ username: '', password: '' })
const err = reactive({}); const error = ref(''); const busy = ref(false); const show = ref(false)
const demos = [
  { role: 'Admin', u: 'admin', p: 'admin123', icon: 'bi-shield-check' },
  { role: 'Doctor', u: 'dr.aarav', p: 'doctor123', icon: 'bi-clipboard2-pulse' },
  { role: 'Patient', u: 'rahul', p: 'patient123', icon: 'bi-person-heart' },
]
const fill = (d) => { f.username = d.u; f.password = d.p }

async function submit() {
  error.value = ''; delete err.username; delete err.password
  if (!f.username) err.username = 'Enter your username.'
  if (!f.password) err.password = 'Enter your password.'
  if (err.username || err.password) return
  busy.value = true
  try {
    const r = await login(f.username, f.password)
    const next = route.query.next
    router.push(typeof next === 'string' && next.startsWith(`/${r.user.role}`) ? next : homeFor(r.user.role))
  } catch (e) { error.value = e.message } finally { busy.value = false }
}
</script>

<style scoped>
.input-icon { position: relative; }
.input-icon > .bi { position: absolute; left: 0.9rem; top: 50%; transform: translateY(-50%); color: var(--bs-secondary-color); z-index: 2; }
.input-icon .form-control { padding-left: 2.6rem; font-size: 1rem; }
.eye { position: absolute; right: 0.4rem; top: 50%; transform: translateY(-50%); z-index: 2; }
.demo summary { cursor: pointer; }
.demo code { color: var(--app-accent-strong); }
</style>
