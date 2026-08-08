<template>
  <div>
    <div class="d-flex justify-content-between mb-3">
      <input v-model="search" type="text" class="form-control w-25" placeholder="Search by name or ID" @input="debouncedFetch" />
      <button class="btn btn-primary" @click="showAddForm = !showAddForm">
        {{ showAddForm ? 'Cancel' : '+ Add Trek' }}
      </button>
    </div>

    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <div v-if="message" class="alert alert-success">{{ message }}</div>

    <div v-if="showAddForm" class="card p-3 mb-4">
      <h6>New Trek</h6>
      <div class="row g-2">
        <div class="col-md-4"><input v-model="newTrek.name" class="form-control" placeholder="Name" /></div>
        <div class="col-md-4"><input v-model="newTrek.location" class="form-control" placeholder="Location" /></div>
        <div class="col-md-4">
          <select v-model="newTrek.difficulty" class="form-select">
            <option value="Easy">Easy</option>
            <option value="Moderate">Moderate</option>
            <option value="Hard">Hard</option>
          </select>
        </div>
        <div class="col-md-4"><input v-model.number="newTrek.duration" type="number" class="form-control" placeholder="Duration (days)" /></div>
        <div class="col-md-4"><input v-model.number="newTrek.available_slots" type="number" class="form-control" placeholder="Available Slots" /></div>
        <div class="col-md-4"><input v-model="newTrek.start_date" type="date" class="form-control" /></div>
        <div class="col-md-4"><input v-model="newTrek.end_date" type="date" class="form-control" /></div>
      </div>
      <button class="btn btn-success mt-3" @click="handleCreate">Create Trek</button>
    </div>

    <div v-if="loading" class="text-center py-4">Loading...</div>
    <table v-else class="table table-bordered align-middle">
      <thead>
        <tr>
          <th>ID</th><th>Name</th><th>Location</th><th>Difficulty</th><th>Duration</th>
          <th>Slots</th><th>Assigned Staff</th><th>Status</th><th>Actions</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="t in treks" :key="t.id">
          <template v-if="editingId === t.id">
            <td>{{ t.id }}</td>
            <td><input v-model="editForm.name" class="form-control form-control-sm" /></td>
            <td><input v-model="editForm.location" class="form-control form-control-sm" /></td>
            <td>
              <select v-model="editForm.difficulty" class="form-select form-select-sm">
                <option value="Easy">Easy</option>
                <option value="Moderate">Moderate</option>
                <option value="Hard">Hard</option>
              </select>
            </td>
            <td><input v-model.number="editForm.duration" type="number" class="form-control form-control-sm" /></td>
            <td><input v-model.number="editForm.available_slots" type="number" class="form-control form-control-sm" /></td>
            <td>{{ t.assigned_staff_id || '—' }}</td>
            <td>{{ t.status }}</td>
            <td>
              <button class="btn btn-sm btn-success me-1" @click="handleSaveEdit(t.id)">Save</button>
              <button class="btn btn-sm btn-secondary" @click="editingId = null">Cancel</button>
            </td>
          </template>
          <template v-else>
            <td>{{ t.id }}</td>
            <td>{{ t.name }}</td>
            <td>{{ t.location }}</td>
            <td>{{ t.difficulty }}</td>
            <td>{{ t.duration }}</td>
            <td>{{ t.available_slots }}</td>
            <td>{{ t.assigned_staff_id || '—' }}</td>
            <td>{{ t.status }}</td>
            <td>
              <div class="d-flex flex-column gap-1">
                <button class="btn btn-sm btn-outline-primary" @click="startEdit(t)">Edit</button>
                <select
                  v-if="nextStatuses(t.status).length"
                  class="form-select form-select-sm"
                  @change="handleStatusChange(t.id, $event.target.value); $event.target.value = ''"
                >
                  <option value="" disabled selected>Change Status</option>
                  <option v-for="s in nextStatuses(t.status)" :key="s" :value="s">{{ s }}</option>
                </select>
                <select
                  class="form-select form-select-sm"
                  @change="handleAssign(t.id, $event.target.value); $event.target.value = ''"
                >
                  <option value="" disabled selected>Assign Staff</option>
                  <option v-for="s in staffList" :key="s.id" :value="s.id">{{ s.name }} (#{{ s.id }})</option>
                </select>
                <button class="btn btn-sm btn-outline-danger" @click="handleDelete(t.id)">Delete</button>
              </div>
            </td>
          </template>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api, { getErrorMessage } from '../../api'

const treks = ref([])
const staffList = ref([])
const loading = ref(false)
const error = ref('')
const message = ref('')
const search = ref('')
const showAddForm = ref(false)
const editingId = ref(null)
const editForm = ref({})
let debounceTimer = null

const newTrek = ref({
  name: '', location: '', difficulty: 'Easy', duration: null,
  available_slots: null, start_date: '', end_date: ''
})

const ADMIN_TRANSITIONS = {
  Pending: ['Approved'],
  Approved: ['Open', 'Pending'],
  Open: ['Closed'],
  Closed: ['Open']
}

function nextStatuses(current) {
  return ADMIN_TRANSITIONS[current] || []
}

async function fetchTreks() {
  loading.value = true
  error.value = ''
  try {
    const params = {}
    if (search.value) params.q = search.value
    const res = await api.get('/admin/treks', { params })
    treks.value = res.data
  } catch (err) {
    error.value = getErrorMessage(err)
  } finally {
    loading.value = false
  }
}

async function fetchStaff() {
  try {
    const res = await api.get('/admin/staff')
    staffList.value = res.data
  } catch (err) {
    error.value = getErrorMessage(err)
  }
}

function debouncedFetch() {
  clearTimeout(debounceTimer)
  debounceTimer = setTimeout(fetchTreks, 400)
}

async function handleCreate() {
  error.value = ''
  message.value = ''
  try {
    const payload = { ...newTrek.value }
    if (!payload.start_date) delete payload.start_date
    if (!payload.end_date) delete payload.end_date
    await api.post('/admin/treks', payload)
    message.value = 'Trek created'
    showAddForm.value = false
    newTrek.value = { name: '', location: '', difficulty: 'Easy', duration: null, available_slots: null, start_date: '', end_date: '' }
    fetchTreks()
  } catch (err) {
    error.value = getErrorMessage(err)
  }
}

function startEdit(t) {
  editingId.value = t.id
  editForm.value = { name: t.name, location: t.location, difficulty: t.difficulty, duration: t.duration, available_slots: t.available_slots }
}

async function handleSaveEdit(id) {
  error.value = ''
  try {
    await api.put(`/admin/treks/${id}`, editForm.value)
    editingId.value = null
    fetchTreks()
  } catch (err) {
    error.value = getErrorMessage(err)
  }
}

async function handleDelete(id) {
  if (!confirm('Delete this trek?')) return
  error.value = ''
  try {
    await api.delete(`/admin/treks/${id}`)
    fetchTreks()
  } catch (err) {
    error.value = getErrorMessage(err)
  }
}

async function handleAssign(trekId, staffId) {
  if (!staffId) return
  error.value = ''
  try {
    await api.post(`/admin/treks/${trekId}/assign`, { staff_id: parseInt(staffId) })
    fetchTreks()
  } catch (err) {
    error.value = getErrorMessage(err)
  }
}

async function handleStatusChange(trekId, status) {
  if (!status) return
  error.value = ''
  try {
    await api.put(`/admin/treks/${trekId}`, { status })
    fetchTreks()
  } catch (err) {
    error.value = getErrorMessage(err)
  }
}

onMounted(() => {
  fetchTreks()
  fetchStaff()
})
</script>