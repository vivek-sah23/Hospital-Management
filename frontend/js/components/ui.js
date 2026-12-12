// Small shared building blocks.
const { computed, ref, watch, onBeforeUnmount } = Vue
import { initials } from '../lib/format.js'
import { theme, toasts } from '../lib/store.js'

export const AppLogo = {
  props: { to: { type: String, default: '/' } },
  template: `
    <router-link :to="to" class="logo">
      <span class="logo-mark"><i class="bi bi-heart-pulse-fill"></i></span>
      <span>MediCare</span>
    </router-link>`,
}

const PALETTE = [
  ['#4338ca', 'rgba(79,70,229,.13)'], ['#1d4ed8', 'rgba(37,99,235,.13)'], ['#6d28d9', 'rgba(124,58,237,.13)'],
  ['#b45309', 'rgba(217,119,6,.15)'], ['#be123c', 'rgba(225,29,72,.12)'], ['#15803d', 'rgba(22,163,74,.13)'],
]
const PALETTE_DARK = ['#a5b4fc', '#93c5fd', '#c4b5fd', '#fcd34d', '#fda4af', '#86efac']

export const UserAvatar = {
  props: { name: { type: String, required: true }, size: { type: String, default: '2.25rem' } },
  setup(props) {
    const idx = computed(() => [...props.name].reduce((a, c) => a + c.charCodeAt(0), 0) % PALETTE.length)
    const style = computed(() => {
      const dark = theme.mode === 'dark'
      return {
        width: props.size, height: props.size, fontSize: 'calc(' + props.size + ' * 0.38)',
        color: dark ? PALETTE_DARK[idx.value] : PALETTE[idx.value][0],
        background: 'linear-gradient(' + PALETTE[idx.value][1] + ',' + PALETTE[idx.value][1] + '), var(--surface)',
      }
    })
    return { style, text: computed(() => initials(props.name)) }
  },
  template: `<span class="avatar" :style="style">{{ text }}</span>`,
}

const STATUS = { booked: ['Booked', 'tone-blue'], completed: ['Completed', 'tone-green'], cancelled: ['Cancelled', 'tone-red'] }
export const StatusBadge = {
  props: { status: { type: String, required: true } },
  setup(props) {
    return { label: computed(() => (STATUS[props.status] || [props.status])[0]), cls: computed(() => (STATUS[props.status] || [])[1] || 'tone-gray') }
  },
  template: `<span class="badge-dot" :class="cls">{{ label }}</span>`,
}

export const EmptyState = {
  props: { icon: { type: String, default: 'bi-inbox' }, title: String, text: String },
  template: `
    <div class="empty fade-in">
      <span class="ico"><i class="bi" :class="icon"></i></span>
      <div class="empty-title">{{ title }}</div>
      <div v-if="text" class="empty-text">{{ text }}</div>
      <div v-if="$slots.default" class="mt-3"><slot></slot></div>
    </div>`,
}

export const PageHeader = {
  props: { title: String, text: String },
  template: `
    <div class="page-head">
      <div class="min-w-0"><h1>{{ title }}</h1><p v-if="text">{{ text }}</p></div>
      <div v-if="$slots.default" class="d-flex flex-wrap gap-2"><slot></slot></div>
    </div>`,
}

export const Skeleton = {
  props: { height: { type: String, default: '1rem' }, rows: { type: Number, default: 1 } },
  template: `<div class="d-grid gap-2"><div v-for="i in rows" :key="i" class="skeleton" :style="{ height: height }"></div></div>`,
}

// Number that counts up smoothly when it first appears or changes ("₹1,200" and "7 days" work too).
export const CountUp = {
  props: { value: { type: [Number, String], default: null }, duration: { type: Number, default: 700 } },
  setup(props) {
    const shown = ref('')
    let raf
    const parse = (v) => {
      const m = String(v).match(/^([^0-9]*)([0-9][0-9,]*)(.*)$/)
      return m ? { pre: m[1], n: Number(m[2].replace(/,/g, '')), post: m[3], comma: m[2].includes(',') } : null
    }
    const fmt = (p, n) => p.pre + (p.comma ? Math.round(n).toLocaleString('en-IN') : Math.round(n)) + p.post
    let from = 0
    watch(() => props.value, (v) => {
      cancelAnimationFrame(raf)
      const p = v === null || v === undefined ? null : parse(v)
      if (!p || matchMedia('(prefers-reduced-motion: reduce)').matches) { shown.value = v ?? '–'; if (p) from = p.n; return }
      const start = performance.now(), a = from, b = p.n
      const step = (t) => {
        const k = Math.min(1, (t - start) / props.duration), e = 1 - Math.pow(1 - k, 3)
        shown.value = fmt(p, a + (b - a) * e)
        if (k < 1) raf = requestAnimationFrame(step); else from = b
      }
      raf = requestAnimationFrame(step)
    }, { immediate: true })
    onBeforeUnmount(() => cancelAnimationFrame(raf))
    return { shown }
  },
  template: `<span class="num">{{ shown }}</span>`,
}

// One surface with several numbers, instead of a row of separate cards.
export const StatStrip = {
  components: { CountUp },
  props: { items: { type: Array, required: true } }, // [{ label, value, icon, hint }]
  template: `
    <div class="stats" :style="{ '--cols': items.length }">
      <div v-for="s in items" :key="s.label" class="stat">
        <div class="stat-label"><i v-if="s.icon" class="bi" :class="s.icon"></i>{{ s.label }}</div>
        <div class="stat-value"><count-up :value="s.value"></count-up></div>
        <div v-if="s.hint" class="stat-hint">{{ s.hint }}</div>
      </div>
    </div>`,
}

export const ToastStack = {
  setup() { return { toasts } },
  template: `
    <div class="toasts" aria-live="polite">
      <transition-group name="toast">
        <div v-for="t in toasts" :key="t.id" class="toast-x" :class="t.type" role="status">
          <i class="bi" :class="t.type === 'danger' ? 'bi-exclamation-circle-fill' : 'bi-check-circle-fill'"></i>
          <span>{{ t.message }}</span>
        </div>
      </transition-group>
    </div>`,
}
