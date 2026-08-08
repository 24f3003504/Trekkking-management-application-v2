<template>
  <div>
    <div class="d-flex justify-content-between align-items-center mb-3">
      <h5 class="mb-0">My Bookings</h5>
      <button class="btn btn-outline-primary btn-sm" @click="handleExport" :disabled="exporting">
        {{ exporting ? 'Preparing...' : 'Export as CSV' }}
      </button>
    </div>

    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <div v-if="exportMessage" class="alert alert-info">{{ exportMessage }}</div>
    <div v-if="loading" class="text-center py-4">Loading...</div>
    <div v-else-if="bookings.length === 0" class="text-muted">No bookings yet.</div>

    <div class="card mb-2" v-for="b in bookings" :key="b.booking_id">
      <div class="card-body d-flex justify-content-between align-items-center">
        <div>
          <strong>{{ b.trek_name }}</strong> — {{ b.location }}<br />
          <span class="text-muted small">Booked: {{ formatDate(b.booking_date) }}</span>
        </div>
        <div class="text-end">
          <span class="badge me-2" :class="statusBadgeClass(b.status)">{{ b.status }}</span>
          <button
            v-if="b.status === 'Booked'"
            class="btn btn-outline-danger btn-sm"
            @click="handleCancel(b.booking_id)"
            :disabled="cancelling === b.booking_id"
          >
            {{ cancelling === b.booking_id ? 'Cancelling...' : 'Cancel' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api, { getErrorMessage } from '../../api'

const bookings = ref([])
const loading = ref(false)
const error = ref('')
const cancelling = ref(null)
const exporting = ref(false)
const exportMessage = ref('')

async function fetchBookings() {
  loading.value = true
  error.value = ''
  try {
    const res = await api.get('/trekker/bookings')
    bookings.value = res.data.bookings || res.data
  } catch (err) {
    error.value = getErrorMessage(err)
  } finally {
    loading.value = false
  }
}

async function handleCancel(bookingId) {
  cancelling.value = bookingId
  error.value = ''
  try {
    await api.put(`/trekker/bookings/${bookingId}/cancel`)
    fetchBookings()
  } catch (err) {
    error.value = getErrorMessage(err)
  } finally {
    cancelling.value = null
  }
}

async function handleExport() {
  exporting.value = true
  exportMessage.value = ''
  try {
    const res = await api.post('/trekker/export-history')
    exportMessage.value = 'Export started — this may take a moment. Check back shortly.'
    pollExport(res.data.task_id)
  } catch (err) {
    exportMessage.value = ''
    error.value = getErrorMessage(err)
  } finally {
    exporting.value = false
  }
}

async function pollExport(taskId) {
  const interval = setInterval(async () => {
    try {
      const res = await api.get(`/trekker/export-history/${taskId}`)
      if (res.data.state === 'SUCCESS') {
        clearInterval(interval)
        exportMessage.value = 'Export ready!'
        window.open(`/api/trekker/export-history/${taskId}/download`, '_blank')
      } else if (res.data.state === 'FAILURE') {
        clearInterval(interval)
        exportMessage.value = ''
        error.value = 'Export job failed'
      }
    } catch {
      clearInterval(interval)
    }
  }, 2000)
}

function statusBadgeClass(status) {
  const map = { Booked: 'bg-success', Cancelled: 'bg-secondary', Completed: 'bg-primary' }
  return map[status] || 'bg-secondary'
}

function formatDate(d) {
  if (!d) return ''
  return new Date(d).toLocaleDateString()
}

onMounted(fetchBookings)
</script>