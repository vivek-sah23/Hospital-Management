<template>
  <AppModal :open="!!apt" title="Pay consultation fee" :subtitle="apt ? `${apt.doctor.full_name} · ${fmtDate(apt.date)}` : ''" width="460px" @close="$emit('close')">
    <template v-if="apt">
      <div class="amount mb-3">
        <span class="small text-secondary">Amount due</span>
        <span class="fs-3 fw-bold fw-num">{{ inr(apt.doctor.consultation_fee) }}</span>
      </div>
      <div class="nav-pills-soft d-flex gap-1 mb-3" role="tablist">
        <button v-for="m in methods" :key="m.key" type="button" class="flex-fill" :class="{ active: f.method === m.key }" @click="f.method = m.key"><i class="bi" :class="m.icon" />{{ m.label }}</button>
      </div>
      <form id="payForm" novalidate class="d-grid gap-3" @submit.prevent="pay">
        <template v-if="f.method === 'card'">
          <div>
            <label class="form-label" for="cn">Card number</label>
            <input id="cn" v-model="f.card_number" class="form-control fw-num" :class="{ 'is-invalid': err.card_number }" inputmode="numeric" placeholder="4242 4242 4242 4242" maxlength="23" @input="formatCard" />
            <div class="invalid-feedback">{{ err.card_number }}</div>
          </div>
          <div>
            <label class="form-label" for="cname">Name on card</label>
            <input id="cname" v-model="f.card_name" class="form-control" :class="{ 'is-invalid': err.card_name }" placeholder="As printed on the card" />
            <div class="invalid-feedback">{{ err.card_name }}</div>
          </div>
          <div class="row g-3">
            <div class="col-6">
              <label class="form-label" for="exp">Expiry</label>
              <input id="exp" v-model="f.expiry" class="form-control fw-num" :class="{ 'is-invalid': err.expiry }" placeholder="MM/YY" maxlength="5" @input="formatExpiry" />
              <div class="invalid-feedback">{{ err.expiry }}</div>
            </div>
            <div class="col-6">
              <label class="form-label" for="cvv">CVV</label>
              <input id="cvv" v-model="f.cvv" type="password" class="form-control fw-num" :class="{ 'is-invalid': err.cvv }" inputmode="numeric" maxlength="4" placeholder="•••" />
              <div class="invalid-feedback">{{ err.cvv }}</div>
            </div>
          </div>
        </template>
        <div v-else>
          <label class="form-label" for="upi">UPI ID</label>
          <input id="upi" v-model="f.upi_id" class="form-control" :class="{ 'is-invalid': err.upi_id }" placeholder="name@okbank" />
          <div class="invalid-feedback">{{ err.upi_id }}</div>
        </div>
        <p class="small text-secondary mb-0"><i class="bi bi-shield-lock me-1" />This is a demo payment portal. No real money is charged.</p>
      </form>
    </template>
    <template #footer>
      <button class="btn btn-outline-secondary" @click="$emit('close')">Cancel</button>
      <button class="btn btn-primary" type="submit" form="payForm" :disabled="busy"><span v-if="busy" class="spinner-border spinner-border-sm" />Pay {{ apt ? inr(apt.doctor.consultation_fee) : '' }}</button>
    </template>
  </AppModal>
</template>

<script setup>
import { reactive, ref, watch } from 'vue'
import { api } from '@/lib/api'
import { fmtDate, inr } from '@/lib/format'
import { toast, toastError } from '@/lib/store'
import AppModal from './AppModal.vue'

const props = defineProps({ apt: Object })
const emit = defineEmits(['close', 'paid'])
const methods = [{ key: 'card', label: 'Card', icon: 'bi-credit-card' }, { key: 'upi', label: 'UPI', icon: 'bi-phone' }]
const blank = () => ({ method: 'card', card_number: '', card_name: '', expiry: '', cvv: '', upi_id: '' })
const f = reactive(blank())
const err = reactive({})
const busy = ref(false)
watch(() => props.apt, () => { Object.assign(f, blank()); Object.keys(err).forEach((k) => delete err[k]) })

const formatCard = () => { f.card_number = f.card_number.replace(/\D/g, '').slice(0, 19).replace(/(\d{4})(?=\d)/g, '$1 ') }
const formatExpiry = () => { const d = f.expiry.replace(/\D/g, '').slice(0, 4); f.expiry = d.length > 2 ? `${d.slice(0, 2)}/${d.slice(2)}` : d }

function validate() {
  Object.keys(err).forEach((k) => delete err[k])
  if (f.method === 'card') {
    if (!/^\d{12,19}$/.test(f.card_number.replace(/\s/g, ''))) err.card_number = 'Enter a valid card number.'
    if (f.card_name.trim().length < 2) err.card_name = 'Enter the name on the card.'
    const m = /^(0[1-9]|1[0-2])\/(\d{2})$/.exec(f.expiry)
    if (!m) err.expiry = 'Use MM/YY.'
    else { const now = new Date(); const y = 2000 + Number(m[2]); if (y < now.getFullYear() || (y === now.getFullYear() && Number(m[1]) < now.getMonth() + 1)) err.expiry = 'Card has expired.' }
    if (!/^\d{3,4}$/.test(f.cvv)) err.cvv = '3 or 4 digits.'
  } else if (!/^[\w.-]{2,}@[A-Za-z]{2,}$/.test(f.upi_id)) err.upi_id = 'Enter a UPI ID like name@okbank.'
  return !Object.keys(err).length
}

async function pay() {
  if (!validate()) return
  busy.value = true
  const body = f.method === 'card' ? { method: 'card', card_number: f.card_number, card_name: f.card_name, expiry: f.expiry, cvv: f.cvv } : { method: 'upi', upi_id: f.upi_id }
  try { const r = await api.post(`/api/patient/appointments/${props.apt.id}/pay`, body); toast('Payment successful. Receipt saved to your visit.'); emit('paid', r) } catch (e) { toastError(e) } finally { busy.value = false }
}
</script>

<style scoped>
.amount { display: flex; justify-content: space-between; align-items: center; padding: 0.9rem 1rem; border-radius: 0.75rem; background: var(--app-accent-soft); }
.amount .fw-num { color: var(--app-accent-strong); }
</style>
