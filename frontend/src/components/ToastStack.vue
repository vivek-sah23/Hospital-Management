<template>
  <div class="toasts" aria-live="polite">
    <transition-group name="toast">
      <div v-for="t in toasts" :key="t.id" class="toast-x" :class="t.type" role="status">
        <i class="bi" :class="t.type === 'danger' ? 'bi-exclamation-circle-fill' : 'bi-check-circle-fill'"></i>
        <span>{{ t.message }}</span>
      </div>
    </transition-group>
  </div>
</template>

<script>
import { toasts } from '../lib/store.js'

export default {
  name: 'ToastStack',
  setup() { return { toasts } },
}
</script>
