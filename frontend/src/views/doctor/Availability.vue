<template>
  <div>
    <PageHeader title="Availability" text="Choose which blocks patients can book over the next 7 days. Saving replaces this week's schedule." />
    <div class="row g-4">
      <div class="col-xl-8"><div class="app-card"><div class="app-card-body pt-3"><AvailabilityEditor url="/api/doctor/availability" /></div></div></div>
      <div class="col-xl-4">
        <div class="app-card p-4">
          <h2 class="app-card-title mb-3"><i class="bi bi-info-circle text-accent me-1" />How booking works</h2>
          <ul class="small d-grid gap-2 ps-3 mb-0 text-secondary">
            <li>Each day has a <b class="text-body-emphasis">morning</b> (08:00–12:00) and an <b class="text-body-emphasis">evening</b> (16:00–21:00) block.</li>
            <li>One patient can book each open block.</li>
            <li>Blocks that are already booked stay open until the visit is completed or cancelled.</li>
            <li>A block that has already ended today can't be booked.</li>
          </ul>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import AvailabilityEditor from '@/components/AvailabilityEditor.vue'
import PageHeader from '@/components/PageHeader.vue'
</script>
