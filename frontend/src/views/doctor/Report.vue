<template>
  <div>
    <PageHeader title="Monthly report" text="The same activity report that is emailed to you on the 1st of every month.">
      <input v-model="month" type="month" class="form-control" style="width: auto" :max="thisMonth" aria-label="Month" />
    </PageHeader>
    <div class="app-card overflow-hidden">
      <SkeletonBlock v-if="loading" height="30rem" />
      <EmptyState v-else-if="err" icon="bi-exclamation-triangle" title="Could not load report" :text="err" />
      <iframe v-else :srcdoc="html" title="Monthly report" class="w-100 d-block report" />
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import EmptyState from '@/components/EmptyState.vue'
import PageHeader from '@/components/PageHeader.vue'
import SkeletonBlock from '@/components/SkeletonBlock.vue'
import { api } from '@/lib/api'

const now = new Date()
const thisMonth = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}`
const prev = new Date(now.getFullYear(), now.getMonth() - 1, 1)
const month = ref(`${prev.getFullYear()}-${String(prev.getMonth() + 1).padStart(2, '0')}`)
const html = ref(''); const loading = ref(true); const err = ref('')
watch(month, async (m) => {
  loading.value = true; err.value = ''
  try { html.value = await api.html(`/api/doctor/report?month=${m}`) } catch (e) { err.value = e.message } finally { loading.value = false }
}, { immediate: true })
</script>

<style scoped>
.report { height: 75vh; border: 0; background: #fff; }
</style>
