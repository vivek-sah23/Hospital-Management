<template>
  <div>
    <page-header title="Patients" text="Search by name, patient ID or phone. Edit details, view history, blacklist or remove."></page-header>
    <section class="panel">
      <div class="toolbar">
        <div class="input-icon"><i class="bi bi-search"></i><input v-model="q" class="form-control" placeholder="Name, ID or phone" aria-label="Search patients" /></div>
        <span class="ms-auto small text-secondary"><span class="num fw-semibold text-strong">{{ data ? data.length : 0 }}</span> patients</span>
      </div>
      <div :style="{ visibility: loading && data ? 'visible' : 'hidden' }" class="loading-bar"></div>
      <div v-if="loading && !data" class="p-3"><skeleton height="2.75rem" :rows="5"></skeleton></div>
      <empty-state v-else-if="!data || !data.length" icon="bi-person-x" title="No patients found" text="Try a name, a patient ID like 3, or part of a phone number."></empty-state>
      <div v-else class="table-wrap">
        <table class="table align-middle">
          <thead><tr><th>Patient</th><th class="d-none d-md-table-cell">Contact</th><th class="d-none d-lg-table-cell">Age / gender</th><th>Status</th><th style="width: 3rem"></th></tr></thead>
          <tbody>
            <tr v-for="p in data" :key="p.id">
              <td><div class="person"><user-avatar :name="p.full_name" size="2rem"></user-avatar><div class="min-w-0"><div class="person-name">{{ p.full_name }}</div><div class="person-sub">#{{ p.id }} · @{{ p.username }}</div></div></div></td>
              <td class="d-none d-md-table-cell small"><div class="num text-2">{{ p.phone || '—' }}</div><div class="text-secondary">{{ p.email }}</div></td>
              <td class="d-none d-lg-table-cell text-2">{{ [p.age, p.gender].filter(Boolean).join(' · ') || '—' }}</td>
              <td><span class="badge-dot" :class="p.is_blacklisted ? 'tone-red' : 'tone-green'">{{ p.is_blacklisted ? 'Blacklisted' : 'Active' }}</span></td>
              <td class="text-end">
                <drop-menu>
                  <template #trigger><button class="btn btn-ghost btn-icon btn-sm" :aria-label="'Actions for ' + p.full_name"><i class="bi bi-three-dots"></i></button></template>
                  <button class="menu-item" @click="openHistory(p)"><i class="bi bi-clock-history"></i>View history</button>
                  <button class="menu-item" @click="edit(p)"><i class="bi bi-pencil"></i>Edit details</button>
                  <button class="menu-item" @click="blacklist(p)"><i class="bi" :class="p.is_blacklisted ? 'bi-unlock' : 'bi-slash-circle'"></i>{{ p.is_blacklisted ? 'Remove from blacklist' : 'Blacklist' }}</button>
                  <div class="menu-sep"></div>
                  <button class="menu-item danger" @click="removing = p"><i class="bi bi-trash"></i>Delete</button>
                </drop-menu>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <app-modal :open="!!editing" title="Edit patient" :subtitle="editing ? '#' + editing.id + ' · @' + editing.username : ''" width="600px" @close="editing = null">
      <form v-if="form" id="patForm" novalidate @submit.prevent="save"><patient-fields :model-value="form" :err="err"></patient-fields></form>
      <template #footer><button type="button" class="btn btn-secondary" @click="editing = null">Cancel</button><button class="btn btn-primary" type="submit" form="patForm" :disabled="busy">Save changes</button></template>
    </app-modal>
    <app-modal :open="!!history" :title="history ? 'History · ' + history.p.full_name : ''" width="680px" @close="history = null">
      <skeleton v-if="history && !history.items" height="4rem" :rows="2"></skeleton>
      <history-timeline v-else-if="history" :items="history.items" @open="viewing = $event"></history-timeline>
    </app-modal>
    <app-modal :open="!!viewing" title="Visit details" @close="viewing = null"><visit-details v-if="viewing" :apt="viewing"></visit-details></app-modal>
    <confirm-modal :open="!!removing" title="Delete this patient?" confirm-label="Delete" danger :loading="busy" @close="removing = null" @confirm="remove">
      <template v-if="removing">{{ removing.full_name }}, their login, appointments, treatments and payments will be permanently removed.</template>
    </confirm-modal>
  </div>
</template>

<script>
import { reactive, ref } from 'vue'
import AppModal from '../../components/AppModal.vue'
import ConfirmModal from '../../components/ConfirmModal.vue'
import DropMenu from '../../components/DropMenu.vue'
import HistoryTimeline from '../../components/HistoryTimeline.vue'
import PatientFields from '../../components/PatientFields.vue'
import VisitDetails from '../../components/VisitDetails.vue'
import EmptyState from '../../components/EmptyState.vue'
import PageHeader from '../../components/PageHeader.vue'
import Skeleton from '../../components/SkeletonBlock.vue'
import UserAvatar from '../../components/UserAvatar.vue'
import { api, qs } from '../../lib/api.js'
import { patientBody, validatePatient } from '../../lib/patientForm.js'
import { toast, toastError } from '../../lib/store.js'
import { debounced, useFetch } from '../../lib/useFetch.js'

export default {
  components: { AppModal, ConfirmModal, DropMenu, HistoryTimeline, PatientFields, VisitDetails, EmptyState, PageHeader, Skeleton, UserAvatar },
  setup() {
    const q = ref(''); const dq = debounced(() => q.value.trim())
    const { data, loading, reload } = useFetch(() => '/api/admin/patients' + qs({ q: dq.value }))
    const editing = ref(null); const form = ref(null); const err = reactive({}); const busy = ref(false)
    const removing = ref(null); const history = ref(null); const viewing = ref(null)
    const edit = (p) => { Object.keys(err).forEach((k) => delete err[k]); form.value = reactive({ ...p }); editing.value = p }
    async function save() {
      if (!validatePatient(form.value, err)) return
      busy.value = true
      try { await api.put('/api/admin/patients/' + editing.value.id, patientBody(form.value)); toast('Patient updated.'); editing.value = null; reload() } catch (e) { if (e.field) err[e.field] = e.message; toastError(e) } finally { busy.value = false }
    }
    async function openHistory(p) {
      history.value = { p, items: null }
      try { const items = await api.get('/api/admin/patients/' + p.id + '/history'); if (history.value && history.value.p.id === p.id) history.value = { p, items } } catch (e) { toastError(e); history.value = null }
    }
    async function blacklist(p) {
      try { await api.post('/api/admin/patients/' + p.id + '/blacklist', { blacklisted: !p.is_blacklisted }); toast(p.is_blacklisted ? 'Patient restored.' : 'Patient blacklisted. They can no longer log in or book.'); reload() } catch (e) { toastError(e) }
    }
    async function remove() {
      busy.value = true
      try { toast((await api.del('/api/admin/patients/' + removing.value.id)).message); removing.value = null; reload() } catch (e) { toastError(e) } finally { busy.value = false }
    }
    return { q, data, loading, editing, form, err, busy, removing, history, viewing, edit, save, openHistory, blacklist, remove }
  },
}
</script>
