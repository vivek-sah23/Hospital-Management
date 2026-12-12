import '@fontsource-variable/inter'
import 'bootstrap-icons/font/bootstrap-icons.css'
import './styles/app.scss'
import { createApp } from 'vue'
import App from './App.vue'
import { router } from './router'
import { loadUser } from './lib/store'

loadUser().then(() => createApp(App).use(router).mount('#app'))

if ('serviceWorker' in navigator && import.meta.env.PROD) {
  window.addEventListener('load', () => navigator.serviceWorker.register('/sw.js').catch(() => {}))
}
