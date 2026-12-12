<template>
  <div>
    <page-header title="Doctors" text="Add, edit, blacklist or remove doctors, and manage their availability.">
      <button class="btn btn-primary" @click="openForm(null)"><i class="bi bi-plus-lg"></i>Add doctor</button>
    </page-header>
    <section class="panel">
      <div class="toolbar">
        <div class="input-icon"><i class="bi bi-search"></i><input v-model="q" class="form-control" placeholder="Search by name or specialization" aria-label="Search doctors" /></div>
        <span class="ms-auto small text-secondary"><span class="num fw-semibold text-strong">{{ data ? data.length : 0 }}</span> doctors</span>
      </div>
      <div :style="{ visibility: loading && data ? 'visible' : 'hidden' }" class="loading-bar"></div>
      <div v-if="loading && !data" class="p-3"><skeleton height="2.75rem" :rows="5"></skeleton></div>
      <empty-state v-else-if="!data || !data.length" icon="bi-person-x" title="No doctors found" text="Try a different name or specialization."></empty-state>
      <div v-else class="table-wrap">
        <table class="table align-middle">
          <thead><tr><th>Doctor</th><th class="d-none d-md-table-cell">Department</th><th class="d-none d-lg-table-cell">Experience</th><th class="d-none d-lg-table-cell">Fee</th><th>Status</th><th style="width: 3rem"></th></tr></thead>
          <tbody>
            <tr v-for="d in data" :key="d.id">
              <td><div class="person"><user-avatar :name="d.full_name" size="2rem"></user-avatar><div class="min-w-0"><div class="person-name">{{ d.full_name }}</div><div class="person-sub">{{ d.specialization }} · @{{ d.username }}</div></div></div></td>
              <td class="d-none d-md-table-cell text-2">{{ d.department || '—' }}</td>
              <td class="d-none d-lg-table-cell num text-2">{{ d.experience_years }} yrs</td>
              <td class="d-none d-lg-table-cell num text-2">{{ inr(d.consultation_fee) }}</td>
              <td><span class="badge-dot" :class="d.is_blacklisted ? 'tone-red' : 'tone-green'">{{ d.is_blacklisted ? 'Blacklisted' : 'Active' }}</span></td>
              <td class="text-end">
                <drop-menu>
                  <template #trigger><button class="btn btn-ghost btn-icon btn-sm" :aria-label="'Actions for ' + d.full_name"><i class="bi bi-three-dots"></i></button></template>
                  <button class="menu-item" @click="openForm(d)"><i class="bi bi-pencil"></i>Edit details</button>
                  <button class="menu-item" @click="avail = d"><i class="bi bi-calendar-week"></i>Availability</button>
                  <button class="menu-item" @click="blacklist(d)"><i class="bi" :class="d.is_blacklisted ? 'bi-unlock' : 'bi-slash-circle'"></i>{{ d.is_blacklisted ? 'Remove from blacklist' : 'Blacklist' }}</button>
                  <div class="menu-sep"></div>
                  <button class="menu-item danger" @click="removing = d"><i class="bi bi-trash"></i>Delete</button>
                </drop-menu>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>
    <doctor-form-modal :open="formOpen" :doctor="editing" :departments="deps || []" @close="formOpen = false" @saved="saved"></doctor-form-modal>
    <app-modal :open="!!avail" :title="avail ? 'Availability · ' + avail.full_name : ''" subtitle="Next 7 days" width="720px" @close="avail = null">
      <div class="panel overflow-hidden"><availability-editor v-if="avail" :url="'/api/admin/doctors/' + avail.id + '/availability'" @saved="avail = null"></availability-editor></div>
    </app-modal>
    <confirm-modal :open="!!removing" title="Delete this doctor?" confirm-label="Delete" danger :loading="busy" @close="removing = null" @confirm="remove">
      <template v-if="removing">{{ removing.full_name }} and their login will be removed. Their past appointments stay in patient records.</template>
    </confirm-modal>
  </div>
</template>

<script>
import { ref } from 'vue'
import { useRoute } from 'vue-router'
import AppModal from '../../components/AppModal.vue'
import AvailabilityEditor from '../../components/AvailabilityEditor.vue'
import ConfirmModal from '../../components/ConfirmModal.vue'
import DoctorFormModal from '../../components/DoctorFormModal.vue'
import DropMenu from '../../components/DropMenu.vue'
import EmptyState from '../../components/EmptyState.vue'
import PageHeader from '../../components/PageHeader.vue'
import Skeleton from '../../components/SkeletonBlock.vue'
import UserAvatar from '../../components/UserAvatar.vue'
import { api, qs } from '../../lib/api.js'
import { inr } from '../../lib/format.js'
import { toast, toastError } from '../../lib/store.js'
import { debounced, useFetch } from '../../lib/useFetch.js'

export default {
  components: { AppModal, AvailabilityEditor, ConfirmModal, DoctorFormModal, DropMenu, EmptyState, PageHeader, Skeleton, UserAvatar },
  setup() {
    const q = ref(useRoute().query.q || ''); const dq = debounced(() => q.value.trim())
    const { data, loading, reload } = useFetch(() => '/api/admin/doctors' + qs({ q: dq.value }))
    const { data: deps } = useFetch('/api/departments')
    const formOpen = ref(false); const editing = ref(null); const avail = ref(null); const removing = ref(null); const busy = ref(false)
    const openForm = (d) => { editing.value = d; formOpen.value = true }
    const saved = () => { formOpen.value = false; reload() }
    async function blacklist(d) {
      try { await api.post('/api/admin/doctors/' + d.id + '/blacklist', { blacklisted: !d.is_blacklisted }); toast(d.is_blacklisted ? 'Doctor restored.' : 'Doctor blacklisted. They can no longer log in or be booked.'); reload() } catch (e) { toastError(e) }
    }
    async function remove() {
      busy.value = true
      try { toast((await api.del('/api/admin/doctors/' + removing.value.id)).message); removing.value = null; reload() } catch (e) { toastError(e) } finally { busy.value = false }
    }
    return { q, data, loading, deps, formOpen, editing, avail, removing, busy, openForm, saved, blacklist, remove, inr }
  },
}
</script>
