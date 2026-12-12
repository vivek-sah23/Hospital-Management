<template>
  <span class="avatar" :style="style">{{ text }}</span>
</template>

<script>
import { computed } from 'vue'
import { initials } from '../lib/format.js'
import { theme } from '../lib/store.js'

const PALETTE = [
  ['#4338ca', 'rgba(79,70,229,.13)'], ['#1d4ed8', 'rgba(37,99,235,.13)'], ['#6d28d9', 'rgba(124,58,237,.13)'],
  ['#b45309', 'rgba(217,119,6,.15)'], ['#be123c', 'rgba(225,29,72,.12)'], ['#15803d', 'rgba(22,163,74,.13)'],
]
const PALETTE_DARK = ['#a5b4fc', '#93c5fd', '#c4b5fd', '#fcd34d', '#fda4af', '#86efac']

export default {
  name: 'UserAvatar',
  props: { name: { type: String, required: true }, size: { type: String, default: '2.25rem' } },
  setup(props) {
    const idx = computed(() => [...props.name].reduce((a, c) => a + c.charCodeAt(0), 0) % PALETTE.length)
    const style = computed(() => {
      const dark = theme.mode === 'dark'
      return {
        width: props.size, height: props.size, fontSize: 'calc(' + props.size + ' * 0.38)',
        color: dark ? PALETTE_DARK[idx.value] : PALETTE[idx.value][0],
        background: 'linear-gradient(' + PALETTE[idx.value][1] + ',' + PALETTE[idx.value][1] + '), var(--surface)',
      }
    })
    return { style, text: computed(() => initials(props.name)) }
  },
}
</script>
