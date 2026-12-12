<template>
  <span class="num">{{ shown }}</span>
</template>

<script>
import { ref, watch, onBeforeUnmount } from 'vue'

// Number that counts up smoothly when it first appears or changes ("₹1,200" and "7 days" work too).
export default {
  name: 'CountUp',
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
}
</script>
