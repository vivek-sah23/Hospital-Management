<template>
  <div>
    <div class="d-none d-md-grid week-grid" :style="{ gridTemplateColumns: '8.5rem repeat(' + week.length + ', minmax(0, 1fr))' }">
      <div></div>
      <div v-for="d in week" :key="d.date" class="text-center pb-1">
        <div class="small fw-semibold text-strong">{{ isNear(d.date) ? relativeDay(d.date) : d.weekday.slice(0, 3) }}</div>
        <div class="xsmall text-secondary num">{{ fmtDate(d.date, { day: 'numeric', month: 'short' }) }}</div>
      </div>
      <template v-for="key in slotKeys" :key="key">
        <div class="d-flex flex-column justify-content-center">
          <div class="small fw-semibold text-strong"><i class="bi me-1 text-secondary" :class="key === 'morning' ? 'bi-sunrise' : 'bi-sunset'"></i>{{ label(key) }}</div>
          <div class="xsmall text-secondary">{{ range(key) }}</div>
        </div>
        <button v-for="d in week" :key="d.date + key" type="button" class="slot" :class="cls(d, key)" :disabled="locked || d.slots[key].status !== 'available'" @click="pick(d, key)">{{ text(d, key) }}</button>
      </template>
    </div>

    <div class="d-md-none d-grid gap-3">
      <div v-for="d in week" :key="d.date">
        <div class="small fw-semibold text-strong mb-2">{{ relativeDay(d.date) }} <span v-if="isNear(d.date)" class="text-secondary fw-normal">· {{ fmtDate(d.date, { day: 'numeric', month: 'short' }) }}</span></div>
        <div class="d-grid gap-2" style="grid-template-columns: 1fr 1fr">
          <button v-for="key in slotKeys" :key="key" type="button" class="slot text-start px-3" :class="cls(d, key)" :disabled="locked || d.slots[key].status !== 'available'" @click="pick(d, key)">
            <div>{{ label(key) }}</div>
            <div class="xsmall fw-normal">{{ d.slots[key].status === 'available' ? range(key) : text(d, key) }}</div>
          </button>
        </div>
      </div>
    </div>

    <div class="d-flex flex-wrap gap-3 mt-3 xsmall text-secondary">
      <span><span class="legend" style="border: 1px solid var(--border-strong); background: var(--surface)"></span>Available</span>
      <span><span class="legend" style="background: var(--accent)"></span>Selected</span>
      <span><span class="legend" style="background: var(--bg-muted)"></span>Booked</span>
      <span><span class="legend" style="border: 1px dashed var(--border-strong)"></span>Not offered</span>
    </div>
  </div>
</template>

<script>
// Week grid of morning/evening blocks. Desktop: table-like grid. Mobile: one row per day.
import { fmtDate, relativeDay } from '../lib/format.js'

export default {
  props: { week: { type: Array, required: true }, modelValue: Object, locked: Boolean },
  emits: ['update:modelValue'],
  setup(props, { emit }) {
    const slotKeys = ['morning', 'evening']
    const first = (key) => (props.week[0] && props.week[0].slots[key]) || {}
    const label = (key) => first(key).label || key
    const range = (key) => first(key).range || ''
    const selected = (d, key) => !!props.modelValue && props.modelValue.date === d.date && props.modelValue.slot === key
    const cls = (d, key) => [d.slots[key].status, { selected: selected(d, key) }]
    const text = (d, key) => (selected(d, key) ? 'Selected' : { available: 'Available', booked: 'Booked', unavailable: '—' }[d.slots[key].status])
    const pick = (d, key) => emit('update:modelValue', { date: d.date, slot: key, label: d.slots[key].label, range: d.slots[key].range })
    const isNear = (iso) => ['Today', 'Tomorrow'].includes(relativeDay(iso))
    return { slotKeys, label, range, cls, text, pick, fmtDate, relativeDay, isNear }
  },
}
</script>
