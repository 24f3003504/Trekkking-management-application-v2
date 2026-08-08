<template>
  <div class="container" style="max-width: 400px; margin-top: 80px;">
    <h2 class="mb-4 text-center">Trekking Management</h2>
    <div class="card p-4">
      <h4 class="mb-3">Trekker Registration</h4>
      <div v-if="error" class="alert alert-danger">{{ error }}</div>
      <div v-if="success" class="alert alert-success">{{ success }}</div>
      <form @submit.prevent="handleRegister">
        <div class="mb-3">
          <label class="form-label">Name</label>
          <input v-model="name" type="text" class="form-control" required />
        </div>
        <div class="mb-3">
          <label class="form-label">Email</label>
          <input v-model="email" type="email" class="form-control" required />
        </div>
        <div class="mb-3">
          <label class="form-label">Password</label>
          <input v-model="password" type="password" class="form-control" required />
        </div>
        <button type="submit" class="btn btn-primary w-100" :disabled="loading">
          {{ loading ? 'Registering...' : 'Register' }}
        </button>
      </form>
      <p class="mt-3 text-center mb-0">
        Already have an account? <router-link to="/login">Login</router-link>
      </p>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import api, { getErrorMessage } from '../api'

const name = ref('')
const email = ref('')
const password = ref('')
const error = ref('')
const success = ref('')
const loading = ref(false)
const router = useRouter()

async function handleRegister() {
  error.value = ''
  success.value = ''
  loading.value = true
  try {
    await api.post('/auth/register', {
      name: name.value,
      email: email.value,
      password: password.value
    })
    success.value = 'Registered! Redirecting to login...'
    setTimeout(() => router.push('/login'), 1000)
  } catch (err) {
    error.value = getErrorMessage(err)
  } finally {
    loading.value = false
  }
}
</script>