<template><div class="skeleton" :style="{ height }" /></template>
<script setup>
defineProps({ height: { type: String, default: '5rem' } })
</script>
