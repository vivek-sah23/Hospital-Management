<template>
  <footer class="lp-foot">
    <div class="container">
      <div class="foot-grid">
        <div>
          <app-logo></app-logo>
          <!-- TODO: add the hospital's street address -->
          <p class="foot-text mt-3 mb-0">Address: coming soon</p>
        </div>
        <div>
          <h2 class="foot-h">Contact</h2>
          <!-- TODO: add the reception phone number and email -->
          <p class="foot-text mb-0">Phone: coming soon</p>
        </div>
        <div>
          <h2 class="foot-h">Emergency</h2>
          <p class="foot-text mb-0">For a medical emergency, call <a href="tel:112" class="fw-semibold">112</a> or go to the nearest emergency department.</p>
        </div>
        <div>
          <h2 class="foot-h">Legal</h2>
          <!-- TODO: link the privacy policy and terms pages once they are written -->
          <ul class="foot-list">
            <li>Privacy policy <span class="text-secondary">(coming soon)</span></li>
            <li>Terms of use <span class="text-secondary">(coming soon)</span></li>
          </ul>
        </div>
      </div>
      <div class="foot-bottom">
        <span>Designed &amp; Developed by <span class="fw-semibold text-strong">Vivek</span></span>
        <span>&copy; {{ year }} All rights reserved.</span>
      </div>
    </div>
  </footer>
</template>

<script>
import AppLogo from '../AppLogo.vue'

export default {
  name: 'SiteFooter',
  components: { AppLogo },
  setup() { return { year: new Date().getFullYear() } },
}
</script>
