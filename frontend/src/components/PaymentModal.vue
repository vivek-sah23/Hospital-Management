<template>
  <app-modal :open="!!apt" title="Pay consultation fee" :subtitle="apt ? apt.doctor.full_name + ' · ' + fmtDate(apt.date) : ''" width="440px" @close="$emit('close')">
    <template v-if="apt">
      <div class="d-flex justify-content-between align-items-center py-2 mb-3 divider" style="border-top: 0; border-bottom: 1px solid var(--border)">
        <span class="small text-secondary">Amount due</span>
        <span class="fs-4 fw-bold num text-strong">{{ inr(apt.doctor.consultation_fee) }}</span>
      </div>
      <div class="segmented w-100 mb-3" role="tablist">
        <button v-for="m in methods" :key="m.key" type="button" class="flex-fill justify-content-center" :class="{ active: f.method === m.key }" @click="f.method = m.key"><i class="bi" :class="m.icon"></i>{{ m.label }}</button>
      </div>
      <form id="payForm" novalidate class="d-grid gap-3" @submit.prevent="pay">
        <template v-if="f.method === 'card'">
          <div><label class="form-label" for="cn">Card number</label><input id="cn" v-model="f.card_number" class="form-control num" :class="{ 'is-invalid': err.card_number }" inputmode="numeric" placeholder="4242 4242 4242 4242" maxlength="23" @input="formatCard" /><div class="invalid-feedback">{{ err.card_number }}</div></div>
          <div><label class="form-label" for="cname">Name on card</label><input id="cname" v-model="f.card_name" class="form-control" :class="{ 'is-invalid': err.card_name }" placeholder="As printed on the card" /><div class="invalid-feedback">{{ err.card_name }}</div></div>
          <div class="row g-3">
            <div class="col-6"><label class="form-label" for="exp">Expiry</label><input id="exp" v-model="f.expiry" class="form-control num" :class="{ 'is-invalid': err.expiry }" placeholder="MM/YY" maxlength="5" @input="formatExpiry" /><div class="invalid-feedback">{{ err.expiry }}</div></div>
            <div class="col-6"><label class="form-label" for="cvv">CVV</label><input id="cvv" v-model="f.cvv" type="password" class="form-control num" :class="{ 'is-invalid': err.cvv }" inputmode="numeric" maxlength="4" placeholder="•••" /><div class="invalid-feedback">{{ err.cvv }}</div></div>
          </div>
        </template>
        <div v-else><label class="form-label" for="upi">UPI ID</label><input id="upi" v-model="f.upi_id" class="form-control" :class="{ 'is-invalid': err.upi_id }" placeholder="name@okbank" /><div class="invalid-feedback">{{ err.upi_id }}</div></div>
        <p class="xsmall text-secondary mb-0"><i class="bi bi-shield-lock me-1"></i>Demo payment portal. No real money is charged.</p>
      </form>
    </template>
    <template #footer>
      <button type="button" class="btn btn-secondary" @click="$emit('close')">Cancel</button>
      <button class="btn btn-primary" type="submit" form="payForm" :disabled="busy"><span v-if="busy" class="spinner-border spinner-border-sm"></span>Pay {{ apt ? inr(apt.doctor.consultation_fee) : '' }}</button>
    </template>
  </app-modal>
</template>

<script>
// Dummy payment portal (card or UPI) with formatting and validation. Nothing real is charged.
import { reactive, ref, watch } from 'vue'
import { api } from '../lib/api.js'
import { fmtDate, inr } from '../lib/format.js'
import { toast, toastError } from '../lib/store.js'
import AppModal from './AppModal.vue'

export default {
  components: { AppModal },
  props: { apt: Object },
  emits: ['close', 'paid'],
  setup(props, { emit }) {
    const methods = [{ key: 'card', label: 'Card', icon: 'bi-credit-card' }, { key: 'upi', label: 'UPI', icon: 'bi-phone' }]
    const blank = () => ({ method: 'card', card_number: '', card_name: '', expiry: '', cvv: '', upi_id: '' })
    const f = reactive(blank())
    const err = reactive({})
    const busy = ref(false)
    const clearErr = () => Object.keys(err).forEach((k) => delete err[k])
    watch(() => props.apt, () => { Object.assign(f, blank()); clearErr() })
    const formatCard = () => { f.card_number = f.card_number.replace(/\D/g, '').slice(0, 19).replace(/(\d{4})(?=\d)/g, '$1 ') }
    const formatExpiry = () => { const d = f.expiry.replace(/\D/g, '').slice(0, 4); f.expiry = d.length > 2 ? d.slice(0, 2) + '/' + d.slice(2) : d }
    function validate() {
      clearErr()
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
      try { const r = await api.post('/api/patient/appointments/' + props.apt.id + '/pay', body); toast('Payment successful. The receipt is saved to your visit.'); emit('paid', r) } catch (e) { toastError(e) } finally { busy.value = false }
    }
    return { methods, f, err, busy, formatCard, formatExpiry, pay, fmtDate, inr }
  },
}
</script>
