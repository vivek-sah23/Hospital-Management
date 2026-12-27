<template>
  <header class="lp-nav" :class="{ scrolled: scrolled || open }">
    <div class="container lp-nav-row">
      <app-logo></app-logo>
      <nav class="lp-links d-none d-md-flex" aria-label="Main">
        <router-link v-for="l in links" :key="l.label" :to="l.to" class="nav-a">{{ l.label }}</router-link>
      </nav>
      <div class="ms-auto d-flex align-items-center gap-1">
        <button class="btn btn-ghost btn-icon" :aria-label="theme.mode === 'dark' ? 'Switch to light theme' : 'Switch to dark theme'" @click="toggleTheme"><i class="bi" :class="theme.mode === 'dark' ? 'bi-sun' : 'bi-moon'"></i></button>
        <router-link to="/login" class="btn btn-ghost d-none d-sm-inline-flex">Log in</router-link>
        <router-link :to="bookTo" class="btn btn-outline-primary">Book a visit</router-link>
        <button class="btn btn-ghost btn-icon d-md-none" :aria-expanded="open ? 'true' : 'false'" aria-controls="lp-menu" :aria-label="open ? 'Close menu' : 'Open menu'" @click="open = !open"><i class="bi" :class="open ? 'bi-x-lg' : 'bi-list'"></i></button>
      </div>
    </div>
    <transition name="menu">
      <nav v-if="open" id="lp-menu" class="lp-menu d-md-none" aria-label="Main">
        <div class="container">
          <router-link v-for="l in links" :key="l.label" :to="l.to" class="lp-menu-a" @click="open = false">{{ l.label }}</router-link>
          <router-link to="/login" class="lp-menu-a" @click="open = false">Log in</router-link>
        </div>
      </nav>
    </transition>
  </header>
</template>

<script>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import AppLogo from '../AppLogo.vue'
import { auth, theme, toggleTheme } from '../../lib/store.js'

// Top bar shared by the public pages. Log in sits in the bar on wider screens and in the menu on phones.
export default {
  name: 'SiteNav',
  components: { AppLogo },
  setup() {
    const scrolled = ref(false)
    const open = ref(false)
    const onScroll = () => { scrolled.value = window.scrollY > 8 }
    const onKey = (e) => { if (e.key === 'Escape') open.value = false }
    onMounted(() => { window.addEventListener('scroll', onScroll, { passive: true }); window.addEventListener('keydown', onKey) })
    onBeforeUnmount(() => { window.removeEventListener('scroll', onScroll); window.removeEventListener('keydown', onKey) })
    const links = [
      { label: 'Departments', to: '/#departments' },
      { label: 'How it works', to: '/#how-it-works' },
      { label: 'For hospitals', to: '/for-hospitals' },
    ]
    const bookTo = computed(() => (auth.user && auth.user.role === 'patient' ? '/patient/doctors' : '/register'))
    return { scrolled, open, links, bookTo, theme, toggleTheme }
  },
}
</script>
