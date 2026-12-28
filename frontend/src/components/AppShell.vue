<template>
  <div class="shell">
    <aside class="sidebar d-none d-lg-flex">
      <div class="px-2 py-1"><app-logo :to="'/' + user.role"></app-logo></div>
      <div class="sidebar-label">Menu</div>
      <nav class="d-grid gap-1">
        <router-link v-for="item in nav" :key="item.to" :to="item.to" class="side-link" :class="{ active: isActive(item) }">
          <i class="bi" :class="item.icon"></i>{{ item.label }}
        </router-link>
      </nav>
      <div class="side-user">
        <user-avatar :name="user.name" size="2rem"></user-avatar>
        <div class="min-w-0 flex-grow-1">
          <div class="small fw-semibold text-strong text-truncate">{{ user.name }}</div>
          <div class="xsmall text-secondary text-truncate">{{ roleLabel }}</div>
        </div>
        <button class="btn btn-ghost btn-icon btn-sm" title="Log out" aria-label="Log out" @click="signOut"><i class="bi bi-box-arrow-right"></i></button>
      </div>
    </aside>

    <transition name="drawer">
      <div v-if="drawer" class="drawer-backdrop d-lg-none" @click.self="drawer = false">
        <aside class="sidebar drawer">
          <div class="d-flex justify-content-between align-items-center px-2"><app-logo :to="'/' + user.role"></app-logo><button class="btn btn-ghost btn-icon" aria-label="Close menu" @click="drawer = false"><i class="bi bi-x-lg"></i></button></div>
          <div class="sidebar-label">Menu</div>
          <nav class="d-grid gap-1">
            <router-link v-for="item in nav" :key="item.to" :to="item.to" class="side-link" :class="{ active: isActive(item) }" @click="drawer = false"><i class="bi" :class="item.icon"></i>{{ item.label }}</router-link>
          </nav>
          <div class="side-user">
            <user-avatar :name="user.name" size="2rem"></user-avatar>
            <div class="min-w-0 flex-grow-1"><div class="small fw-semibold text-strong text-truncate">{{ user.name }}</div><div class="xsmall text-secondary">{{ roleLabel }}</div></div>
            <button class="btn btn-ghost btn-icon btn-sm" aria-label="Log out" @click="signOut"><i class="bi bi-box-arrow-right"></i></button>
          </div>
        </aside>
      </div>
    </transition>

    <div class="main-col">
      <header class="topbar">
        <button class="btn btn-ghost btn-icon d-lg-none" aria-label="Open menu" @click="drawer = true"><i class="bi bi-list fs-5"></i></button>
        <div class="d-lg-none"><app-logo :to="'/' + user.role"></app-logo></div>
        <form v-if="user.role === 'admin'" class="search input-icon d-none d-md-block" @submit.prevent="search">
          <i class="bi bi-search"></i>
          <input ref="searchInput" v-model="q" class="form-control" placeholder="Search doctors, patients, phone..." aria-label="Global search" />
          <kbd class="search-kbd">/</kbd>
        </form>
        <nav v-else class="crumbs d-none d-lg-flex" aria-label="Breadcrumb">
          <span>{{ user.role === 'doctor' ? 'Doctor' : 'Patient' }}</span><i class="bi bi-chevron-right"></i><span class="text-strong">{{ current ? current.label : 'Details' }}</span>
        </nav>
        <div class="ms-auto d-flex align-items-center gap-1">
          <button class="btn btn-ghost btn-icon" :title="theme.mode === 'dark' ? 'Light theme' : 'Dark theme'" :aria-label="theme.mode === 'dark' ? 'Switch to light theme' : 'Switch to dark theme'" @click="toggleTheme">
            <i class="bi" :class="theme.mode === 'dark' ? 'bi-sun' : 'bi-moon'"></i>
          </button>
          <drop-menu width="21rem">
            <template #trigger>
              <button class="btn btn-ghost btn-icon position-relative" aria-label="Notifications" @click="openNotes">
                <i class="bi bi-bell"></i><span v-if="notes.unread" class="notif-dot">{{ notes.unread }}</span>
              </button>
            </template>
            <div class="menu-label d-flex justify-content-between"><span class="fw-semibold text-strong">Notifications</span></div>
            <div style="max-height: 22rem; overflow-y: auto">
              <button v-for="n in notes.items.slice(0, 8)" :key="n.id" class="menu-item align-items-start" @click="go(n.link)">
                <span class="mt-1 rounded-circle flex-shrink-0" :style="{ width: '7px', height: '7px', background: n.is_read ? 'transparent' : 'var(--accent)' }"></span>
                <span class="min-w-0"><span class="d-block small text-wrap">{{ n.message }}</span><span class="d-block xsmall text-secondary">{{ fmtDateTime(n.created_at) }}</span></span>
              </button>
            </div>
            <div v-if="!notes.items.length" class="px-2 py-4 text-center small text-secondary">You're all caught up.</div>
          </drop-menu>
          <drop-menu>
            <template #trigger>
              <button class="btn p-0 ms-1 rounded-circle border-0" aria-label="Account menu"><user-avatar :name="user.name" size="2rem"></user-avatar></button>
            </template>
            <div class="menu-label">Signed in as <b class="text-strong">{{ user.username }}</b></div>
            <div class="menu-sep"></div>
            <button v-if="user.role === 'patient'" class="menu-item" @click="go('/patient/profile')"><i class="bi bi-person"></i>Profile</button>
            <button class="menu-item" @click="toggleTheme"><i class="bi" :class="theme.mode === 'dark' ? 'bi-sun' : 'bi-moon'"></i>{{ theme.mode === 'dark' ? 'Light theme' : 'Dark theme' }}</button>
            <div class="menu-sep"></div>
            <button class="menu-item danger" @click="signOut"><i class="bi bi-box-arrow-right"></i>Log out</button>
          </drop-menu>
        </div>
      </header>
      <main class="content"><router-view v-slot="{ Component, route }"><component :is="Component" :key="route.path"></component></router-view></main>
    </div>
  </div>
