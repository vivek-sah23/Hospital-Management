<template>
  <div>
    <PageHeader title="Patients" text="Search by name, patient ID or phone. Edit details, view history, blacklist or remove." />
    <div class="app-card">
      <div class="p-3 border-bottom"><input v-model="q" class="form-control" placeholder="Name, ID or phone" aria-label="Search patients" style="max-width: 22rem" /></div>
      <div v-if="loading && !data" class="p-3"><SkeletonBlock height="12rem" /></div>
      <EmptyState v-else-if="!data?.length" icon="bi-person-x" title="No patients found" />
      <div v-else class="table-responsive">
        <table class="table align-middle mb-0">
          <thead><tr><th>Patient</th><th class="d-none d-md-table-cell">Contact</th><th class="d-none d-lg-table-cell">Age / gender</th><th>Status</th><th /></tr></thead>
          <tbody>
            <tr v-for="p in data" :key="p.id">
              <td><div class="d-flex align-items-center gap-2"><UserAvatar :name="p.full_name" size="2.25rem" /><div><div class="fw-semibold text-body-emphasis">{{ p.full_name }}</div><div class="small text-secondary">#{{ p.id }} · @{{ p.username }}</div></div></div></td>
              <td class="d-none d-md-table-cell small"><div class="fw-num">{{ p.phone ?? '—' }}</div><div class="text-secondary">{{ p.email }}</div></td>
              <td class="d-none d-lg-table-cell">{{ [p.age, p.gender].filter(Boolean).join(' · ') || '—' }}</td>
              <td><span class="badge-status" :class="p.is_blacklisted ? 'bg-danger-subtle text-danger-emphasis' : 'bg-success-subtle text-success-emphasis'">{{ p.is_blacklisted ? 'Blacklisted' : 'Active' }}</span></td>
              <td class="text-end">
                <DropMenu>
                  <template #trigger><button class="btn btn-ghost btn-icon btn-sm" :aria-label="`Actions for ${p.full_name}`"><i class="bi bi-three-dots" /></button></template>
                  <li><a class="dropdown-item" href="#" @click.prevent="openHistory(p)"><i class="bi bi-clock-history" />History</a></li>
                  <li><a class="dropdown-item" href="#" @click.prevent="edit(p)"><i class="bi bi-pencil" />Edit details</a></li>
                  <li><a class="dropdown-item" href="#" @click.prevent="blacklist(p)"><i class="bi" :class="p.is_blacklisted ? 'bi-unlock' : 'bi-slash-circle'" />{{ p.is_blacklisted ? 'Remove from blacklist' : 'Blacklist' }}</a></li>
                  <li><hr class="dropdown-divider" /></li>
                  <li><a class="dropdown-item text-danger-emphasis" href="#" @click.prevent="removing = p"><i class="bi bi-trash" />Delete</a></li>
                </DropMenu>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <AppModal :open="!!editing" title="Edit patient" :subtitle="editing ? `#${editing.id} · @${editing.username}` : ''" width="620px" @close="editing = null">
      <form v-if="editing" id="patForm" novalidate @submit.prevent="save"><PatientFields v-model="form" :err="err" /></form>
      <template #footer><button class="btn btn-outline-secondary" @click="editing = null">Cancel</button><button class="btn btn-primary" type="submit" form="patForm" :disabled="busy">Save changes</button></template>
    </AppModal>
    <AppModal :open="!!history" :title="history ? `History · ${history.p.full_name}` : ''" width="720px" @close="history = null">
      <SkeletonBlock v-if="history && !history.items" height="10rem" />
      <HistoryTimeline v-else-if="history" :items="history.items" @open="viewing = $event" />
    </AppModal>
    <AppModal :open="!!viewing" title="Visit details" @close="viewing = null"><VisitDetails v-if="viewing" :apt="viewing" /></AppModal>
    <ConfirmModal :open="!!removing" title="Delete this patient?" confirm-label="Delete" danger :loading="busy" @close="removing = null" @confirm="remove">
      {{ removing?.full_name }}, their login, appointments, treatments and payments will be permanently removed.
    </ConfirmModal>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import AppModal from '@/components/AppModal.vue'
import ConfirmModal from '@/components/ConfirmModal.vue'
import DropMenu from '@/components/DropMenu.vue'
import EmptyState from '@/components/EmptyState.vue'
import HistoryTimeline from '@/components/HistoryTimeline.vue'
import PageHeader from '@/components/PageHeader.vue'
import PatientFields from '@/components/PatientFields.vue'
import SkeletonBlock from '@/components/SkeletonBlock.vue'
import UserAvatar from '@/components/UserAvatar.vue'
import VisitDetails from '@/components/VisitDetails.vue'
import { api, qs } from '@/lib/api'
import { patientBody, validatePatient } from '@/lib/patientForm'
import { toast, toastError } from '@/lib/store'
import { debounced, useFetch } from '@/lib/useFetch'

const q = ref(''); const dq = debounced(() => q.value)
const { data, loading, reload } = useFetch(() => `/api/admin/patients${qs({ q: dq.value })}`)
const editing = ref(null); const form = ref({}); const err = reactive({}); const busy = ref(false)
const removing = ref(null); const history = ref(null); const viewing = ref(null)

const edit = (p) => { Object.keys(err).forEach((k) => delete err[k]); form.value = { ...p }; editing.value = p }
async function save() {
  if (!validatePatient(form.value, err)) return
  busy.value = true
  try { await api.put(`/api/admin/patients/${editing.value.id}`, patientBody(form.value)); toast('Patient updated.'); editing.value = null; reload() } catch (e) { if (e.field) err[e.field] = e.message; toastError(e) } finally { busy.value = false }
}
async function openHistory(p) {
  history.value = { p, items: null }
  try { history.value = { p, items: await api.get(`/api/admin/patients/${p.id}/history`) } } catch (e) { toastError(e); history.value = null }
}
async function blacklist(p) {
  try { await api.post(`/api/admin/patients/${p.id}/blacklist`, { blacklisted: !p.is_blacklisted }); toast(p.is_blacklisted ? 'Patient restored.' : 'Patient blacklisted. They can no longer log in or book.'); reload() } catch (e) { toastError(e) }
}
async function remove() {
  busy.value = true
  try { toast((await api.del(`/api/admin/patients/${removing.value.id}`)).message); removing.value = null; reload() } catch (e) { toastError(e) } finally { busy.value = false }
}
</script>
