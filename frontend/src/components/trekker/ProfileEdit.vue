<template>
  <div style="max-width: 500px;">
    <h5 class="mb-3">My Profile</h5>
    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <div v-if="success" class="alert alert-success">{{ success }}</div>
    <div v-if="loading" class="text-center py-4">Loading...</div>
    <form v-else @submit.prevent="handleSave">
      <div class="mb-3">
        <label class="form-label">Phone Number</label>
        <input v-model="profile.phone_number" type="text" class="form-control" />
      </div>
      <div class="mb-3">
        <label class="form-label">Emergency Contact Name</label>
        <input v-model="profile.emergency_contact_name" type="text" class="form-control" />
      </div>
      <div class="mb-3">
        <label class="form-label">Emergency Contact Phone</label>
        <input v-model="profile.emergency_contact_phone" type="text" class="form-control" />
      </div>
      <div class="mb-3">
        <label class="form-label">Fitness Level</label>
        <input v-model="profile.fitness_level" type="text" class="form-control" />
      </div>
      <div class="mb-3">
        <label class="form-label">Medical Conditions</label>
        <textarea v-model="profile.medical_conditions" class="form-control"></textarea>
      </div>
      <div class="mb-3">
        <label class="form-label">Preferred Difficulty</label>
        <select v-model="profile.preferred_difficulty" class="form-select">
          <option value="Easy">Easy</option>
          <option value="Moderate">Moderate</option>
          <option value="Hard">Hard</option>
        </select>
      </div>
      <button type="submit" class="btn btn-primary" :disabled="saving">
        {{ saving ? 'Saving...' : 'Save Profile' }}
      </button>
    </form>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api, { getErrorMessage } from '../../api'

const profile = ref({})
const loading = ref(false)
const saving = ref(false)
const error = ref('')
const success = ref('')

async function fetchProfile() {
  loading.value = true
  error.value = ''
  try {
    const res = await api.get('/trekker/profile')
    profile.value = res.data
  } catch (err) {
    error.value = getErrorMessage(err)
  } finally {
    loading.value = false
  }
}

async function handleSave() {
  saving.value = true
  error.value = ''
  success.value = ''
  try {
    await api.put('/trekker/profile', profile.value)
    success.value = 'Profile updated!'
  } catch (err) {
    error.value = getErrorMessage(err)
  } finally {
    saving.value = false
  }
}

onMounted(fetchProfile)
</script>