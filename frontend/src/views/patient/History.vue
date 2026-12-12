<template>
  <div>
    <PageHeader title="Treatment history" text="Every visit with diagnosis, prescription and doctor's notes.">
      <button class="btn btn-outline-secondary" :disabled="exporting" @click="startExport"><span v-if="exporting" class="spinner-border spinner-border-sm" /><i v-else class="bi bi-filetype-csv" />Export as CSV</button>
    </PageHeader>
    <div class="row g-4">
      <div class="col-lg-8">
        <div v-if="loading && !data" class="d-grid gap-2"><SkeletonBlock v-for="i in 3" :key="i" height="6rem" /></div>
        <HistoryTimeline v-else :items="visits" @open="viewing = $event" />
      </div>
      <div class="col-lg-4">
        <div class="app-card">
          <div class="app-card-header"><div><h2 class="app-card-title">Exports</h2><p class="app-card-sub">CSV files are prepared in the background. You also get a notification.</p></div></div>
          <div class="app-card-body">
            <EmptyState v-if="!jobs.length" icon="bi-file-earmark-arrow-down" title="No exports yet" />
            <div v-for="j in jobs" :key="j.id" class="d-flex align-items-center gap-2 py-2 border-bottom">
              <span class="icon-tile"><i class="bi" :class="j.status === 'done' ? 'bi-file-earmark-check' : j.status === 'failed' ? 'bi-file-earmark-x' : 'bi-hourglass-split'" /></span>
              <div class="flex-grow-1 min-w-0"><div class="small fw-semibold text-body-emphasis text-truncate">{{ j.file_name ?? `Export #${j.id}` }}</div><div class="small text-secondary">{{ fmtDateTime(j.created_at) }} · {{ j.status }}</div></div>
              <button v-if="j.status === 'done'" class="btn btn-sm btn-soft" @click="download(j)"><i class="bi bi-download" /></button>
            </div>
          </div>
        </div>
      </div>
    </div>
    <AppModal :open="!!viewing" title="Visit details" @close="viewing = null"><VisitDetails v-if="viewing" :apt="viewing" /></AppModal>
  </div>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import AppModal from '@/components/AppModal.vue'
import EmptyState from '@/components/EmptyState.vue'
import HistoryTimeline from '@/components/HistoryTimeline.vue'
import PageHeader from '@/components/PageHeader.vue'
import SkeletonBlock from '@/components/SkeletonBlock.vue'
import VisitDetails from '@/components/VisitDetails.vue'
import { api } from '@/lib/api'
import { fmtDateTime, todayIso } from '@/lib/format'
import { toast, toastError } from '@/lib/store'
import { useFetch } from '@/lib/useFetch'

const { data, loading } = useFetch('/api/patient/history')
const visits = computed(() => (data.value ?? []).filter((a) => a.status !== 'booked' || a.date < todayIso()))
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
  try { await api.post('/api/patient/exports'); toast('Export started. We will let you know when it is ready.'); await loadJobs() } catch (e) { exporting.value = false; toastError(e) }
}
const download = (j) => api.download(`/api/patient/exports/${j.id}/download`, j.file_name).catch(toastError)
onMounted(() => loadJobs().catch(toastError))
onBeforeUnmount(() => clearTimeout(timer))
</script>
