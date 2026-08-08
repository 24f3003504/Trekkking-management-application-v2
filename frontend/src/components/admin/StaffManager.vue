<template>
  <div>
    <div class="d-flex justify-content-between mb-3">
      <input v-model="search" type="text" class="form-control w-25" placeholder="Search by name or ID" @input="debouncedFetch" />
      <button class="btn btn-primary" @click="showAddForm = !showAddForm">
        {{ showAddForm ? 'Cancel' : '+ Add Staff' }}
      </button>
    </div>

    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <div v-if="message" class="alert alert-success">{{ message }}</div>

    <div v-if="showAddForm" class="card p-3 mb-4">
      <h6>New Staff Member</h6>
      <div class="row g-2">
        <div class="col-md-4"><input v-model="newStaff.name" class="form-control" placeholder="Name" /></div>
        <div class="col-md-4"><input v-model="newStaff.email" type="email" class="form-control" placeholder="Email" /></div>
        <div class="col-md-4"><input v-model="newStaff.password" type="password" class="form-control" placeholder="Password" /></div>
        <div class="col-md-4"><input v-model="newStaff.phone_number" class="form-control" placeholder="Phone Number" /></div>
        <div class="col-md-4"><input v-model="newStaff.specialization" class="form-control" placeholder="Specialization" /></div>
        <div class="col-md-4"><input v-model.number="newStaff.years_of_experience" type="number" class="form-control" placeholder="Years of Experience" /></div>
      </div>
      <button class="btn btn-success mt-3" @click="handleCreate">Create Staff</button>
    </div>

    <div v-if="loading" class="text-center py-4">Loading...</div>
    <table v-else class="table table-bordered align-middle">
      <thead>
        <tr><th>ID</th><th>Name</th><th>Email</th><th>Specialization</th><th>Experience</th><th>Status</th><th>Actions</th></tr>
      </thead>
      <tbody>
        <tr v-for="s in staff" :key="s.id">
          <td>{{ s.id }}</td>
          <td>{{ s.name }}</td>
          <td>{{ s.email }}</td>
          <td>{{ s.profile?.specialization || '—' }}</td>
          <td>{{ s.profile?.years_of_experience ?? '—' }}</td>
          <td>
            <span class="badge" :class="s.is_active ? 'bg-success' : 'bg-danger'">
              {{ s.is_active ? 'Active' : 'Deactivated' }}
            </span>
          </td>
          <td>
            <button class="btn btn-sm" :class="s.is_active ? 'btn-outline-danger' : 'btn-outline-success'" @click="toggleActive(s.id)">
              {{ s.is_active ? 'Deactivate' : 'Activate' }}
            </button>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api, { getErrorMessage } from '../../api'

const staff = ref([])
const loading = ref(false)
const error = ref('')
const message = ref('')
const search = ref('')
const showAddForm = ref(false)
let debounceTimer = null

const newStaff = ref({ name: '', email: '', password: '', phone_number: '', specialization: '', years_of_experience: null })

async function fetchStaff() {
  loading.value = true
  error.value = ''
  try {
    const params = {}
    if (search.value) params.q = search.value
    const res = await api.get('/admin/staff', { params })
    staff.value = res.data
  } catch (err) {
    error.value = getErrorMessage(err)
  } finally {
    loading.value = false
  }
}

function debouncedFetch() {
  clearTimeout(debounceTimer)
  debounceTimer = setTimeout(fetchStaff, 400)
}

async function handleCreate() {
  error.value = ''
  message.value = ''
  try {
    await api.post('/admin/staff', newStaff.value)
    message.value = 'Staff account created'
    showAddForm.value = false
    newStaff.value = { name: '', email: '', password: '', phone_number: '', specialization: '', years_of_experience: null }
    fetchStaff()
  } catch (err) {
    error.value = getErrorMessage(err)
  }
}

async function toggleActive(id) {
  error.value = ''
  try {
    await api.post(`/admin/accounts/${id}/toggle-active`)
    fetchStaff()
  } catch (err) {
    error.value = getErrorMessage(err)
  }
}

onMounted(fetchStaff)
</script>