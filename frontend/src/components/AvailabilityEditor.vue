<template>
  <div>
    <div v-if="loading" class="p-3"><skeleton height="3rem" :rows="7"></skeleton></div>
    <template v-else-if="state">
      <div class="toolbar">
        <button type="button" class="btn btn-sm btn-secondary" @click="setAll(true)"><i class="bi bi-check2-all"></i>Open all</button>
        <button type="button" class="btn btn-sm btn-secondary" @click="setAll(false)"><i class="bi bi-x-circle"></i>Clear all</button>
        <span class="ms-auto small text-secondary num">{{ count }} of {{ state.days.length * 2 }} blocks open</span>
      </div>
      <div v-for="d in state.days" :key="d" class="day-row">
        <div class="min-w-0">
          <div class="fw-semibold text-strong">{{ relativeDay(d) }}</div>
          <div class="xsmall text-secondary">{{ fmtDate(d, { weekday: 'long', day: 'numeric', month: 'short' }) }}</div>
        </div>
        <label v-for="key in ['morning', 'evening']" :key="key" class="slot-toggle" :class="{ on: sel[d][key], locked: isBooked(d, key) }">
          <span class="form-check form-switch m-0 p-0"><input v-model="sel[d][key]" class="form-check-input m-0" type="checkbox" role="switch" :disabled="isBooked(d, key)" /></span>
          <span class="min-w-0">
            <span class="d-block small fw-semibold text-strong">{{ key === 'morning' ? 'Morning' : 'Evening' }}</span>
            <span class="d-block xsmall text-secondary">{{ isBooked(d, key) ? 'Booked, kept open' : (key === 'morning' ? '08:00 – 12:00' : '16:00 – 21:00') }}</span>
          </span>
        </label>
      </div>
      <div class="panel-foot d-flex justify-content-end">
        <button class="btn btn-primary" :disabled="saving" @click="save"><span v-if="saving" class="spinner-border spinner-border-sm"></span><i v-else class="bi bi-check2"></i>Save availability</button>
      </div>
    </template>
  </div>
</template>

<script>
// Toggle morning/evening blocks for the next 7 days and save them (doctor and admin).
import { computed, reactive, ref, watch } from 'vue'
import { api } from '../lib/api.js'
import { fmtDate, relativeDay } from '../lib/format.js'
import { toast, toastError } from '../lib/store.js'
import Skeleton from './SkeletonBlock.vue'

export default {
  components: { Skeleton },
  props: { url: { type: String, required: true }, flush: Boolean },
  emits: ['saved'],
  setup(props, { emit }) {
    const state = ref(null)
    const sel = reactive({})
    const loading = ref(true)
    const saving = ref(false)
    async function load() {
      loading.value = true
      try {
        state.value = await api.get(props.url)
        for (const d of state.value.days) sel[d] = { morning: !!(state.value.selected[d] || {}).morning, evening: !!(state.value.selected[d] || {}).evening }
      } catch (e) { toastError(e) } finally { loading.value = false }
    }
    watch(() => props.url, load, { immediate: true })
    const isBooked = (d, key) => !!(state.value && state.value.booked[d] && state.value.booked[d][key])
    const count = computed(() => Object.values(sel).reduce((n, v) => n + (v.morning ? 1 : 0) + (v.evening ? 1 : 0), 0))
    function setAll(on) { for (const d of state.value.days) for (const k of ['morning', 'evening']) if (!isBooked(d, k)) sel[d][k] = on }
    async function save() {
      saving.value = true
      const slots = Object.entries(sel).flatMap(([date, v]) => ['morning', 'evening'].filter((k) => v[k]).map((slot) => ({ date, slot })))
      try { const r = await api.put(props.url, { slots }); toast(r.message); emit('saved') } catch (e) { toastError(e) } finally { saving.value = false }
    }
    return { state, sel, loading, saving, isBooked, count, setAll, save, fmtDate, relativeDay }
  },
}
</script>
