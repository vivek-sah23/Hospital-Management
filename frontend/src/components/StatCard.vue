<template>
  <div class="app-card p-3 p-lg-4 h-100">
    <div class="d-flex justify-content-between align-items-start">
      <span class="text-secondary small fw-medium">{{ label }}</span>
      <span class="stat-icon" :style="{ color: `var(--stat-${tone})`, background: `color-mix(in srgb, var(--stat-${tone}) 14%, transparent)` }"><i class="bi" :class="icon" /></span>
    </div>
    <div class="fs-2 fw-bold fw-num mt-2 lh-1">{{ value ?? '–' }}</div>
    <div v-if="hint" class="small text-secondary mt-2">{{ hint }}</div>
  </div>
</template>

<script setup>
defineProps({ label: String, value: [Number, String], icon: String, tone: { type: String, default: 'teal' }, hint: String })
</script>

<style scoped>
.stat-icon { width: 2.3rem; height: 2.3rem; border-radius: 0.65rem; display: inline-flex; align-items: center; justify-content: center; font-size: 1.05rem; }
</style>
