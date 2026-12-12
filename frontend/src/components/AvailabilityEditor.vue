<template>
  <div>
    <div v-if="loading" class="d-grid gap-2"><SkeletonBlock v-for="i in 7" :key="i" height="3.25rem" /></div>
    <template v-else-if="state">
      <div class="d-flex flex-wrap gap-2 mb-3">
        <button type="button" class="btn btn-sm btn-outline-secondary" @click="setAll(true)"><i class="bi bi-check2-all" />Open all</button>
        <button type="button" class="btn btn-sm btn-outline-secondary" @click="setAll(false)"><i class="bi bi-x-circle" />Clear all</button>
        <span class="ms-auto small text-secondary align-self-center fw-num">{{ count }} of {{ state.days.length * 2 }} blocks open</span>
      </div>
      <div class="d-grid gap-2">
        <div v-for="d in state.days" :key="d" class="day-row">
          <div class="min-w-0">
            <div class="fw-semibold text-body-emphasis">{{ relativeDay(d) }}</div>
            <div class="small text-secondary">{{ fmtDate(d, { weekday: 'long', day: 'numeric', month: 'short' }) }}</div>
          </div>
          <label v-for="key in ['morning', 'evening']" :key="key" class="slot-toggle" :class="{ on: sel[d][key], locked: isBooked(d, key) }">
            <input v-model="sel[d][key]" class="form-check-input m-0" type="checkbox" role="switch" :disabled="isBooked(d, key)" />
            <span>
              <span class="d-block small fw-semibold">{{ key === 'morning' ? 'Morning' : 'Evening' }}</span>
              <span class="d-block small text-secondary">{{ isBooked(d, key) ? 'Booked, kept open' : key === 'morning' ? '08:00 – 12:00' : '16:00 – 21:00' }}</span>
            </span>
          </label>
        </div>
      </div>
      <div class="d-flex justify-content-end mt-3">
        <button class="btn btn-primary" :disabled="saving" @click="save"><span v-if="saving" class="spinner-border spinner-border-sm" /><i v-else class="bi bi-floppy" />Save availability</button>
      </div>
    </template>
  </div>
</template>

<script setup>
import { computed, reactive, ref, watch } from 'vue'
import { api } from '@/lib/api'
import { fmtDate, relativeDay } from '@/lib/format'
import { toast, toastError } from '@/lib/store'
import SkeletonBlock from './SkeletonBlock.vue'

const props = defineProps({ url: { type: String, required: true } })
const emit = defineEmits(['saved'])
const state = ref(null)
const sel = reactive({})
const loading = ref(true)
const saving = ref(false)

async function load() {
  loading.value = true
  try {
    state.value = await api.get(props.url)
    for (const d of state.value.days) sel[d] = { morning: !!state.value.selected[d]?.morning, evening: !!state.value.selected[d]?.evening }
  } catch (e) { toastError(e) } finally { loading.value = false }
}
watch(() => props.url, load, { immediate: true })

const isBooked = (d, key) => !!state.value?.booked[d]?.[key]
const count = computed(() => Object.values(sel).reduce((n, v) => n + (v.morning ? 1 : 0) + (v.evening ? 1 : 0), 0))
function setAll(on) { for (const d of state.value.days) for (const k of ['morning', 'evening']) if (!isBooked(d, k)) sel[d][k] = on }

async function save() {
  saving.value = true
  const slots = Object.entries(sel).flatMap(([date, v]) => ['morning', 'evening'].filter((k) => v[k]).map((slot) => ({ date, slot })))
  try { const r = await api.put(props.url, { slots }); toast(r.message); emit('saved') } catch (e) { toastError(e) } finally { saving.value = false }
}
</script>

<style scoped>
.day-row { display: grid; grid-template-columns: minmax(8rem, 1fr) 1fr 1fr; gap: 0.6rem; align-items: center; padding: 0.6rem 0.75rem; border: 1px solid var(--bs-border-color); border-radius: 0.75rem; }
@media (max-width: 575px) { .day-row { grid-template-columns: 1fr 1fr; } .day-row > :first-child { grid-column: 1 / -1; } }
.slot-toggle { display: flex; align-items: center; gap: 0.6rem; padding: 0.5rem 0.65rem; border-radius: 0.6rem; background: var(--app-muted-bg); cursor: pointer; transition: background 0.15s; }
.slot-toggle.on { background: var(--app-accent-soft); }
.slot-toggle.on .fw-semibold { color: var(--app-accent-strong); }
.slot-toggle.locked { cursor: not-allowed; opacity: 0.85; }
</style>
