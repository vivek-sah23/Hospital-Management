<template>
  <div class="d-flex flex-column flex-sm-row justify-content-between align-items-sm-end gap-3 mb-4">
    <div>
      <h1 class="h3 mb-1">{{ title }}</h1>
      <p v-if="text" class="text-secondary mb-0">{{ text }}</p>
    </div>
    <div v-if="$slots.default" class="d-flex flex-wrap gap-2"><slot /></div>
  </div>
</template>

<script setup>
defineProps({ title: String, text: String })
</script>
