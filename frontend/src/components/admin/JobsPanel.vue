<template>
  <div>
    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <div v-if="message" class="alert alert-success">{{ message }}</div>

    <div class="d-flex gap-2 mb-4">
      <button class="btn btn-outline-primary" @click="trigger('send-reminders')" :disabled="triggering">Trigger Daily Reminders</button>
      <button class="btn btn-outline-primary" @click="trigger('generate-report')" :disabled="triggering">Generate Monthly Report</button>
    </div>

    <h6>Generated Reports</h6>
    <div v-if="loadingReports" class="text-muted">Loading reports...</div>
    <ul v-else-if="reports.length" class="list-group" style="max-width: 500px;">
      <li v-for="r in reports" :key="r" class="list-group-item d-flex justify-content-between align-items-center">
        {{ r }}
        <a :href="`/api/admin/reports/${r}`" target="_blank" class="btn btn-sm btn-outline-secondary">Download</a>
      </li>
    </ul>
    <div v-else class="text-muted">No reports generated yet.</div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api, { getErrorMessage } from '../../api'

const error = ref('')
const message = ref('')
const triggering = ref(false)
const reports = ref([])
const loadingReports = ref(false)

async function trigger(jobPath) {
  triggering.value = true
  error.value = ''
  message.value = ''
  try {
    const res = await api.post(`/admin/jobs/${jobPath}`)
    message.value = `Job triggered (task ${res.data.task_id}). It runs in the background.`
    setTimeout(fetchReports, 3000)
  } catch (err) {
    error.value = getErrorMessage(err)
  } finally {
    triggering.value = false
  }
}

async function fetchReports() {
  loadingReports.value = true
  try {
    const res = await api.get('/admin/reports')
    reports.value = res.data
  } catch (err) {
    error.value = getErrorMessage(err)
  } finally {
    loadingReports.value = false
  }
}

onMounted(fetchReports)
</script>