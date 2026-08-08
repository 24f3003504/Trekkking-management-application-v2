<template>
  <div>
    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <div v-if="loading" class="text-center py-4">Loading...</div>
    <div v-else-if="treks.length === 0" class="text-muted">No treks assigned to you yet.</div>

    <div class="card mb-3" v-for="t in treks" :key="t.id">
      <div class="card-body">
        <div class="d-flex justify-content-between align-items-start">
          <div>
            <h5 class="card-title mb-1">{{ t.name }}</h5>
            <h6 class="card-subtitle mb-2 text-muted">{{ t.location }}</h6>
          </div>
          <span class="badge" :class="statusBadgeClass(t.status)">{{ t.status }}</span>
        </div>

        <p class="mb-2">
          <strong>Difficulty:</strong> {{ t.difficulty }} &nbsp;|&nbsp;
          <strong>Duration:</strong> {{ t.duration }} days &nbsp;|&nbsp;
          <strong>Registered:</strong> {{ t.registered_count }}
        </p>

        <div class="row g-2 align-items-end mb-2">
          <div class="col-auto">
            <label class="form-label mb-0 small">Available Slots</label>
            <div class="d-flex gap-1">
              <input v-model.number="slotEdits[t.id]" type="number" class="form-control form-control-sm" style="width: 100px;" />
              <button class="btn btn-sm btn-outline-primary" @click="handleSlotUpdate(t.id)">Update</button>
            </div>
          </div>
          <div class="col-auto" v-if="nextStatuses(t.status).length">
            <label class="form-label mb-0 small">Change Status</label>
            <select
              class="form-select form-select-sm"
              @change="handleStatusChange(t.id, $event.target.value); $event.target.value = ''"
            >
              <option value="" disabled selected>Select</option>
              <option v-for="s in nextStatuses(t.status)" :key="s" :value="s">{{ s }}</option>
            </select>
          </div>
          <div class="col-auto">
            <button class="btn btn-sm btn-outline-secondary" @click="toggleParticipants(t.id)">
              {{ expandedTrek === t.id ? 'Hide Participants' : 'View Participants' }}
            </button>
          </div>
        </div>

        <ParticipantsPanel v-if="expandedTrek === t.id" :trek-id="t.id" @updated="fetchTreks" />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api, { getErrorMessage } from '../../api'
import ParticipantsPanel from './ParticipantsPanel.vue'

const emit = defineEmits(['summary'])

const treks = ref([])
const loading = ref(false)
const error = ref('')
const slotEdits = ref({})
const expandedTrek = ref(null)

const STAFF_TRANSITIONS = {
  Ongoing: ['Open', 'Closed'],
  Completed: ['Ongoing']
}

function nextStatuses(current) {
  const options = []
  for (const [target, allowedFrom] of Object.entries(STAFF_TRANSITIONS)) {
    if (allowedFrom.includes(current)) options.push(target)
  }
  return options
}

function statusBadgeClass(status) {
  const map = {
    Open: 'bg-success', Closed: 'bg-secondary', Pending: 'bg-warning text-dark',
    Approved: 'bg-info text-dark', Ongoing: 'bg-primary', Completed: 'bg-dark'
  }
  return map[status] || 'bg-secondary'
}

async function fetchTreks() {
  loading.value = true
  error.value = ''
  try {
    const res = await api.get('/staff/dashboard')
    treks.value = res.data.treks
    emit('summary', { total_treks: res.data.total_treks, total_registered: res.data.total_registered })
    for (const t of treks.value) {
      slotEdits.value[t.id] = t.available_slots
    }
  } catch (err) {
    error.value = getErrorMessage(err)
  } finally {
    loading.value = false
  }
}

async function handleSlotUpdate(trekId) {
  error.value = ''
  try {
    await api.put(`/staff/treks/${trekId}/slots`, { available_slots: slotEdits.value[trekId] })
    fetchTreks()
  } catch (err) {
    error.value = getErrorMessage(err)
  }
}

async function handleStatusChange(trekId, status) {
  if (!status) return
  error.value = ''
  try {
    await api.put(`/staff/treks/${trekId}/status`, { status })
    fetchTreks()
  } catch (err) {
    error.value = getErrorMessage(err)
  }
}

function toggleParticipants(trekId) {
  expandedTrek.value = expandedTrek.value === trekId ? null : trekId
}

onMounted(fetchTreks)
</script>