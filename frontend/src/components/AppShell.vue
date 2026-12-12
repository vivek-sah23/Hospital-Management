<template>
  <div class="shell">
    <aside class="sidebar d-none d-lg-flex">
      <div class="px-2 py-1"><AppLogo :to="`/${user.role}`" /></div>
      <nav class="mt-4 flex-grow-1 d-grid gap-1 align-content-start">
        <RouterLink v-for="item in nav" :key="item.to" :to="item.to" class="side-link" :class="{ active: isActive(item) }">
          <i class="bi" :class="item.icon" />{{ item.label }}
        </RouterLink>
      </nav>
      <div class="app-card p-3 d-flex align-items-center gap-2">
        <UserAvatar :name="user.name" size="2.25rem" />
        <div class="min-w-0">
          <div class="fw-semibold small text-truncate text-body-emphasis">{{ user.name }}</div>
          <div class="small text-secondary text-truncate">{{ roleLabel }}</div>
        </div>
      </div>
    </aside>

    <!-- mobile drawer -->
    <Transition name="drawer">
      <div v-if="drawer" class="drawer-backdrop d-lg-none" @click.self="drawer = false">
        <aside class="sidebar drawer">
          <div class="d-flex justify-content-between align-items-center px-2"><AppLogo :to="`/${user.role}`" /><button class="btn btn-ghost btn-icon" aria-label="Close menu" @click="drawer = false"><i class="bi bi-x-lg" /></button></div>
          <nav class="mt-4 d-grid gap-1">
            <RouterLink v-for="item in nav" :key="item.to" :to="item.to" class="side-link" :class="{ active: isActive(item) }" @click="drawer = false"><i class="bi" :class="item.icon" />{{ item.label }}</RouterLink>
          </nav>
        </aside>
      </div>
    </Transition>

    <div class="main-col">
      <header class="topbar">
        <button class="btn btn-ghost btn-icon d-lg-none" aria-label="Open menu" @click="drawer = true"><i class="bi bi-list fs-5" /></button>
        <div class="d-lg-none"><AppLogo :to="`/${user.role}`" /></div>
        <form v-if="user.role === 'admin'" class="search d-none d-md-block" @submit.prevent="search">
          <i class="bi bi-search" />
          <input v-model="q" class="form-control" placeholder="Search doctors, patients, specialization..." aria-label="Search" />
        </form>
        <div class="ms-auto d-flex align-items-center gap-1">
          <button class="btn btn-ghost btn-icon" :aria-label="theme.mode === 'dark' ? 'Switch to light theme' : 'Switch to dark theme'" @click="toggleTheme">
            <i class="bi" :class="theme.mode === 'dark' ? 'bi-sun' : 'bi-moon-stars'" />
          </button>
          <DropMenu width="20rem">
            <template #trigger>
              <button class="btn btn-ghost btn-icon position-relative" aria-label="Notifications" @click="loadNotes">
                <i class="bi bi-bell" />
                <span v-if="notes.unread" class="notif-dot">{{ notes.unread }}</span>
              </button>
            </template>
            <li class="px-2 py-1 small text-secondary">Notifications</li>
            <li v-for="n in notes.items.slice(0, 8)" :key="n.id">
              <a class="dropdown-item align-items-start" href="#" @click.prevent="n.link && $router.push(n.link)">
                <span class="dot" :class="{ unread: !n.is_read }" />
                <span><span class="d-block small text-wrap">{{ n.message }}</span><span class="d-block small text-secondary">{{ fmtDateTime(n.created_at) }}</span></span>
              </a>
            </li>
            <li v-if="!notes.items.length" class="px-2 py-4 text-center small text-secondary">You're all caught up.</li>
          </DropMenu>
          <DropMenu>
            <template #trigger>
              <button class="btn p-0 ms-1 rounded-circle" aria-label="Account menu"><UserAvatar :name="user.name" size="2rem" /></button>
            </template>
            <li class="px-2 py-1 small text-secondary">Signed in as <b class="text-body-emphasis">{{ user.username }}</b></li>
            <li><hr class="dropdown-divider" /></li>
            <li v-if="user.role === 'patient'"><RouterLink class="dropdown-item" to="/patient/profile"><i class="bi bi-person" />Profile</RouterLink></li>
            <li><a class="dropdown-item text-danger-emphasis" href="#" @click.prevent="signOut"><i class="bi bi-box-arrow-right" />Log out</a></li>
          </DropMenu>
        </div>
      </header>
      <main class="content fade-in"><RouterView :key="$route.fullPath" /></main>
    </div>
  </div>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api } from '@/lib/api'
import { fmtDateTime } from '@/lib/format'
import { auth, logout, theme, toggleTheme } from '@/lib/store'
import AppLogo from './AppLogo.vue'
import DropMenu from './DropMenu.vue'
import UserAvatar from './UserAvatar.vue'

const route = useRoute()
const router = useRouter()
const user = computed(() => auth.user)
const drawer = ref(false)
const q = ref('')

