// Tiny data-loading composable: { data, loading, error, reload }. Re-runs when the source getter changes.
import { ref, watch } from 'vue'
import { api } from './api'

export function useFetch(source, { immediate = true } = {}) {
  const data = ref(null)
  const loading = ref(false)
  const error = ref(null)
  const getUrl = typeof source === 'function' ? source : () => source
  async function reload() {
    const url = getUrl()
    if (!url) return
    loading.value = true
    error.value = null
    try { data.value = await api.get(url) } catch (e) { error.value = e } finally { loading.value = false }
  }
  watch(getUrl, reload, { immediate })
  return { data, loading, error, reload }
}

export function debounced(getter, ms = 300) {
  const v = ref(getter())
  let t
  watch(getter, (nv) => { clearTimeout(t); t = setTimeout(() => { v.value = nv }, ms) })
  return v
}
