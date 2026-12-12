<template>
  <AppModal :open="open" :title="title" width="440px" @close="$emit('close')">
    <p class="text-secondary mb-0"><slot /></p>
    <template #footer>
      <button class="btn btn-outline-secondary" @click="$emit('close')">Keep it</button>
      <button class="btn" :class="danger ? 'btn-danger' : 'btn-primary'" :disabled="loading" @click="$emit('confirm')">
        <span v-if="loading" class="spinner-border spinner-border-sm" />{{ confirmLabel }}
      </button>
    </template>
  </AppModal>
</template>

<script setup>
import AppModal from './AppModal.vue'
defineProps({ open: Boolean, title: String, confirmLabel: { type: String, default: 'Confirm' }, danger: Boolean, loading: Boolean })
defineEmits(['close', 'confirm'])
</script>
