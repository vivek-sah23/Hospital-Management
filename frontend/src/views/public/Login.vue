<template>
  <auth-layout side-title="Welcome back." side-text="Log in to manage appointments, consultations and medical records." :points="['Patients book and track their visits', 'Doctors record consultations and set availability', 'Admins manage staff, patients and reports']">
    <h1 class="h3 mb-1">Log in</h1>
    <p class="text-secondary mb-4">Use the account you registered with, or one given by the admin.</p>
    <form novalidate class="d-grid gap-3" @submit.prevent="submit">
      <div>
        <label class="form-label" for="username">Username</label>
        <input id="username" v-model.trim="f.username" class="form-control" :class="{ 'is-invalid': err.username }" autocomplete="username" autofocus />
        <div class="invalid-feedback">{{ err.username }}</div>
      </div>
      <div>
        <label class="form-label" for="password">Password</label>
        <div class="position-relative">
          <input id="password" v-model="f.password" :type="show ? 'text' : 'password'" class="form-control pe-5" :class="{ 'is-invalid': err.password }" autocomplete="current-password" />
          <button type="button" class="btn btn-ghost btn-icon btn-sm position-absolute top-50 end-0 translate-middle-y me-1" :aria-label="show ? 'Hide password' : 'Show password'" @click="show = !show"><i class="bi" :class="show ? 'bi-eye-slash' : 'bi-eye'"></i></button>
        </div>
        <div v-if="err.password" class="invalid-feedback d-block">{{ err.password }}</div>
      </div>
      <div v-if="error" class="small p-2 px-3 rounded-2 tone-red"><i class="bi bi-exclamation-circle me-1"></i>{{ error }}</div>
      <button type="submit" class="btn btn-primary w-100" :disabled="busy"><span v-if="busy" class="spinner-border spinner-border-sm"></span>Log in</button>
    </form>
    <p class="text-center small text-secondary mt-4 mb-0">New here? <router-link to="/register" class="fw-semibold">Create a patient account</router-link></p>
    <div class="mt-4 pt-4 divider">
      <div class="label-xs mb-2">Demo accounts</div>
      <div class="d-grid gap-2">
        <button v-for="d in demos" :key="d.u" type="button" class="btn btn-sm btn-secondary justify-content-between" @click="fill(d)"><span><i class="bi me-1" :class="d.icon"></i>{{ d.role }}</span><span class="text-secondary num">{{ d.u }} / {{ d.p }}</span></button>
      </div>
    </div>
  </auth-layout>
</template>

<script>
import { reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { homeFor, login } from '../../lib/store.js'
import AuthLayout from './AuthLayout.vue'

export default {
  components: { AuthLayout },
  setup() {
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
        router.push(typeof next === 'string' && next.startsWith('/' + r.user.role) ? next : homeFor(r.user.role))
      } catch (e) { error.value = e.message } finally { busy.value = false }
    }
    return { f, err, error, busy, show, demos, fill, submit }
  },
}
</script>
