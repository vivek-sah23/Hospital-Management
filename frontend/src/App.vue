<template>
  <div class="route-progress" :class="{ active: navState.pending }"></div>
  <router-view></router-view>
  <toast-stack></toast-stack>
</template>

<script>
import { navState } from './router.js'
import ToastStack from './components/ToastStack.vue'

export default {
  name: 'App',
  components: { ToastStack },
  setup: () => ({ navState }),
}
</script>
