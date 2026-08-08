<template>
  <div>
    <div class="row mb-3 g-2">
      <div class="col-md-3">
        <select v-model="filters.difficulty" class="form-select" @change="fetchTreks">
          <option value="">All Difficulties</option>
          <option value="Easy">Easy</option>
          <option value="Moderate">Moderate</option>
          <option value="Hard">Hard</option>
        </select>
      </div>
      <div class="col-md-3">
        <input v-model="filters.location" type="text" class="form-control" placeholder="Location" @input="debouncedFetch" />
      </div>
      <div class="col-md-3">
        <input v-model="filters.duration" type="number" class="form-control" placeholder="Duration (days)" @input="debouncedFetch" />
      </div>
      <div class="col-md-3">
        <button class="btn btn-outline-secondary w-100" @click="clearFilters">Clear Filters</button>
      </div>
    </div>

    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <div v-if="message" class="alert alert-success">{{ message }}</div>
    <div v-if="loading" class="text-center py-4">Loading...</div>
    <div v-else-if="treks.length === 0" class="text-muted">No treks match your filters.</div>

    <TrekCard v-for="trek in treks" :key="trek.id" :trek="trek">
      <button
        class="btn btn-primary btn-sm"
        :disabled="trek.available_slots <= 0 || booking === trek.id"
        @click="handleBook(trek.id)"
      >
        {{ booking === trek.id ? 'Booking...' : trek.available_slots <= 0 ? 'Full' : 'Book' }}
      </button>
    </TrekCard>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api, { getErrorMessage } from '../../api'
import TrekCard from '../TrekCard.vue'

const treks = ref([])
const loading = ref(false)
const error = ref('')
const message = ref('')
const booking = ref(null)
const filters = ref({ difficulty: '', location: '', duration: '' })
let debounceTimer = null

async function fetchTreks() {
  loading.value = true
  error.value = ''
  try {
    const params = {}
    if (filters.value.difficulty) params.difficulty = filters.value.difficulty
    if (filters.value.location) params.location = filters.value.location
    if (filters.value.duration) params.duration = filters.value.duration
    const res = await api.get('/trekker/treks', { params })
    treks.value = res.data.treks || res.data
  } catch (err) {
    error.value = getErrorMessage(err)
  } finally {
    loading.value = false
  }
}

function debouncedFetch() {
  clearTimeout(debounceTimer)
  debounceTimer = setTimeout(fetchTreks, 400)
}

function clearFilters() {
  filters.value = { difficulty: '', location: '', duration: '' }
  fetchTreks()
}

async function handleBook(trekId) {
  booking.value = trekId
  error.value = ''
  message.value = ''
  try {
    await api.post(`/trekker/treks/${trekId}/book`)
    message.value = 'Trek booked successfully!'
    fetchTreks()
  } catch (err) {
    error.value = getErrorMessage(err)
  } finally {
    booking.value = null
  }
}

onMounted(fetchTreks)
</script>