<template>
  <div>
    <PageHeader title="Doctors" text="Add, edit, blacklist or remove doctors, and manage their availability.">
      <button class="btn btn-primary" @click="openForm(null)"><i class="bi bi-person-plus" />Add doctor</button>
    </PageHeader>
    <div class="app-card">
      <div class="p-3 border-bottom"><input v-model="q" class="form-control" placeholder="Search by name or specialization" aria-label="Search doctors" style="max-width: 22rem" /></div>
      <div v-if="loading && !data" class="p-3"><SkeletonBlock height="12rem" /></div>
      <EmptyState v-else-if="!data?.length" icon="bi-person-x" title="No doctors found" />
      <div v-else class="table-responsive">
        <table class="table align-middle mb-0">
          <thead><tr><th>Doctor</th><th class="d-none d-md-table-cell">Department</th><th class="d-none d-lg-table-cell">Experience</th><th class="d-none d-lg-table-cell">Fee</th><th>Status</th><th /></tr></thead>
          <tbody>
            <tr v-for="d in data" :key="d.id">
              <td><div class="d-flex align-items-center gap-2"><UserAvatar :name="d.full_name" size="2.25rem" /><div class="min-w-0"><div class="fw-semibold text-body-emphasis">{{ d.full_name }}</div><div class="small text-secondary">{{ d.specialization }} · @{{ d.username }}</div></div></div></td>
              <td class="d-none d-md-table-cell">{{ d.department ?? '—' }}</td>
              <td class="d-none d-lg-table-cell fw-num">{{ d.experience_years }} yrs</td>
              <td class="d-none d-lg-table-cell fw-num">{{ inr(d.consultation_fee) }}</td>
              <td><span class="badge-status" :class="d.is_blacklisted ? 'bg-danger-subtle text-danger-emphasis' : 'bg-success-subtle text-success-emphasis'">{{ d.is_blacklisted ? 'Blacklisted' : 'Active' }}</span></td>
              <td class="text-end">
                <DropMenu>
                  <template #trigger><button class="btn btn-ghost btn-icon btn-sm" :aria-label="`Actions for ${d.full_name}`"><i class="bi bi-three-dots" /></button></template>
                  <li><a class="dropdown-item" href="#" @click.prevent="openForm(d)"><i class="bi bi-pencil" />Edit details</a></li>
                  <li><a class="dropdown-item" href="#" @click.prevent="avail = d"><i class="bi bi-calendar-week" />Availability</a></li>
                  <li><a class="dropdown-item" href="#" @click.prevent="blacklist(d)"><i class="bi" :class="d.is_blacklisted ? 'bi-unlock' : 'bi-slash-circle'" />{{ d.is_blacklisted ? 'Remove from blacklist' : 'Blacklist' }}</a></li>
                  <li><hr class="dropdown-divider" /></li>
                  <li><a class="dropdown-item text-danger-emphasis" href="#" @click.prevent="removing = d"><i class="bi bi-trash" />Delete</a></li>
                </DropMenu>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
    <DoctorFormModal :open="formOpen" :doctor="editing" :departments="deps ?? []" @close="formOpen = false" @saved="formOpen = false; reload()" />
    <AppModal :open="!!avail" :title="avail ? `Availability · ${avail.full_name}` : ''" subtitle="Next 7 days" width="720px" @close="avail = null">
      <AvailabilityEditor v-if="avail" :url="`/api/admin/doctors/${avail.id}/availability`" @saved="avail = null" />
    </AppModal>
    <ConfirmModal :open="!!removing" title="Delete this doctor?" confirm-label="Delete" danger :loading="busy" @close="removing = null" @confirm="remove">
      {{ removing?.full_name }} and their login will be removed. Their past appointments stay in patient records.
    </ConfirmModal>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRoute } from 'vue-router'
import AppModal from '@/components/AppModal.vue'
import AvailabilityEditor from '@/components/AvailabilityEditor.vue'
import ConfirmModal from '@/components/ConfirmModal.vue'
import DoctorFormModal from '@/components/DoctorFormModal.vue'
import DropMenu from '@/components/DropMenu.vue'
import EmptyState from '@/components/EmptyState.vue'
import PageHeader from '@/components/PageHeader.vue'
import SkeletonBlock from '@/components/SkeletonBlock.vue'
import UserAvatar from '@/components/UserAvatar.vue'
import { api, qs } from '@/lib/api'
import { inr } from '@/lib/format'
import { toast, toastError } from '@/lib/store'
import { debounced, useFetch } from '@/lib/useFetch'

const q = ref(useRoute().query.q ?? ''); const dq = debounced(() => q.value)
const { data, loading, reload } = useFetch(() => `/api/admin/doctors${qs({ q: dq.value })}`)
const { data: deps } = useFetch('/api/departments')
const formOpen = ref(false); const editing = ref(null); const avail = ref(null); const removing = ref(null); const busy = ref(false)
const openForm = (d) => { editing.value = d; formOpen.value = true }

async function blacklist(d) {
  try { await api.post(`/api/admin/doctors/${d.id}/blacklist`, { blacklisted: !d.is_blacklisted }); toast(d.is_blacklisted ? 'Doctor restored.' : 'Doctor blacklisted. They can no longer log in or be booked.'); reload() } catch (e) { toastError(e) }
}
async function remove() {
  busy.value = true
  try { toast((await api.del(`/api/admin/doctors/${removing.value.id}`)).message); removing.value = null; reload() } catch (e) { toastError(e) } finally { busy.value = false }
}
</script>
