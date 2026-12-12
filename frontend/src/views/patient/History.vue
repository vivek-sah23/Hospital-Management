<template>
  <div>
    <page-header title="Medical history" text="Every visit with diagnosis, prescription and the doctor's notes.">
      <button class="btn btn-secondary" :disabled="exporting" @click="startExport"><span v-if="exporting" class="spinner-border spinner-border-sm"></span><i v-else class="bi bi-download"></i>Export CSV</button>
    </page-header>
    <div class="row g-4">
      <div class="col-lg-8">
        <section class="panel"><div class="panel-body pt-4">
          <skeleton v-if="loading && !data" height="4rem" :rows="3"></skeleton>
          <history-timeline v-else :items="visits" @open="viewing = $event"></history-timeline>
        </div></section>
      </div>
      <div class="col-lg-4">
        <section class="panel">
          <div class="panel-head"><div><h2>Exports</h2><p class="section-sub">Prepared in the background</p></div></div>
          <empty-state v-if="!jobs.length" icon="bi-file-earmark-arrow-down" title="No exports yet" text="Click Export CSV to download your history."></empty-state>
          <div v-for="j in jobs" :key="j.id" class="list-row">
            <span class="ico" :class="j.status === 'done' ? 'tone-green' : j.status === 'failed' ? 'tone-red' : 'tone-amber'"><i class="bi" :class="j.status === 'done' ? 'bi-file-earmark-check' : j.status === 'failed' ? 'bi-file-earmark-x' : 'bi-hourglass-split'"></i></span>
            <div class="flex-grow-1 min-w-0"><div class="small fw-medium text-strong text-truncate">{{ j.file_name || 'Export #' + j.id }}</div><div class="xsmall text-secondary">{{ fmtDateTime(j.created_at) }} · {{ j.status }}</div></div>
            <button v-if="j.status === 'done'" class="btn btn-sm btn-ghost btn-icon" aria-label="Download" @click="download(j)"><i class="bi bi-download"></i></button>
          </div>
        </section>
      </div>
    </div>
    <app-modal :open="!!viewing" title="Visit details" @close="viewing = null"><visit-details v-if="viewing" :apt="viewing"></visit-details></app-modal>
  </div>
</template>

<script>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import AppModal from '../../components/AppModal.vue'
import HistoryTimeline from '../../components/HistoryTimeline.vue'
import VisitDetails from '../../components/VisitDetails.vue'
import EmptyState from '../../components/EmptyState.vue'
import PageHeader from '../../components/PageHeader.vue'
import Skeleton from '../../components/SkeletonBlock.vue'
import { api } from '../../lib/api.js'
import { fmtDateTime, todayIso } from '../../lib/format.js'
import { toast, toastError } from '../../lib/store.js'
import { useFetch } from '../../lib/useFetch.js'

export default {
  components: { AppModal, HistoryTimeline, VisitDetails, EmptyState, PageHeader, Skeleton },
  setup() {
    const { data, loading } = useFetch('/api/patient/history')
    const visits = computed(() => (data.value || []).filter((a) => a.status !== 'booked' || a.date < todayIso()))
    const viewing = ref(null)
    const jobs = ref([]); const exporting = ref(false)
    let timer
    async function loadJobs() {
      jobs.value = await api.get('/api/patient/exports')
      clearTimeout(timer)
      if (jobs.value.some((j) => j.status === 'pending' || j.status === 'running')) timer = setTimeout(loadJobs, 1500)
      else exporting.value = false
    }
    async function startExport() {
      exporting.value = true
      try { await api.post('/api/patient/exports'); toast('Export started. You will be notified when it is ready.'); await loadJobs() } catch (e) { exporting.value = false; toastError(e) }
    }
    const download = (j) => api.download('/api/patient/exports/' + j.id + '/download', j.file_name).catch(toastError)
    onMounted(() => loadJobs().catch(toastError))
    onBeforeUnmount(() => clearTimeout(timer))
    return { data, loading, visits, viewing, jobs, exporting, startExport, download, fmtDateTime }
  },
}
</script>
