<template>
  <div :style="{ height: height, position: 'relative' }"><canvas ref="canvas"></canvas></div>
</template>

<script>
// Chart.js bar chart (loaded from CDN as window.Chart). Colours come from CSS variables, so it follows the theme.
import { onBeforeUnmount, onMounted, ref, watch, markRaw } from 'vue'
import { theme } from '../lib/store.js'

export default {
  props: {
    labels: { type: Array, default: () => [] },
    values: { type: Array, default: () => [] },
    colors: { type: Array, default: () => [] }, // CSS variable names per bar, e.g. '--chart-1'
    horizontal: Boolean,
    height: { type: String, default: '240px' },
  },
  setup(props) {
    const canvas = ref(null)
    let chart = null
    const css = (v) => getComputedStyle(document.documentElement).getPropertyValue(v).trim()
    function render() {
      if (!canvas.value || !window.Chart) return
      if (chart) chart.destroy()
      const text = css('--chart-text'); const grid = css('--chart-grid')
      const font = { family: 'Inter Variable, Inter, system-ui, sans-serif', size: 12 }
      chart = markRaw(new window.Chart(canvas.value, {
        type: 'bar',
        data: { labels: props.labels, datasets: [{ data: props.values, backgroundColor: props.values.map((_, i) => css(props.colors[i] || '--chart-1')), borderRadius: 4, maxBarThickness: 28 }] },
        options: {
          indexAxis: props.horizontal ? 'y' : 'x',
          maintainAspectRatio: false,
          animation: { duration: 300 },
          plugins: { legend: { display: false }, tooltip: { padding: 10, cornerRadius: 8, displayColors: false } },
          scales: {
            x: { grid: { display: props.horizontal, color: grid }, border: { display: false }, ticks: { color: text, precision: 0, font: font, maxRotation: 0, autoSkipPadding: 8 } },
            y: { grid: { display: !props.horizontal, color: grid }, border: { display: false }, beginAtZero: true, ticks: { color: text, precision: 0, font: font } },
          },
        },
      }))
    }
    onMounted(render)
    watch(() => [props.labels, props.values, theme.mode], () => requestAnimationFrame(render), { deep: true })
    onBeforeUnmount(() => { if (chart) chart.destroy() })
    return { canvas }
  },
}
</script>
