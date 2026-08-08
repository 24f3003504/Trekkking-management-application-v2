<template>
  <div class="border-top mt-3 pt-3">
    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <div v-if="loading" class="text-muted">Loading participants...</div>
    <div v-else-if="participants.length === 0" class="text-muted">No registered trekkers for this trek.</div>
    <table v-else class="table table-sm table-bordered">
      <thead>
        <tr><th>Name</th><th>Email</th><th>Booking Date</th><th>Status</th><th>Payment</th><th>Actions</th></tr>
      </thead>
      <tbody>
        <tr v-for="p in participants" :key="p.booking_id">
          <td>{{ p.name }}</td>
          <td>{{ p.email }}</td>
          <td>{{ formatDate(p.booking_date) }}</td>
          <td>{{ p.status }}</td>
          <td>{{ p.payment_status }}</td>
          <td>
            <div class="d-flex gap-1" v-if="p.status === 'Booked'">
              <button class="btn btn-sm btn-outline-success" @click="updateStatus(p.booking_id, 'Completed')">Mark Completed</button>
              <button class="btn btn-sm btn-outline-danger" @click="updateStatus(p.booking_id, 'Cancelled')">Cancel</button>
            </div>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api, { getErrorMessage } from '../../api'

const props = defineProps({
  trekId: { type: Number, required: true }
})
const emit = defineEmits(['updated'])

const participants = ref([])
const loading = ref(false)
const error = ref('')

async function fetchParticipants() {
  loading.value = true
  error.value = ''
  try {
    const res = await api.get(`/staff/treks/${props.trekId}/participants`)
    participants.value = res.data.participants
  } catch (err) {
    error.value = getErrorMessage(err)
  } finally {
    loading.value = false
  }
}

async function updateStatus(bookingId, status) {
  error.value = ''
  try {
    await api.put(`/staff/treks/${props.trekId}/participants/${bookingId}`, { status })
    fetchParticipants()
    emit('updated')
  } catch (err) {
    error.value = getErrorMessage(err)
  }
}

function formatDate(d) {
  if (!d) return ''
  return new Date(d).toLocaleDateString()
}

onMounted(fetchParticipants)
</script>   