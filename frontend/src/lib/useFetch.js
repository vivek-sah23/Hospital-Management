// Tiny data-loading helper: { data, loading, error, reload }.
// Re-runs when the URL getter changes. Old responses that arrive late are ignored,
// so fast typing in a search box never shows stale results. A page you visited
// before shows its last data at once and refreshes quietly in the background.
import { ref, watch } from 'vue'
import { api, responseCache } from './api.js'

export function useFetch(source, { immediate = true } = {}) {
  const data = ref(null)
  const loading = ref(false)
  const error = ref(null)
  const getUrl = typeof source === 'function' ? source : () => source
  let seq = 0
  async function reload() {
    const url = getUrl()
    const id = ++seq
    if (!url) { loading.value = false; return }
    if (responseCache.has(url)) data.value = responseCache.get(url)
    loading.value = true
    error.value = null
    try {
      const res = await api.get(url)
      if (id === seq) data.value = res
    } catch (e) {
      if (id === seq) error.value = e
    } finally {
      if (id === seq) loading.value = false
    }
  }
  watch(getUrl, reload, { immediate })
  return { data, loading, error, reload }
}

export function debounced(getter, ms = 250) {
  const v = ref(getter())
  let t
  watch(getter, (nv) => { clearTimeout(t); t = setTimeout(() => { v.value = nv }, ms) })
  return v
}
