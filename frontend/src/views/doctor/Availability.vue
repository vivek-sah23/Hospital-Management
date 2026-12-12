<template>
  <div>
    <page-header title="Availability" text="Choose which blocks patients can book over the next 7 days. Saving replaces this week's schedule."></page-header>
    <div class="row g-4">
      <div class="col-xl-8"><section class="panel"><availability-editor url="/api/doctor/availability"></availability-editor></section></div>
      <div class="col-xl-4">
        <div class="small text-2">
          <div class="label-xs mb-2">How booking works</div>
          <ul class="ps-3 d-grid gap-2 mb-0">
            <li>Each day has a <b class="text-strong">morning</b> (08:00–12:00) and an <b class="text-strong">evening</b> (16:00–21:00) block.</li>
            <li>One patient can book each open block.</li>
            <li>Booked blocks stay open until the visit is completed or cancelled.</li>
            <li>A block that has already ended today can't be booked.</li>
          </ul>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import AvailabilityEditor from '../../components/AvailabilityEditor.vue'
import PageHeader from '../../components/PageHeader.vue'

export default {
  components: { AvailabilityEditor, PageHeader },
}
</script>
