<template>
  <div class="auth">
    <aside class="auth-side d-none d-lg-flex">
      <div class="blob" />
      <AppLogo light />
      <div class="position-relative">
        <h2 class="fw-bold text-white mb-3">{{ sideTitle }}</h2>
        <p class="side-text mb-4">{{ sideText }}</p>
        <ul class="list-unstyled d-grid gap-3 mb-0">
          <li v-for="p in points" :key="p" class="d-flex gap-2 align-items-start"><i class="bi bi-check-circle-fill" style="color:#5eead4" /><span>{{ p }}</span></li>
        </ul>
      </div>
      <div class="small side-text">© {{ new Date().getFullYear() }} MediCare HMS</div>
    </aside>
    <main class="auth-main">
      <div class="d-flex justify-content-between align-items-center mb-auto w-100">
        <span class="d-lg-none"><AppLogo /></span>
        <RouterLink to="/" class="small text-secondary ms-auto"><i class="bi bi-arrow-left me-1" />Back to home</RouterLink>
        <button class="btn btn-ghost btn-icon ms-2" aria-label="Toggle theme" @click="toggleTheme"><i class="bi" :class="theme.mode === 'dark' ? 'bi-sun' : 'bi-moon-stars'" /></button>
      </div>
      <div class="auth-form fade-in"><slot /></div>
      <div class="mt-auto" />
    </main>
  </div>
</template>

<script setup>
import AppLogo from '@/components/AppLogo.vue'
import { theme, toggleTheme } from '@/lib/store'
defineProps({ sideTitle: String, sideText: String, points: { type: Array, default: () => [] } })
</script>

<style scoped>
.auth { min-height: 100vh; display: grid; grid-template-columns: 1fr; }
@media (min-width: 992px) { .auth { grid-template-columns: minmax(380px, 0.9fr) 1.1fr; } }
.auth-side { position: relative; overflow: hidden; flex-direction: column; justify-content: space-between; padding: 2.5rem; background: radial-gradient(ellipse at top left, #134e4a, #0b1324 70%); color: #e2e8f0; }
.side-text { color: #a5b4c8; }
.blob { position: absolute; width: 26rem; height: 26rem; border-radius: 50%; background: #14b8a6; filter: blur(90px); opacity: 0.4; bottom: -10rem; right: -8rem; }
.auth-main { display: flex; flex-direction: column; align-items: center; padding: 1.5rem; }
.auth-form { width: 100%; max-width: 26rem; padding: 2rem 0; }
</style>
