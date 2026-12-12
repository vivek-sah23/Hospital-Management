<template>
  <div class="empty text-center">
    <div class="empty-icon"><i class="bi" :class="icon" /></div>
    <p class="fw-semibold mb-1 text-body-emphasis">{{ title }}</p>
    <p v-if="text" class="small text-secondary mb-0 mx-auto" style="max-width: 360px">{{ text }}</p>
    <div v-if="$slots.default" class="mt-3"><slot /></div>
  </div>
</template>

<script setup>
defineProps({ icon: { type: String, default: 'bi-inbox' }, title: String, text: String })
</script>

<style scoped>
.empty { border: 1.5px dashed var(--bs-border-color); border-radius: 0.85rem; padding: 2.25rem 1.5rem; }
.empty-icon { width: 2.8rem; height: 2.8rem; margin: 0 auto 0.75rem; border-radius: 50%; background: var(--app-muted-bg); display: flex; align-items: center; justify-content: center; font-size: 1.25rem; color: var(--bs-secondary-color); }
</style>
