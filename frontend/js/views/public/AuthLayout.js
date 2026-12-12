import { AppLogo } from '../../components/ui.js'
import { theme, toggleTheme } from '../../lib/store.js'

export default {
  components: { AppLogo },
  props: { sideTitle: String, sideText: String, points: { type: Array, default: () => [] } },
  setup() { return { theme, toggleTheme, year: new Date().getFullYear() } },
  template: `
  <div class="auth">
    <aside class="auth-side">
      <div class="grid-bg"></div>
      <app-logo class="position-relative"></app-logo>
      <div class="position-relative" style="max-width: 26rem">
        <h2 class="fw-bold mb-3" style="font-size: 2rem; letter-spacing: -0.035em">{{ sideTitle }}</h2>
        <p class="text-2 mb-4">{{ sideText }}</p>
        <ul class="check-list">
          <li v-for="p in points" :key="p"><i class="bi bi-check-circle-fill"></i><span>{{ p }}</span></li>
        </ul>
      </div>
      <div class="xsmall text-secondary position-relative">© {{ year }} MediCare HMS</div>
    </aside>
    <main class="auth-main">
      <div class="d-flex justify-content-between align-items-center w-100">
        <span class="d-lg-none"><app-logo></app-logo></span>
        <router-link to="/" class="small text-secondary ms-auto"><i class="bi bi-arrow-left me-1"></i>Home</router-link>
        <button class="btn btn-ghost btn-icon ms-2" aria-label="Toggle theme" @click="toggleTheme"><i class="bi" :class="theme.mode === 'dark' ? 'bi-sun' : 'bi-moon'"></i></button>
      </div>
      <div class="auth-form my-auto fade-in"><slot></slot></div>
    </main>
  </div>`,
}
