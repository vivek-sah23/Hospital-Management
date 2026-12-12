<template>
  <div>
    <!-- desktop: week grid -->
    <div class="d-none d-md-grid week-grid" :style="{ gridTemplateColumns: `9.5rem repeat(${week.length}, 1fr)` }">
      <div />
      <div v-for="d in week" :key="d.date" class="text-center pb-1">
        <div class="small fw-semibold text-body-emphasis">{{ d.weekday.slice(0, 3) }}</div>
        <div class="small text-secondary fw-num">{{ fmtDate(d.date, { day: 'numeric', month: 'short' }) }}</div>
      </div>
      <template v-for="key in slotKeys" :key="key">
        <div class="d-flex flex-column justify-content-center">
          <div class="small fw-semibold text-body-emphasis"><i class="bi me-1" :class="key === 'morning' ? 'bi-sunrise' : 'bi-sunset'" />{{ label(key) }}</div>
          <div class="small text-secondary">{{ range(key) }}</div>
        </div>
        <button v-for="d in week" :key="d.date + key" type="button" class="slot" :class="cls(d, key)"
                :disabled="d.slots[key].status !== 'available'" @click="pick(d, key)">
          {{ text(d, key) }}
        </button>
      </template>
    </div>

    <!-- mobile: list of days -->
    <div class="d-md-none d-grid gap-2">
      <div v-for="d in week" :key="d.date" class="bg-soft rounded-3 p-2">
        <div class="small fw-semibold text-body-emphasis mb-2">{{ relativeDay(d.date) }} <span v-if="['Today', 'Tomorrow'].includes(relativeDay(d.date))" class="text-secondary fw-normal">· {{ fmtDate(d.date, { day: 'numeric', month: 'short' }) }}</span></div>
        <div class="d-grid gap-2" style="grid-template-columns: 1fr 1fr">
          <button v-for="key in slotKeys" :key="key" type="button" class="slot text-start px-2" :class="cls(d, key)"
                  :disabled="d.slots[key].status !== 'available'" @click="pick(d, key)">
            <div class="fw-semibold">{{ label(key) }}</div>
            <div class="small">{{ d.slots[key].status === 'available' ? range(key) : text(d, key) }}</div>
          </button>
        </div>
      </div>
    </div>

    <div class="d-flex flex-wrap gap-3 mt-3 small text-secondary">
      <span><span class="legend free" />Available</span>
      <span><span class="legend booked" />Booked</span>
      <span><span class="legend off" />Not offered</span>
    </div>
  </div>
</template>

<script setup>
import { fmtDate, relativeDay } from '@/lib/format'
const props = defineProps({ week: { type: Array, required: true }, modelValue: Object })
const emit = defineEmits(['update:modelValue'])
const slotKeys = ['morning', 'evening']
const first = (key) => props.week[0]?.slots[key] ?? {}
const label = (key) => first(key).label ?? key
const range = (key) => first(key).range ?? ''
const selected = (d, key) => props.modelValue?.date === d.date && props.modelValue?.slot === key
const cls = (d, key) => [d.slots[key].status, { selected: selected(d, key) }]
const text = (d, key) => selected(d, key) ? 'Selected' : ({ available: 'Available', booked: 'Booked', unavailable: '—' })[d.slots[key].status]
const pick = (d, key) => emit('update:modelValue', { date: d.date, slot: key, label: d.slots[key].label, range: d.slots[key].range })
</script>

<style scoped>
.week-grid { display: grid; gap: 0.5rem; align-items: stretch; }
.slot { border: 1px dashed var(--bs-border-color); border-radius: 0.6rem; background: transparent; color: var(--bs-secondary-color); font-size: 0.8rem; font-weight: 600; padding: 0.7rem 0.25rem; transition: all 0.15s; }
.slot.available { border: 1px solid var(--slot-free-border); background: var(--slot-free-bg); color: var(--slot-free-text); cursor: pointer; }
.slot.available:hover { transform: translateY(-1px); box-shadow: var(--app-shadow-lg); }
.slot.booked { border-style: solid; border-color: transparent; background: var(--slot-booked-bg); color: var(--slot-booked-text); }
.slot.selected { background: var(--app-accent); border-color: var(--app-accent); color: var(--bs-body-bg); box-shadow: 0 0 0 4px var(--app-accent-soft); }
.slot:disabled { cursor: not-allowed; }
.legend { display: inline-block; width: 0.75rem; height: 0.75rem; border-radius: 0.2rem; margin-right: 0.35rem; vertical-align: -1px; }
.legend.free { background: var(--slot-free-bg); border: 1px solid var(--slot-free-border); }
.legend.booked { background: var(--slot-booked-bg); border: 1px solid var(--slot-booked-text); }
.legend.off { border: 1px dashed var(--bs-border-color); }
</style>
