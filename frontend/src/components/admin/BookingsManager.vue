<template>
  <div>
    <div class="row g-2 mb-3">
      <div class="col-md-3">
        <select v-model="filters.status" class="form-select" @change="fetchBookings">
          <option value="">All Statuses</option>
          <option value="Booked">Booked</option>
          <option value="Cancelled">Cancelled</option>
          <option value="Completed">Completed</option>
        </select>
      </div>
      <div class="col-md-3">
        <input v-model="filters.user_id" type="number" class="form-control" placeholder="User ID" @input="debouncedFetch" />
      </div>
      <div class="col-md-3">
        <input v-model="filters.trek_id" type="number" class="form-control" placeholder="Trek ID" @input="debouncedFetch" />
      </div>
      <div class="col-md-3">
        <button class="btn btn-outline-secondary w-100" @click="clearFilters">Clear Filters</button>
      </div>
    </div>

    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <div v-if="loading" class="text-center py-4">Loading...</div>
    <table v-else class="table table-bordered align-middle">
      <thead>
        <tr><th>ID</th><th>User</th><th>Trek</th><th>Booking Date</th><th>Status</th><th>Payment</th></tr>
      </thead>
      <tbody>
        <tr v-for="b in bookings" :key="b.id">
          <td>{{ b.id }}</td>
          <td>{{ b.user_name }} (#{{ b.user_id }})</td>
          <td>{{ b.trek_name }} (#{{ b.trek_id }})</td>
          <td>{{ formatDate(b.booking_date) }}</td>
          <td>{{ b.status }}</td>
          <td>{{ b.payment_status }}</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api, { getErrorMessage } from '../../api'

const bookings = ref([])
const loading = ref(false)
const error = ref('')
const filters = ref({ status: '', user_id: '', trek_id: '' })
let debounceTimer = null

async function fetchBookings() {
  loading.value = true
  error.value = ''
  try {
    const params = {}
    if (filters.value.status) params.status = filters.value.status
    if (filters.value.user_id) params.user_id = filters.value.user_id
    if (filters.value.trek_id) params.trek_id = filters.value.trek_id
    const res = await api.get('/admin/bookings', { params })
    bookings.value = res.data
  } catch (err) {
    error.value = getErrorMessage(err)
  } finally {
    loading.value = false
  }
}

function debouncedFetch() {
  clearTimeout(debounceTimer)
  debounceTimer = setTimeout(fetchBookings, 400)
}

function clearFilters() {
  filters.value = { status: '', user_id: '', trek_id: '' }
  fetchBookings()
}

function formatDate(d) {
  if (!d) return ''
  return new Date(d).toLocaleDateString()
}

onMounted(fetchBookings)
</script>