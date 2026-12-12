<template>
  <RouterLink :to="to" class="d-inline-flex align-items-center gap-2 fw-semibold text-body logo">
    <span class="logo-mark"><i class="bi bi-heart-pulse-fill" /></span>
    <span :class="{ 'text-white': light }">MediCare<span :class="light ? 'text-white-50' : 'text-accent'"> HMS</span></span>
  </RouterLink>
</template>

<script setup>
defineProps({ to: { type: String, default: '/' }, light: Boolean })
</script>

<style scoped>
.logo { font-size: 1.05rem; }
.logo-mark { width: 2.1rem; height: 2.1rem; border-radius: 0.6rem; background: var(--app-hero); color: #fff; display: inline-flex; align-items: center; justify-content: center; }
</style>
