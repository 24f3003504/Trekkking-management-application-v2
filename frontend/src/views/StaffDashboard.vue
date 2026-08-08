<template>
  <div>
    <NavBar />
    <div class="container">
      <div class="row g-3 mb-4">
        <div class="col-md-6">
          <div class="card text-center p-3">
            <div class="display-6">{{ summary.total_treks }}</div>
            <div class="text-muted">Assigned Treks</div>
          </div>
        </div>
        <div class="col-md-6">
          <div class="card text-center p-3">
            <div class="display-6">{{ summary.total_registered }}</div>
            <div class="text-muted">Total Registered Trekkers</div>
          </div>
        </div>
      </div>

      <TreksList @summary="summary = $event" />
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import NavBar from '../components/NavBar.vue'
import TreksList from '../components/staff/TreksList.vue'

const summary = ref({ total_treks: 0, total_registered: 0 })
</script>