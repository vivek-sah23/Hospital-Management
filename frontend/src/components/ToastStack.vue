<template>
  <div class="toast-stack" aria-live="polite">
    <TransitionGroup name="toast">
      <div v-for="t in toasts" :key="t.id" class="toast-item" :class="`toast-${t.type}`" role="status">
        <i class="bi" :class="t.type === 'danger' ? 'bi-exclamation-circle-fill' : 'bi-check-circle-fill'" />
        <span>{{ t.message }}</span>
      </div>
    </TransitionGroup>
  </div>
</template>

<script setup>
import { toasts } from '@/lib/store'
</script>

<style scoped>
.toast-stack { position: fixed; top: 1rem; right: 1rem; z-index: 2000; display: grid; gap: 0.5rem; max-width: 360px; }
.toast-item { display: flex; gap: 0.6rem; align-items: flex-start; padding: 0.8rem 1rem; border-radius: 0.7rem; background: var(--app-card); border: 1px solid var(--bs-border-color); box-shadow: var(--app-shadow-lg); font-size: 0.9rem; color: var(--bs-emphasis-color); }
.toast-success i { color: var(--bs-success-text-emphasis); }
.toast-danger i { color: var(--bs-danger-text-emphasis); }
.toast-enter-from, .toast-leave-to { opacity: 0; transform: translateX(20px); }
.toast-enter-active, .toast-leave-active { transition: all 0.2s; }
</style>
