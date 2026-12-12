<template>
  <div class="empty fade-in">
    <span class="ico"><i class="bi" :class="icon"></i></span>
    <div class="empty-title">{{ title }}</div>
    <div v-if="text" class="empty-text">{{ text }}</div>
    <div v-if="$slots.default" class="mt-3"><slot></slot></div>
  </div>
</template>

<script>
export default {
  name: 'EmptyState',
  props: { icon: { type: String, default: 'bi-inbox' }, title: String, text: String },
}
</script>
