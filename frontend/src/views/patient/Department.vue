<template>
  <div>
    <router-link to="/patient/doctors" class="back-link"><i class="bi bi-arrow-left"></i>All doctors</router-link>
    <skeleton v-if="loading && !data" height="4rem"></skeleton>
    <empty-state v-else-if="error" icon="bi-exclamation-triangle" title="Could not load department" :text="error.message"></empty-state>
    <template v-else-if="data">
      <div class="d-flex gap-3 align-items-center mb-4">
        <span class="ico tone-accent" style="width: 3rem; height: 3rem; font-size: 1.4rem"><i class="bi" :class="deptIcon(data.department.name)"></i></span>
        <div class="min-w-0"><h1 class="h3 mb-1">{{ data.department.name }}</h1><p class="text-secondary mb-0">{{ data.department.description || 'Expert consultation and follow-up care.' }}</p></div>
      </div>
      <section class="panel">
        <div class="panel-head"><h2>Doctors <span class="text-secondary fw-normal num">{{ data.doctors.length }}</span></h2></div>
        <empty-state v-if="!data.doctors.length" icon="bi-person-x" title="No doctors yet"></empty-state>
        <doctor-card v-for="d in data.doctors" :key="d.id" :doctor="d"></doctor-card>
      </section>
    </template>
  </div>
</template>

<script>
import { useRoute } from 'vue-router'
import DoctorCard from '../../components/DoctorCard.vue'
import EmptyState from '../../components/EmptyState.vue'
import Skeleton from '../../components/SkeletonBlock.vue'
import { deptIcon } from '../../lib/format.js'
import { useFetch } from '../../lib/useFetch.js'

export default {
  components: { DoctorCard, EmptyState, Skeleton },
  setup() {
    const route = useRoute()
    const { data, loading, error } = useFetch(() => '/api/departments/' + route.params.id)
    return { data, loading, error, deptIcon }
  },
}
</script>
