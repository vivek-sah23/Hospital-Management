<template>
  <span class="avatar" :style="{ width: size, height: size, fontSize: `calc(${size} * 0.38)`, background: `linear-gradient(${color.bg}, ${color.bg}), var(--app-card)`, color: color.fg }">{{ initials(name) }}</span>
</template>

<script setup>
import { computed } from 'vue'
import { initials } from '@/lib/format'

const props = defineProps({ name: { type: String, required: true }, size: { type: String, default: '2.5rem' } })
const palette = [
  { bg: 'rgba(13,148,136,.15)', fg: '#0f9b8e' }, { bg: 'rgba(37,99,235,.15)', fg: '#3b82f6' },
  { bg: 'rgba(124,58,237,.15)', fg: '#8b5cf6' }, { bg: 'rgba(217,119,6,.17)', fg: '#e08a0b' },
  { bg: 'rgba(225,29,72,.14)', fg: '#f43f5e' }, { bg: 'rgba(22,163,74,.15)', fg: '#22a559' },
]
const color = computed(() => palette[[...props.name].reduce((a, c) => a + c.charCodeAt(0), 0) % palette.length])
</script>

<style scoped>
.avatar { display: inline-flex; align-items: center; justify-content: center; border-radius: 50%; font-weight: 650; flex-shrink: 0; }
</style>
