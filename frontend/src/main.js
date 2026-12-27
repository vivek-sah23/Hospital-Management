// Entry point, loaded by vue3-sfc-loader (see index.html). Vue, Vue Router and Chart.js come from the CDN.
import { createApp } from 'vue'
import App from './App.vue'
import { router } from './router.js'
import { loadUser } from './lib/store.js'

// v-reveal: fade an element in each time it scrolls into view. v-reveal="120" adds a delay in ms.
// It resets once the element is fully out of view, so the motion plays again on the way back.
// With reduced motion on, the CSS shows everything at once.
const io = 'IntersectionObserver' in window
  ? new IntersectionObserver((entries) => entries.forEach((e) => {
    if (e.isIntersecting) e.target.classList.add('in')
    else if (e.boundingClientRect.top > window.innerHeight || e.boundingClientRect.bottom < 0) e.target.classList.remove('in')
  }), { threshold: [0, 0.12], rootMargin: '0px 0px -8% 0px' })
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

loadUser().then(() => createApp(App).directive('reveal', reveal).use(router).mount('#app'))

if ('serviceWorker' in navigator) {
  window.addEventListener('load', () => navigator.serviceWorker.register('/sw.js').catch(() => {}))
}
