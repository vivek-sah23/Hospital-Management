<template>
  <div class="stats" :style="{ '--cols': items.length }">
    <div v-for="s in items" :key="s.label" class="stat">
      <div class="stat-label"><i v-if="s.icon" class="bi" :class="s.icon"></i>{{ s.label }}</div>
      <div class="stat-value"><count-up :value="s.value"></count-up></div>
      <div v-if="s.hint" class="stat-hint">{{ s.hint }}</div>
    </div>
  </div>
</template>

<script>
import CountUp from './CountUp.vue'

// One surface with several numbers, instead of a row of separate cards.
export default {
  name: 'StatStrip',
  components: { CountUp },
  props: { items: { type: Array, required: true } }, // [{ label, value, icon, hint }]
}
</script>
