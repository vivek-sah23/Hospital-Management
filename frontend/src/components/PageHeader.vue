<template>
  <div class="page-head">
    <div class="min-w-0"><h1>{{ title }}</h1><p v-if="text">{{ text }}</p></div>
    <div v-if="$slots.default" class="d-flex flex-wrap gap-2"><slot></slot></div>
  </div>
</template>

<script>
export default {
  name: 'PageHeader',
  props: { title: String, text: String },
}
</script>
