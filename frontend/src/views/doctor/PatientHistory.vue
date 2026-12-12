<template>
  <div>
    <router-link to="/doctor/patients" class="back-link"><i class="bi bi-arrow-left"></i>My patients</router-link>
    <skeleton v-if="loading && !data" height="10rem"></skeleton>
    <empty-state v-else-if="error" icon="bi-lock" title="Can't open this history" :text="error.message"></empty-state>
    <template v-else-if="data">
      <div class="d-flex flex-wrap gap-3 align-items-center mb-4">
        <user-avatar :name="data.patient.full_name" size="3.25rem"></user-avatar>
        <div class="min-w-0 flex-grow-1"><h1 class="h3 mb-1">{{ data.patient.full_name }}</h1><div class="small text-secondary">Patient #{{ data.patient.id }}</div></div>
        <div class="d-flex flex-wrap gap-2"><span v-for="c in chips" :key="c" class="chip">{{ c }}</span></div>
      </div>
      <section class="panel">
        <div class="panel-head"><h2>All visits <span class="text-secondary fw-normal num">{{ data.appointments.length }}</span></h2></div>
        <div class="panel-body pt-4"><history-timeline :items="data.appointments" @open="viewing = $event"></history-timeline></div>
      </section>
    </template>
    <app-modal :open="!!viewing" title="Visit details" @close="viewing = null"><visit-details v-if="viewing" :apt="viewing"></visit-details></app-modal>
  </div>
</template>

<script>
import { computed, ref } from 'vue'
import { useRoute } from 'vue-router'
import AppModal from '../../components/AppModal.vue'
import HistoryTimeline from '../../components/HistoryTimeline.vue'
import VisitDetails from '../../components/VisitDetails.vue'
import EmptyState from '../../components/EmptyState.vue'
import Skeleton from '../../components/SkeletonBlock.vue'
import UserAvatar from '../../components/UserAvatar.vue'
import { useFetch } from '../../lib/useFetch.js'

export default {
  components: { AppModal, HistoryTimeline, VisitDetails, EmptyState, Skeleton, UserAvatar },
  setup() {
    const route = useRoute()
    const { data, loading, error } = useFetch(() => '/api/doctor/patients/' + route.params.id + '/history')
    const viewing = ref(null)
    const chips = computed(() => { const p = data.value.patient; return [p.age && p.age + ' yrs', p.gender, p.blood_group && 'Blood ' + p.blood_group, p.phone].filter(Boolean) })
    return { data, loading, error, viewing, chips }
  },
}
</script>
