<template>
  <footer class="lp-foot">
    <div class="container foot-bottom">
      <span>Designed &amp; Developed by <span class="fw-semibold text-strong">Vivek</span></span>
      <span>&copy; {{ year }} All rights reserved.</span>
    </div>
  </footer>
</template>

<script>
export default {
  name: 'SiteFooter',
  setup() { return { year: new Date().getFullYear() } },
}
</script>
