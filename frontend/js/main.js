// Entry point. Vue, Vue Router and Chart.js come from the CDN <script> tags in index.html.
import { router, navState } from './router.js'
import { loadUser } from './lib/store.js'
import { ToastStack } from './components/ui.js'

const App = {
  components: { ToastStack },
  setup: () => ({ navState }),
  template: `<div class="route-progress" :class="{ active: navState.pending }"></div><router-view></router-view><toast-stack></toast-stack>`,
}

// v-reveal: fade an element in when it scrolls into view. v-reveal="120" adds a delay in ms.
const io = 'IntersectionObserver' in window
  ? new IntersectionObserver((entries) => entries.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target) } }), { threshold: 0.12 })
  : null
const reveal = {
  mounted(el, binding) {
    if (!io) return
    el.classList.add('reveal')
    if (binding.value) el.style.setProperty('--d', binding.value + 'ms')
    io.observe(el)
  },
  unmounted(el) { if (io) io.unobserve(el) },
}

loadUser().then(() => Vue.createApp(App).directive('reveal', reveal).use(router).mount('#app'))

if ('serviceWorker' in navigator) {
  window.addEventListener('load', () => navigator.serviceWorker.register('/sw.js').catch(() => {}))
}
