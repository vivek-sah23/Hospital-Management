// Entry point. Vue, Vue Router and Chart.js come from the CDN <script> tags in index.html.
import { router } from './router.js'
import { loadUser } from './lib/store.js'
import { ToastStack } from './components/ui.js'

const App = {
  components: { ToastStack },
  template: `<router-view></router-view><toast-stack></toast-stack>`,
}

loadUser().then(() => Vue.createApp(App).use(router).mount('#app'))

if ('serviceWorker' in navigator) {
  window.addEventListener('load', () => navigator.serviceWorker.register('/sw.js').catch(() => {}))
}
