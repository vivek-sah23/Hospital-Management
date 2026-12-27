<template>
  <div>
    <page-header title="Monthly report" text="The same activity report that is emailed to you on the 1st of every month.">
      <input v-model="month" type="month" class="form-control" style="width: auto" :max="thisMonth" aria-label="Month" />
    </page-header>
    <div v-if="loading"><skeleton height="20rem"></skeleton></div>
    <section v-else-if="err" class="panel"><empty-state icon="bi-exclamation-triangle" title="Could not load the report" :text="err"></empty-state></section>
    <template v-else>
      <div class="stats mb-4" style="--cols: 4">
        <div v-for="s in data.summary" :key="s.label" class="stat"><div class="stat-label">{{ s.label }}</div><div class="stat-value">{{ s.value }}</div></div>
      </div>
      <section class="panel">
        <div class="panel-head"><div><h2>Visits in {{ data.month_label }}</h2><p class="section-sub">Every appointment you had this month, with its outcome.</p></div></div>
        <empty-state v-if="!data.appointments.length" icon="bi-calendar2" title="No appointments this month"></empty-state>
        <div v-else class="table-wrap">
          <table class="table">
            <thead><tr><th>Date</th><th>Patient</th><th>Status</th><th>Diagnosis</th><th>Prescription</th></tr></thead>
            <tbody>
              <tr v-for="a in data.appointments" :key="a.id">
                <td class="text-nowrap">{{ fmtDate(a.date) }}</td>
                <td class="fw-semibold">{{ a.patient }}</td>
                <td><status-badge :status="a.status"></status-badge></td>
                <td>{{ a.diagnosis || '–' }}</td>
                <td>{{ a.prescription || '–' }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>
    </template>
  </div>
</template>

<script>
import { ref, watch } from 'vue'
import EmptyState from '../../components/EmptyState.vue'
import PageHeader from '../../components/PageHeader.vue'
import Skeleton from '../../components/SkeletonBlock.vue'
import StatusBadge from '../../components/StatusBadge.vue'
import { api } from '../../lib/api.js'
import { fmtDate } from '../../lib/format.js'

// Drawn with the app's own styles, so it follows light and dark mode. The email uses the same data.
export default {
  components: { EmptyState, PageHeader, Skeleton, StatusBadge },
  setup() {
    const now = new Date()
    const pad = (n) => String(n).padStart(2, '0')
    const thisMonth = now.getFullYear() + '-' + pad(now.getMonth() + 1)
    const prev = new Date(now.getFullYear(), now.getMonth() - 1, 1)
    const month = ref(prev.getFullYear() + '-' + pad(prev.getMonth() + 1))
    const data = ref(null); const loading = ref(true); const err = ref('')
    let seq = 0
    watch(month, async (m) => {
      if (!m) return
      const id = ++seq
      loading.value = true; err.value = ''
      try { const r = await api.get('/api/doctor/report?format=json&month=' + m); if (id === seq) data.value = r } catch (e) { if (id === seq) err.value = e.message } finally { if (id === seq) loading.value = false }
    }, { immediate: true })
    return { month, thisMonth, data, loading, err, fmtDate }
  },
}
</script>