const NAV = {
  admin: [
    { to: '/admin', label: 'Dashboard', icon: 'bi-grid-1x2', exact: true },
    { to: '/admin/doctors', label: 'Doctors', icon: 'bi-person-badge' },
    { to: '/admin/patients', label: 'Patients', icon: 'bi-people' },
    { to: '/admin/appointments', label: 'Appointments', icon: 'bi-calendar3' },
  ],
  doctor: [
    { to: '/doctor', label: 'Dashboard', icon: 'bi-grid-1x2', exact: true },
    { to: '/doctor/appointments', label: 'Appointments', icon: 'bi-calendar3' },
    { to: '/doctor/availability', label: 'Availability', icon: 'bi-calendar2-week' },
    { to: '/doctor/patients', label: 'My patients', icon: 'bi-people' },
    { to: '/doctor/report', label: 'Monthly report', icon: 'bi-file-earmark-bar-graph' },
  ],
  patient: [
    { to: '/patient', label: 'Dashboard', icon: 'bi-grid-1x2', exact: true },
    { to: '/patient/doctors', label: 'Find a doctor', icon: 'bi-search' },
    { to: '/patient/appointments', label: 'Appointments', icon: 'bi-calendar-check' },
    { to: '/patient/history', label: 'Medical history', icon: 'bi-clock-history' },
    { to: '/patient/profile', label: 'Profile', icon: 'bi-person' },
  ],
}
const nav = computed(() => NAV[user.value.role])
const isActive = (item) => (item.exact ? route.path === item.to : route.path.startsWith(item.to))
const roleLabel = computed(() => ({ admin: 'Administrator', doctor: user.value.doctor?.specialization ?? 'Doctor', patient: 'Patient' })[user.value.role])

const notes = reactive({ items: [], unread: 0 })
async function fetchNotes() { try { Object.assign(notes, await api.get('/api/notifications')) } catch { /* ignore */ } }
async function loadNotes() { if (notes.unread) { await api.post('/api/notifications/read').catch(() => {}); setTimeout(fetchNotes, 1500) } }
let timer
onMounted(() => { fetchNotes(); timer = setInterval(fetchNotes, 30000) })
onBeforeUnmount(() => clearInterval(timer))

function search() { if (q.value.trim()) router.push({ path: '/admin/search', query: { q: q.value.trim() } }) }
function signOut() { logout(); router.push('/login') }
</script>

<style scoped>
.shell { min-height: 100dvh; display: grid; grid-template-columns: 1fr; }
@media (min-width: 992px) { .shell { grid-template-columns: 256px 1fr; } }
.sidebar { position: sticky; top: 0; height: 100dvh; flex-direction: column; padding: 1rem; background: var(--app-sidebar); border-right: 1px solid var(--bs-border-color); }
.side-link { display: flex; align-items: center; gap: 0.75rem; padding: 0.55rem 0.75rem; border-radius: 0.6rem; color: var(--bs-secondary-color); font-weight: 500; font-size: 0.93rem; transition: background 0.15s, color 0.15s; }
.side-link i { font-size: 1.05rem; }
.side-link:hover { background: var(--app-muted-bg); color: var(--bs-emphasis-color); }
.side-link.active { background: var(--app-accent-soft); color: var(--app-accent-strong); }
.main-col { min-width: 0; display: flex; flex-direction: column; }
.topbar { position: sticky; top: 0; z-index: 1030; height: 4rem; display: flex; align-items: center; gap: 0.75rem; padding: 0 1.5rem; border-bottom: 1px solid var(--bs-border-color); background: color-mix(in srgb, var(--bs-body-bg) 85%, transparent); backdrop-filter: blur(8px); }
.search { position: relative; width: 100%; max-width: 380px; }
.search i { position: absolute; left: 0.8rem; top: 50%; transform: translateY(-50%); color: var(--bs-secondary-color); }
.search input { padding-left: 2.3rem; background: var(--app-muted-bg); border-color: transparent; }
.content { width: 100%; max-width: 1280px; margin: 0 auto; padding: 1.5rem; }
@media (min-width: 992px) { .content { padding: 2rem; } }
.notif-dot { position: absolute; top: 2px; right: 2px; min-width: 1rem; height: 1rem; border-radius: 999px; background: #ef4444; color: #fff; font-size: 0.65rem; font-weight: 700; display: flex; align-items: center; justify-content: center; padding: 0 3px; }
.dot { width: 8px; height: 8px; border-radius: 50%; margin-top: 0.4rem; flex-shrink: 0; }
.dot.unread { background: var(--app-accent); }
.drawer-backdrop { position: fixed; inset: 0; z-index: 1060; background: rgba(2, 6, 23, 0.5); }
.drawer { display: flex; width: 280px; height: 100dvh; }
.drawer-enter-from, .drawer-leave-to { opacity: 0; }
.drawer-enter-active, .drawer-leave-active { transition: opacity 0.2s; }
.min-w-0 { min-width: 0; }
</style>
