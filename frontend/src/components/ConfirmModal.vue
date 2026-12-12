<template>
  <app-modal :open="open" :title="title" width="440px" @close="$emit('close')">
    <p class="text-2 mb-0"><slot></slot></p>
    <template #footer>
      <button type="button" class="btn btn-secondary" @click="$emit('close')">Keep it</button>
      <button type="button" class="btn" :class="danger ? 'btn-danger' : 'btn-primary'" :disabled="loading" @click="$emit('confirm')">
        <span v-if="loading" class="spinner-border spinner-border-sm"></span>{{ confirmLabel }}
      </button>
    </template>
  </app-modal>
</template>

<script>
import AppModal from './AppModal.vue'

export default {
  components: { AppModal },
  props: { open: Boolean, title: String, confirmLabel: { type: String, default: 'Confirm' }, danger: Boolean, loading: Boolean },
  emits: ['close', 'confirm'],
}
</script>
