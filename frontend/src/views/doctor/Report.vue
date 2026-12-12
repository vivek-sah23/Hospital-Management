<template>
  <div>
    <page-header title="Monthly report" text="The same activity report that is emailed to you on the 1st of every month.">
      <input v-model="month" type="month" class="form-control" style="width: auto" :max="thisMonth" aria-label="Month" />
    </page-header>
    <section class="panel overflow-hidden">
      <div v-if="loading" class="p-3"><skeleton height="28rem"></skeleton></div>
      <empty-state v-else-if="err" icon="bi-exclamation-triangle" title="Could not load the report" :text="err"></empty-state>
      <iframe v-else :srcdoc="html" title="Monthly report" class="w-100 d-block" style="height: 75vh; border: 0; background: #fff"></iframe>
    </section>
  </div>
</template>

<script>
import { ref, watch } from 'vue'
import EmptyState from '../../components/EmptyState.vue'
import PageHeader from '../../components/PageHeader.vue'
import Skeleton from '../../components/SkeletonBlock.vue'
import { api } from '../../lib/api.js'

export default {
  components: { EmptyState, PageHeader, Skeleton },
  setup() {
    const now = new Date()
    const pad = (n) => String(n).padStart(2, '0')
    const thisMonth = now.getFullYear() + '-' + pad(now.getMonth() + 1)
    const prev = new Date(now.getFullYear(), now.getMonth() - 1, 1)
    const month = ref(prev.getFullYear() + '-' + pad(prev.getMonth() + 1))
    const html = ref(''); const loading = ref(true); const err = ref('')
    let seq = 0
    watch(month, async (m) => {
      if (!m) return
      const id = ++seq
      loading.value = true; err.value = ''
      try { const r = await api.get('/api/doctor/report?month=' + m); if (id === seq) html.value = r } catch (e) { if (id === seq) err.value = e.message } finally { if (id === seq) loading.value = false }
    }, { immediate: true })
    return { month, thisMonth, html, loading, err }
  },
}
</script>
