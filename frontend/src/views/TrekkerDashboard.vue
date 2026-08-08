<template>
  <div>
    <NavBar />
    <div class="container">
      <ul class="nav nav-tabs mb-4">
        <li class="nav-item">
          <a class="nav-link" :class="{ active: tab === 'browse' }" href="#" @click.prevent="tab = 'browse'">Browse Treks</a>
        </li>
        <li class="nav-item">
          <a class="nav-link" :class="{ active: tab === 'bookings' }" href="#" @click.prevent="tab = 'bookings'">My Bookings</a>
        </li>
        <li class="nav-item">
          <a class="nav-link" :class="{ active: tab === 'profile' }" href="#" @click.prevent="tab = 'profile'">Profile</a>
        </li>
      </ul>

      <BrowseTreks v-if="tab === 'browse'" />
      <MyBookings v-if="tab === 'bookings'" />
      <ProfileEdit v-if="tab === 'profile'" />
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import NavBar from '../components/NavBar.vue'
import BrowseTreks from '../components/trekker/BrowseTreks.vue'
import MyBookings from '../components/trekker/MyBookings.vue'
import ProfileEdit from '../components/trekker/ProfileEdit.vue'

const tab = ref('browse')
</script>