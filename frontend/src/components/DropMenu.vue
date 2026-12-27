<template>
  <span ref="trigger" class="d-inline-flex" @click.stop="toggle"><slot name="trigger" :open="open"></slot></span>
  <teleport to="body">
    <transition name="menu">
      <div v-if="open" ref="menu" class="menu" role="menu" :style="{ top: pos.top, left: pos.left, width: width, transformOrigin: pos.origin }" @click="close">
        <slot></slot>
      </div>
    </transition>
  </teleport>
</template>

<script>
// Dropdown menu that is drawn on <body> with fixed position, next to its button.
// Because it is not inside the table, it never adds a scrollbar or gets cut off.
import { ref, nextTick, onBeforeUnmount } from 'vue'

export default {
  props: { width: { type: String, default: '12.5rem' }, align: { type: String, default: 'end' } },
  setup(props) {
    const open = ref(false)
    const trigger = ref(null)
    const menu = ref(null)
    const pos = ref({ top: '0px', left: '0px', origin: 'top right' })

    function place() {
      if (!trigger.value || !menu.value) return
      const r = trigger.value.getBoundingClientRect()
      const m = menu.value.getBoundingClientRect()
      const gap = 6
      let left = props.align === 'end' ? r.right - m.width : r.left
      left = Math.min(Math.max(8, left), window.innerWidth - m.width - 8)
      let top = r.bottom + gap
      const above = top + m.height > window.innerHeight - 8
      if (above) top = Math.max(8, r.top - m.height - gap)
      // grow out of the button that was clicked
      const x = Math.min(Math.max(0, r.left + r.width / 2 - left), m.width)
      pos.value = { top: top + 'px', left: left + 'px', origin: x + 'px ' + (above ? 'bottom' : 'top') }
    }
    function onDoc(e) {
      if (menu.value?.contains(e.target) || trigger.value?.contains(e.target)) return
      close()
    }
    const onKey = (e) => { if (e.key === 'Escape') close() }
    function show() {
      open.value = true
      nextTick(() => { place(); menu.value?.querySelector('button,a')?.focus({ preventScroll: true }) })
      document.addEventListener('mousedown', onDoc)
      document.addEventListener('keydown', onKey)
      window.addEventListener('scroll', close, true)
      window.addEventListener('resize', close)
    }
    function close() {
      if (!open.value) return
      open.value = false
      document.removeEventListener('mousedown', onDoc)
      document.removeEventListener('keydown', onKey)
      window.removeEventListener('scroll', close, true)
      window.removeEventListener('resize', close)
    }
    const toggle = () => (open.value ? close() : show())
    onBeforeUnmount(close)
    return { open, trigger, menu, pos, toggle, close }
  },
}
</script>
