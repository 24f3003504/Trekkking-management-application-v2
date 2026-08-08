<template>
  <div>
    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <div v-if="loading" class="text-center py-4">Loading...</div>
    <div v-else class="row g-3">
      <div class="col-md-3">
        <div class="card text-center p-3">
          <div class="display-6">{{ stats.total_treks }}</div>
          <div class="text-muted">Total Treks</div>
        </div>
      </div>
      <div class="col-md-3">
        <div class="card text-center p-3">
          <div class="display-6">{{ stats.total_users }}</div>
          <div class="text-muted">Trekkers</div>
        </div>
      </div>
      <div class="col-md-3">
        <div class="card text-center p-3">
          <div class="display-6">{{ stats.total_staff }}</div>
          <div class="text-muted">Staff</div>
        </div>
      </div>
      <div class="col-md-3">
        <div class="card text-center p-3">
          <div class="display-6">{{ stats.total_bookings }}</div>
          <div class="text-muted">Bookings</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api, { getErrorMessage } from '../../api'

const stats = ref({})
const loading = ref(false)
const error = ref('')

async function fetchStats() {
  loading.value = true
  error.value = ''
  try {
    const res = await api.get('/admin/dashboard')
    stats.value = res.data
  } catch (err) {
    error.value = getErrorMessage(err)
  } finally {
    loading.value = false
  }
}

onMounted(fetchStats)
</script>