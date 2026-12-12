<template>
  <span class="badge-dot" :class="cls">{{ label }}</span>
</template>

<script>
import { computed } from 'vue'

const STATUS = { booked: ['Booked', 'tone-blue'], completed: ['Completed', 'tone-green'], cancelled: ['Cancelled', 'tone-red'] }
export default {
  name: 'StatusBadge',
  props: { status: { type: String, required: true } },
  setup(props) {
    return { label: computed(() => (STATUS[props.status] || [props.status])[0]), cls: computed(() => (STATUS[props.status] || [])[1] || 'tone-gray') }
  },
}
</script>