</template>

<script>
// Layout for signed-in users: sidebar, top bar (search, theme, notifications, account) and the page.
import { computed, reactive, ref, onMounted, onBeforeUnmount } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api } from '../lib/api.js'
import { fmtDateTime } from '../lib/format.js'
import { auth, logout, theme, toggleTheme } from '../lib/store.js'
import AppLogo from './AppLogo.vue'
import UserAvatar from './UserAvatar.vue'
import DropMenu from './DropMenu.vue'

const NAV = {
  admin: [
    { to: '/admin', label: 'Overview', icon: 'bi-grid-1x2', exact: true },
    { to: '/admin/doctors', label: 'Doctors', icon: 'bi-person-badge' },
    { to: '/admin/patients', label: 'Patients', icon: 'bi-people' },
    { to: '/admin/appointments', label: 'Appointments', icon: 'bi-calendar3' },
    { to: '/admin/search', label: 'Search', icon: 'bi-search' },
  ],
  doctor: [
    { to: '/doctor', label: 'Overview', icon: 'bi-grid-1x2', exact: true },
    { to: '/doctor/appointments', label: 'Appointments', icon: 'bi-calendar3' },
    { to: '/doctor/availability', label: 'Availability', icon: 'bi-calendar2-week' },
    { to: '/doctor/patients', label: 'My patients', icon: 'bi-people' },
    { to: '/doctor/report', label: 'Monthly report', icon: 'bi-file-earmark-bar-graph' },
  ],
  patient: [
    { to: '/patient', label: 'Overview', icon: 'bi-grid-1x2', exact: true },
    { to: '/patient/doctors', label: 'Find a doctor', icon: 'bi-search' },
    { to: '/patient/appointments', label: 'Appointments', icon: 'bi-calendar-check' },
    { to: '/patient/history', label: 'Medical history', icon: 'bi-clock-history' },
    { to: '/patient/profile', label: 'Profile', icon: 'bi-person' },
  ],
}

export default {
  components: { AppLogo, UserAvatar, DropMenu },
  setup() {
    const route = useRoute()
    const router = useRouter()
    // Load this role's pages in the background, so moving between them is instant.
    function prefetchPages() {
      const role = auth.user && auth.user.role
      // One page at a time: on a single-worker host, a burst of file requests would
      // make the user's own clicks (like booking) wait in line behind them.
      const run = async () => {
        const loaders = router.getRoutes()
          .filter((r) => role && r.path.startsWith('/' + role) && r.components && typeof r.components.default === 'function')
          .map((r) => r.components.default)
        for (const load of loaders) { try { await load() } catch (e) { /* page loads on demand instead */ } }
      }
      if ('requestIdleCallback' in window) requestIdleCallback(run, { timeout: 2000 }); else setTimeout(run, 300)
    }
    const user = computed(() => auth.user)
    const drawer = ref(false)
    const q = ref('')
    const nav = computed(() => NAV[user.value.role])
    const isActive = (item) => (item.exact ? route.path === item.to : route.path.startsWith(item.to))
    const current = computed(() => nav.value.find(isActive))
    const searchInput = ref(null)
    // Press "/" or Ctrl/Cmd+K to jump to the global search (admin)
    function onKey(e) {
      const typing = /input|textarea|select/i.test((e.target && e.target.tagName) || '')
      if (searchInput.value && ((e.key === '/' && !typing) || ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k'))) { e.preventDefault(); searchInput.value.focus() }
    }
    onMounted(() => document.addEventListener('keydown', onKey))
    onBeforeUnmount(() => document.removeEventListener('keydown', onKey))
    const roleLabel = computed(() => ({ admin: 'Administrator', doctor: (user.value.doctor && user.value.doctor.specialization) || 'Doctor', patient: 'Patient' })[user.value.role])

    const notes = reactive({ items: [], unread: 0 })
    async function fetchNotes() { try { Object.assign(notes, await api.get('/api/notifications')) } catch { /* ignore */ } }
    async function openNotes() { if (notes.unread) { await api.post('/api/notifications/read').catch(() => {}); notes.unread = 0; notes.items.forEach((n) => { n.is_read = true }) } }
    let timer
    onMounted(() => { prefetchPages(); fetchNotes(); timer = setInterval(fetchNotes, 30000) })
    onBeforeUnmount(() => clearInterval(timer))

    function search() { const v = q.value.trim(); if (v) { router.push({ path: '/admin/search', query: { q: v } }); q.value = '' } }
    function signOut() { logout(); router.push('/login') }
    const go = (link) => { if (link) router.push(link) }
    return { user, drawer, q, nav, isActive, current, searchInput, roleLabel, notes, openNotes, search, signOut, go, theme, toggleTheme, fmtDateTime }
  },
}
</script>
