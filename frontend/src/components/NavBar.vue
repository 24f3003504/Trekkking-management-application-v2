<template>
  <nav class="navbar navbar-dark bg-dark mb-4">
    <div class="container-fluid">
      <span class="navbar-brand mb-0 h1">Trekking Management</span>
      <div class="d-flex align-items-center">
        <span class="text-light me-3">{{ name }} ({{ role }})</span>
        <button class="btn btn-outline-light btn-sm" @click="handleLogout">Logout</button>
      </div>
    </div>
  </nav>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { getName, getRole, clearToken } from '../auth'

const router = useRouter()
const name = getName()
const role = getRole()

function handleLogout() {
  clearToken()
  router.push('/login')
}
</script>