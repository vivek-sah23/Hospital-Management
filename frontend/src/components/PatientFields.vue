<template>
  <div class="row g-3">
    <div class="col-12"><label class="form-label" for="pf-name">Full name</label><input id="pf-name" v-model="m.full_name" class="form-control" :class="{ 'is-invalid': err.full_name }" required /><div class="invalid-feedback">{{ err.full_name }}</div></div>
    <div class="col-6 col-md-4"><label class="form-label" for="pf-age">Age</label><input id="pf-age" v-model.number="m.age" type="number" min="0" max="130" class="form-control" :class="{ 'is-invalid': err.age }" /><div class="invalid-feedback">{{ err.age }}</div></div>
    <div class="col-6 col-md-4"><label class="form-label" for="pf-g">Gender</label><select id="pf-g" v-model="m.gender" class="form-select"><option :value="null">Select</option><option value="male">Male</option><option value="female">Female</option><option value="other">Other</option></select></div>
    <div class="col-12 col-md-4"><label class="form-label" for="pf-b">Blood group</label><select id="pf-b" v-model="m.blood_group" class="form-select"><option :value="null">Select</option><option v-for="b in groups" :key="b">{{ b }}</option></select></div>
    <div class="col-md-6"><label class="form-label" for="pf-p">Phone</label><input id="pf-p" v-model="m.phone" class="form-control" :class="{ 'is-invalid': err.phone }" placeholder="98765 43210" /><div class="invalid-feedback">{{ err.phone }}</div></div>
    <div class="col-md-6"><label class="form-label" for="pf-e">Email</label><input id="pf-e" v-model="m.email" type="email" class="form-control" :class="{ 'is-invalid': err.email }" placeholder="you@example.com" /><div class="invalid-feedback">{{ err.email }}</div></div>
    <div class="col-12"><label class="form-label" for="pf-a">Address</label><textarea id="pf-a" v-model="m.address" rows="2" class="form-control" /></div>
  </div>
</template>

<script setup>
const m = defineModel({ type: Object, required: true })
defineProps({ err: { type: Object, default: () => ({}) } })
const groups = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']
</script>
