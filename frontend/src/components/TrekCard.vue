<template>
  <div class="card mb-3">
    <div class="card-body">
      <div class="d-flex justify-content-between align-items-start">
        <div>
          <h5 class="card-title mb-1">{{ trek.name }}</h5>
          <h6 class="card-subtitle mb-2 text-muted">{{ trek.location }}</h6>
        </div>
        <span class="badge" :class="statusBadgeClass">{{ trek.status }}</span>
      </div>
      <p class="card-text mb-1">
        <strong>Difficulty:</strong> {{ trek.difficulty }} &nbsp;|&nbsp;
        <strong>Duration:</strong> {{ trek.duration }} days &nbsp;|&nbsp;
        <strong>Slots:</strong> {{ trek.available_slots }}
      </p>
      <p class="card-text text-muted small" v-if="trek.start_date">
        {{ formatDate(trek.start_date) }} — {{ formatDate(trek.end_date) }}
      </p>
      <slot></slot>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  trek: { type: Object, required: true }
})

const statusBadgeClass = computed(() => {
  const map = {
    Open: 'bg-success',
    Closed: 'bg-secondary',
    Pending: 'bg-warning text-dark',
    Approved: 'bg-info text-dark',
    Ongoing: 'bg-primary',
    Completed: 'bg-dark'
  }
  return map[props.trek.status] || 'bg-secondary'
})

function formatDate(d) {
  if (!d) return ''
  return new Date(d).toLocaleDateString()
}
</script>