<template>
  <Teleport to="body">
    <Transition name="modal">
      <div v-if="open" class="app-modal-backdrop" @mousedown.self="$emit('close')">
        <div class="app-modal" :style="{ maxWidth: width }" role="dialog" aria-modal="true" :aria-label="title">
          <div class="d-flex justify-content-between align-items-start gap-3 mb-3">
            <div>
              <h2 class="h5 mb-1">{{ title }}</h2>
              <p v-if="subtitle" class="small text-secondary mb-0">{{ subtitle }}</p>
            </div>
            <button class="btn btn-ghost btn-icon btn-sm" aria-label="Close" @click="$emit('close')"><i class="bi bi-x-lg" /></button>
          </div>
          <slot />
          <div v-if="$slots.footer" class="d-flex flex-column-reverse flex-sm-row justify-content-end gap-2 mt-4"><slot name="footer" /></div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { onBeforeUnmount, watch } from 'vue'
const props = defineProps({ open: Boolean, title: String, subtitle: String, width: { type: String, default: '520px' } })
const emit = defineEmits(['close'])
const onKey = (e) => { if (e.key === 'Escape') emit('close') }
watch(() => props.open, (o) => { document.body.style.overflow = o ? 'hidden' : ''; o ? addEventListener('keydown', onKey) : removeEventListener('keydown', onKey) })
onBeforeUnmount(() => { document.body.style.overflow = ''; removeEventListener('keydown', onKey) })
</script>

<style scoped>
.app-modal-backdrop { position: fixed; inset: 0; z-index: 1050; background: rgba(2, 6, 23, 0.5); backdrop-filter: blur(2px); display: flex; align-items: center; justify-content: center; padding: 1rem; }
.app-modal { width: 100%; background: var(--app-card); border: 1px solid var(--bs-border-color); border-radius: 1rem; padding: 1.5rem; box-shadow: var(--app-shadow-lg); max-height: 90vh; overflow-y: auto; }
.modal-enter-from, .modal-leave-to { opacity: 0; }
.modal-enter-from .app-modal, .modal-leave-to .app-modal { transform: translateY(8px) scale(0.98); }
.modal-enter-active, .modal-leave-active, .modal-enter-active .app-modal, .modal-leave-active .app-modal { transition: all 0.18s ease; }
</style>
