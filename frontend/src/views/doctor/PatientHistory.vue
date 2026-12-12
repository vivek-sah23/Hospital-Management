<template>
  <div>
    <RouterLink to="/doctor/patients" class="small text-secondary"><i class="bi bi-arrow-left me-1" />My patients</RouterLink>
    <SkeletonBlock v-if="loading && !data" height="14rem" class="mt-3" />
    <EmptyState v-else-if="error" icon="bi-lock" title="Can't open this history" :text="error.message" />
    <template v-else-if="data">
      <div class="app-card p-4 my-3 d-flex flex-wrap gap-3 align-items-center">
        <UserAvatar :name="data.patient.full_name" size="3.5rem" />
        <div class="flex-grow-1"><h1 class="h4 fw-bold mb-0">{{ data.patient.full_name }}</h1><div class="small text-secondary">Patient #{{ data.patient.id }}</div></div>
        <div class="d-flex flex-wrap gap-2">
          <span v-for="c in chips" :key="c" class="badge-status bg-body-tertiary text-body-emphasis border">{{ c }}</span>
        </div>
      </div>
      <h2 class="h6 fw-semibold text-secondary text-uppercase small mb-3">All visits ({{ data.appointments.length }})</h2>
      <HistoryTimeline :items="data.appointments" @open="viewing = $event" />
    </template>
    <AppModal :open="!!viewing" title="Visit details" @close="viewing = null"><VisitDetails v-if="viewing" :apt="viewing" /></AppModal>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useRoute } from 'vue-router'
import AppModal from '@/components/AppModal.vue'
import EmptyState from '@/components/EmptyState.vue'
import HistoryTimeline from '@/components/HistoryTimeline.vue'
import SkeletonBlock from '@/components/SkeletonBlock.vue'
import UserAvatar from '@/components/UserAvatar.vue'
import VisitDetails from '@/components/VisitDetails.vue'
import { useFetch } from '@/lib/useFetch'
const route = useRoute()
const { data, loading, error } = useFetch(() => `/api/doctor/patients/${route.params.id}/history`)
const viewing = ref(null)
const chips = computed(() => { const p = data.value.patient; return [p.age && `${p.age} yrs`, p.gender, p.blood_group && `Blood ${p.blood_group}`, p.phone].filter(Boolean) })
</script>
