<template>
  <router-link :to="to" class="logo">
    <span class="logo-mark"><i class="bi bi-heart-pulse-fill"></i></span>
    <span>MediCare</span>
  </router-link>
</template>

<script>
export default {
  name: 'AppLogo',
  props: { to: { type: String, default: '/' } },
}
</script>
