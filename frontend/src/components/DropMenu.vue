<template>
  <div ref="root" class="position-relative d-inline-block">
    <div @click="open = !open"><slot name="trigger" /></div>
    <Transition name="fade">
      <ul v-if="open" class="dropdown-menu show fade-in" :class="align === 'end' ? 'dropdown-menu-end' : ''" :style="menuStyle" @click="open = false">
        <slot />
      </ul>
    </Transition>
  </div>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
const props = defineProps({ align: { type: String, default: 'end' }, width: { type: String, default: '13rem' } })
const open = ref(false)
const root = ref(null)
const menuStyle = computed(() => ({ position: 'absolute', top: 'calc(100% + 6px)', right: props.align === 'end' ? 0 : 'auto', left: props.align === 'end' ? 'auto' : 0, minWidth: props.width, zIndex: 1040 }))
const onDoc = (e) => { if (root.value && !root.value.contains(e.target)) open.value = false }
onMounted(() => document.addEventListener('mousedown', onDoc))
onBeforeUnmount(() => document.removeEventListener('mousedown', onDoc))
defineExpose({ open })
</script>
