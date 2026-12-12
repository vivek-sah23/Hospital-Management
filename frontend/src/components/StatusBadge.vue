<template>
  <span class="badge-status" :class="cls">{{ label }}</span>
</template>

<script setup>
import { computed } from 'vue'
const props = defineProps({ status: { type: String, required: true } })
const map = {
  booked: ['Booked', 'bg-primary-subtle text-primary-emphasis'],
  completed: ['Completed', 'bg-success-subtle text-success-emphasis'],
  cancelled: ['Cancelled', 'bg-danger-subtle text-danger-emphasis'],
}
const label = computed(() => map[props.status]?.[0] ?? props.status)
const cls = computed(() => map[props.status]?.[1])
</script>
