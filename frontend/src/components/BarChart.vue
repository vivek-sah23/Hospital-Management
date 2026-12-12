<template>
  <div :style="{ height }"><canvas ref="canvas" /></div>
</template>

<script setup>
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { BarController, BarElement, CategoryScale, Chart, LinearScale, Tooltip } from 'chart.js'
import { theme } from '@/lib/store'

Chart.register(BarController, BarElement, CategoryScale, LinearScale, Tooltip)
const props = defineProps({
  labels: { type: Array, default: () => [] },
  values: { type: Array, default: () => [] },
  colors: { type: Array, default: () => [] }, // CSS var names per bar, e.g. '--chart-1'
  horizontal: Boolean,
  height: { type: String, default: '240px' },
})
const canvas = ref(null)
let chart

const css = (v) => getComputedStyle(document.documentElement).getPropertyValue(v).trim()

function render() {
  chart?.destroy()
  const text = css('--chart-text'); const grid = css('--chart-grid')
  const bg = props.values.map((_, i) => css(props.colors[i] ?? '--chart-1'))
  chart = new Chart(canvas.value, {
    type: 'bar',
    data: { labels: props.labels, datasets: [{ data: props.values, backgroundColor: bg, borderRadius: 6, maxBarThickness: 36 }] },
    options: {
      indexAxis: props.horizontal ? 'y' : 'x',
      maintainAspectRatio: false,
      animation: { duration: 400 },
      plugins: { legend: { display: false }, tooltip: { padding: 10, cornerRadius: 8, displayColors: false } },
      scales: {
        x: { grid: { display: props.horizontal, color: grid }, border: { display: false }, ticks: { color: text, precision: 0, font: { family: 'Inter Variable', size: 12 } } },
        y: { grid: { display: !props.horizontal, color: grid }, border: { display: false }, beginAtZero: true, ticks: { color: text, precision: 0, font: { family: 'Inter Variable', size: 12 } } },
      },
    },
  })
}
onMounted(render)
watch(() => [props.labels, props.values, theme.mode], () => requestAnimationFrame(render), { deep: true })
onBeforeUnmount(() => chart?.destroy())
</script>
