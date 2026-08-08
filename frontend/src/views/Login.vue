<template>
  <div class="container" style="max-width: 400px; margin-top: 80px;">
    <h2 class="mb-4 text-center">Trekking Management</h2>
    <div class="card p-4">
      <h4 class="mb-3">Login</h4>
      <div v-if="error" class="alert alert-danger">{{ error }}</div>
      <form @submit.prevent="handleLogin">
        <div class="mb-3">
          <label class="form-label">Email</label>
          <input v-model="email" type="email" class="form-control" required />
        </div>
        <div class="mb-3">
          <label class="form-label">Password</label>
          <input v-model="password" type="password" class="form-control" required />
        </div>
        <button type="submit" class="btn btn-primary w-100" :disabled="loading">
          {{ loading ? 'Logging in...' : 'Login' }}
        </button>
      </form>
      <p class="mt-3 text-center mb-0">
        New trekker? <router-link to="/register">Register here</router-link>
      </p>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import api, { getErrorMessage } from '../api'
import { setToken, getRole } from '../auth'

const email = ref('')
const password = ref('')
const error = ref('')
const loading = ref(false)
const router = useRouter()

async function handleLogin() {
  error.value = ''
  loading.value = true
  try {
    const res = await api.post('/auth/login', {
      email: email.value,
      password: password.value
    })
    setToken(res.data.access_token)
    const role = getRole()
    if (role === 'admin') router.push('/admin')
    else if (role === 'staff') router.push('/staff')
    else router.push('/trekker')
  } catch (err) {
    error.value = getErrorMessage(err)
  } finally {
    loading.value = false
  }
}
</script>