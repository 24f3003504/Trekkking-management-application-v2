<template>
  <div>
    <input v-model="search" type="text" class="form-control w-25 mb-3" placeholder="Search by name or ID" @input="debouncedFetch" />

    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <div v-if="loading" class="text-center py-4">Loading...</div>
    <table v-else class="table table-bordered align-middle">
      <thead>
        <tr><th>ID</th><th>Name</th><th>Email</th><th>Status</th><th>Actions</th></tr>
      </thead>
      <tbody>
        <tr v-for="u in users" :key="u.id">
          <td>{{ u.id }}</td>
          <td>{{ u.name }}</td>
          <td>{{ u.email }}</td>
          <td>
            <span class="badge" :class="u.is_active ? 'bg-success' : 'bg-danger'">
              {{ u.is_active ? 'Active' : 'Deactivated' }}
            </span>
          </td>
          <td>
            <button class="btn btn-sm" :class="u.is_active ? 'btn-outline-danger' : 'btn-outline-success'" @click="toggleActive(u.id)">
              {{ u.is_active ? 'Deactivate' : 'Activate' }}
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

const users = ref([])
const loading = ref(false)
const error = ref('')
const search = ref('')
let debounceTimer = null

async function fetchUsers() {
  loading.value = true
  error.value = ''
  try {
    const params = {}
    if (search.value) params.q = search.value
    const res = await api.get('/admin/users', { params })
    users.value = res.data
  } catch (err) {
    error.value = getErrorMessage(err)
  } finally {
    loading.value = false
  }
}

function debouncedFetch() {
  clearTimeout(debounceTimer)
  debounceTimer = setTimeout(fetchUsers, 400)
}

async function toggleActive(id) {
  error.value = ''
  try {
    await api.post(`/admin/accounts/${id}/toggle-active`)
    fetchUsers()
  } catch (err) {
    error.value = getErrorMessage(err)
  }
}

onMounted(fetchUsers)
</script>