<template>
  <router-link :to="'/patient/doctors/' + doctor.id" class="list-row">
    <user-avatar :name="doctor.full_name" size="2.5rem"></user-avatar>
    <div class="min-w-0 flex-grow-1">
      <div class="person-name">{{ doctor.full_name }}</div>
      <div class="person-sub">{{ doctor.specialization }}<span v-if="doctor.department"> · {{ doctor.department }}</span> · {{ doctor.experience_years }} yrs exp.</div>
    </div>
    <div class="d-none d-sm-block text-end me-2">
      <div class="small fw-semibold text-strong num">{{ inr(doctor.consultation_fee) }}</div>
      <div class="xsmall text-secondary">per visit</div>
    </div>
    <span class="badge-dot d-none d-md-inline-flex" :class="doctor.free_slots ? 'tone-green' : 'tone-gray'">{{ doctor.free_slots ? doctor.free_slots + ' open slots' : 'Fully booked' }}</span>
    <i class="bi bi-chevron-right text-secondary"></i>
  </router-link>
</template>

<script>
import { deptIcon, inr } from '../lib/format.js'
import UserAvatar from './UserAvatar.vue'

// One doctor in a list: a clickable row, not a card.
export default {
  components: { UserAvatar },
  props: { doctor: { type: Object, required: true } },
  setup() { return { deptIcon, inr } },
}
</script>
