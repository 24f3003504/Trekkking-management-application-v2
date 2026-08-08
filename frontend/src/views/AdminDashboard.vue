<template>
  <div>
    <NavBar />
    <div class="container">
      <ul class="nav nav-tabs mb-4">
        <li class="nav-item">
          <a class="nav-link" :class="{ active: tab === 'overview' }" href="#" @click.prevent="tab = 'overview'">Overview</a>
        </li>
        <li class="nav-item">
          <a class="nav-link" :class="{ active: tab === 'treks' }" href="#" @click.prevent="tab = 'treks'">Treks</a>
        </li>
        <li class="nav-item">
          <a class="nav-link" :class="{ active: tab === 'staff' }" href="#" @click.prevent="tab = 'staff'">Staff</a>
        </li>
        <li class="nav-item">
          <a class="nav-link" :class="{ active: tab === 'users' }" href="#" @click.prevent="tab = 'users'">Users</a>
        </li>
        <li class="nav-item">
          <a class="nav-link" :class="{ active: tab === 'bookings' }" href="#" @click.prevent="tab = 'bookings'">Bookings</a>
        </li>
        <li class="nav-item">
          <a class="nav-link" :class="{ active: tab === 'jobs' }" href="#" @click.prevent="tab = 'jobs'">Jobs & Reports</a>
        </li>
      </ul>

      <Overview v-if="tab === 'overview'" />
      <TreksManager v-if="tab === 'treks'" />
      <StaffManager v-if="tab === 'staff'" />
      <UsersManager v-if="tab === 'users'" />
      <BookingsManager v-if="tab === 'bookings'" />
      <JobsPanel v-if="tab === 'jobs'" />
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import NavBar from '../components/NavBar.vue'
import Overview from '../components/admin/Overview.vue'
import TreksManager from '../components/admin/TreksManager.vue'
import StaffManager from '../components/admin/StaffManager.vue'
import UsersManager from '../components/admin/UsersManager.vue'
import BookingsManager from '../components/admin/BookingsManager.vue'
import JobsPanel from '../components/admin/JobsPanel.vue'

const tab = ref('overview')
</script>