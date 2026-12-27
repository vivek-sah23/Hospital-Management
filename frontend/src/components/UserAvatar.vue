<template>
  <span class="avatar" :style="style">{{ text }}</span>
</template>

<script>
import { computed } from 'vue'
import { initials } from '../lib/format.js'

export default {
  name: 'UserAvatar',
  props: { name: { type: String, required: true }, size: { type: String, default: '2.25rem' } },
  setup(props) {
    // one calm brand tone for every avatar, in both themes
    const style = computed(() => ({
      width: props.size, height: props.size, fontSize: 'calc(' + props.size + ' * 0.38)',
      color: 'var(--accent-text)', background: 'var(--accent-soft)',
    }))
    return { style, text: computed(() => initials(props.name)) }
  },
}
</script>
