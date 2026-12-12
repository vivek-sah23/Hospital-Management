<template>
  <div class="d-grid gap-2"><div v-for="i in rows" :key="i" class="skeleton" :style="{ height: height }"></div></div>
</template>

<script>
export default {
  name: 'Skeleton',
  props: { height: { type: String, default: '1rem' }, rows: { type: Number, default: 1 } },
}
</script>
