<template>
  <div class="my-contracts-container">
    <h1>My Contracts</h1>

    <div v-if="loading" class="loading">Loading contracts...</div>

    <div v-else-if="contracts.length === 0" class="empty-state">
      <p>No contracts yet.</p>
      <router-link to="/my-projects" class="btn-primary">Create a Project</router-link>
    </div>

    <div v-else class="contracts-list">
      <div v-for="contract in contracts" :key="contract.contract_id" class="contract-card">
        <div class="card-header">
          <div>
            <h3>{{ contract.title }}</h3>
            <p class="contract-id">Contract ID: {{ contract.contract_id.substring(0, 8) }}...</p>
          </div>
          <span :class="['status-badge', `status-${normalizeStatus(contract.status)}`]">
            {{ contract.status }}
          </span>
        </div>

        <div class="card-body">
          <div class="info-grid">
            <div class="info-item">
              <label>Amount:</label>
              <span>${{ parseFloat(contract.amount).toFixed(2) }}</span>
            </div>
            <div class="info-item">
              <label>Paid:</label>
              <span>${{ parseFloat(contract.amount_paid).toFixed(2) }}</span>
            </div>
            <div class="info-item">
              <label>Duration:</label>
              <span>{{ formatDate(contract.start_date) }} - {{ formatDate(contract.end_date) }}</span>
            </div>
            <div class="info-item">
              <label>Party:</label>
              <span>{{ isEmployer(contract) ? 'Employer' : 'Freelancer' }}</span>
            </div>
          </div>

          <div class="card-content">
            <p>{{ contract.content.substring(0, 150) }}...</p>
          </div>
        </div>

        <div class="card-footer">
          <button
            @click="viewDetails(contract)"
            class="btn-view"
          >
            View Details
          </button>

          <button
            @click="openStatusModal(contract)"
            class="btn-status"
          >
            Update Status
          </button>

          <button
            v-if="isFreelancer(contract)"
            @click="viewDeliverables(contract)"
            class="btn-deliverables"
          >
            Deliverables
          </button>
        </div>
      </div>
    </div>

    <!-- Status Update Modal -->
    <div v-if="showStatusModal" class="modal-overlay" @click="closeStatusModal">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h3>Update Contract Status</h3>
          <button @click="closeStatusModal" class="close-btn">&times;</button>
        </div>

        <div class="modal-body">
          <div class="form-group">
            <label for="status">New Status:</label>
            <select v-model="selectedStatus" id="status">
              <option value="">Select status...</option>
              <option v-for="status in availableStatuses" :key="status" :value="status">
                {{ status }}
              </option>
            </select>
          </div>

          <div v-if="selectedStatus === '工作者要求驗收'" class="info-note">
            ℹ️ Mark this contract as ready for acceptance by employer
          </div>
          <div v-if="selectedStatus === '雇主請求修改'" class="info-note">
            ℹ️ Request modifications from the freelancer
          </div>
          <div v-if="selectedStatus === '工作者請求修改'" class="info-note">
            ℹ️ Request modifications to the contract terms
          </div>
        </div>

        <div class="modal-footer">
          <button @click="closeStatusModal" class="btn-cancel">Cancel</button>
          <button
            @click="submitStatusUpdate"
            :disabled="!selectedStatus || statusUpdating"
            class="btn-confirm"
          >
            {{ statusUpdating ? 'Updating...' : 'Update Status' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/store/authStore'
import { getMyContracts, updateContractStatus } from '@/api/contract'

const router = useRouter()
const authStore = useAuthStore()

const contracts = ref([])
const loading = ref(false)
const error = ref('')

const showStatusModal = ref(false)
const selectedContract = ref(null)
const selectedStatus = ref('')
const statusUpdating = ref(false)

const statusOptions = [
  '協商中',
  '進行中',
  '工作者要求驗收',
  '已完成',
  '雇主請求修改',
  '工作者請求修改',
  '終止'
]

const availableStatuses = computed(() => {
  if (!selectedContract.value) return statusOptions

  const currentStatus = selectedContract.value.status
  const isEmployer = selectedContract.value.employer_id === authStore.userId

  // Filter based on current status and user role
  return statusOptions.filter(status => status !== currentStatus)
})

onMounted(async () => {
  await loadContracts()
})

const loadContracts = async () => {
  loading.value = true
  try {
    const data = await getMyContracts()
    contracts.value = data
  } catch (err) {
    error.value = err.response?.data?.detail || 'Failed to load contracts'
  } finally {
    loading.value = false
  }
}

const formatDate = (dateString) => {
  return new Date(dateString).toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric'
  })
}

const normalizeStatus = (status) => {
  return status.toLowerCase().replace(/\s+/g, '-')
}

const isEmployer = (contract) => {
  return contract.employer_id === authStore.userId
}

const isFreelancer = (contract) => {
  return contract.freelancer_id === authStore.userId
}

const viewDetails = (contract) => {
  router.push(`/contracts/${contract.contract_id}`)
}

const viewDeliverables = (contract) => {
  router.push(`/contracts/${contract.contract_id}/deliverables`)
}

const openStatusModal = (contract) => {
  selectedContract.value = contract
  selectedStatus.value = ''
  showStatusModal.value = true
}

const closeStatusModal = () => {
  showStatusModal.value = false
  selectedContract.value = null
  selectedStatus.value = ''
}

const submitStatusUpdate = async () => {
  if (!selectedStatus.value || !selectedContract.value) return

  statusUpdating.value = true
  try {
    await updateContractStatus(selectedContract.value.contract_id, selectedStatus.value)
    // Reload contracts
    await loadContracts()
    closeStatusModal()
  } catch (err) {
    error.value = err.response?.data?.detail || 'Failed to update contract status'
  } finally {
    statusUpdating.value = false
  }
}
</script>

<style scoped>
.my-contracts-container {
  max-width: 1200px;
  margin: 2rem auto;
  padding: 0 2rem;
}

.my-contracts-container h1 {
  margin-bottom: 2rem;
  color: #333;
}

.loading {
  text-align: center;
  padding: 2rem;
  color: #666;
}

.empty-state {
  text-align: center;
  padding: 3rem;
  background: #f9f9f9;
  border-radius: 8px;
}

.empty-state p {
  color: #666;
  margin-bottom: 1rem;
}

.btn-primary {
  display: inline-block;
  background: #007bff;
  color: white;
  padding: 0.75rem 1.5rem;
  border-radius: 4px;
  text-decoration: none;
  font-weight: 600;
}

.btn-primary:hover {
  background: #0056b3;
}

.contracts-list {
  display: grid;
  gap: 1.5rem;
}

.contract-card {
  background: white;
  border: 1px solid #ddd;
  border-radius: 8px;
  overflow: hidden;
  transition: box-shadow 0.3s;
}

.contract-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: start;
  padding: 1.5rem;
  border-bottom: 1px solid #eee;
  background: #fafafa;
}

.card-header h3 {
  margin: 0;
  color: #333;
}

.contract-id {
  margin: 0.5rem 0 0;
  font-size: 0.85rem;
  color: #999;
}

.status-badge {
  padding: 0.5rem 1rem;
  border-radius: 20px;
  font-size: 0.85rem;
  font-weight: 600;
  white-space: nowrap;
}

.status-negotiating {
  background: #fff3cd;
  color: #856404;
}

.status-in-progress {
  background: #cfe2ff;
  color: #084298;
}

.status-freelancer-acceptance-requested {
  background: #e2e3e5;
  color: #383d41;
}

.status-completed {
  background: #d1e7dd;
  color: #0f5132;
}

.status-employer-modification-requested {
  background: #f8d7da;
  color: #842029;
}

.status-freelancer-modification-requested {
  background: #f8d7da;
  color: #842029;
}

.status-terminated {
  background: #6c757d;
  color: white;
}

.card-body {
  padding: 1.5rem;
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 1rem;
  margin-bottom: 1rem;
}

.info-item {
  display: flex;
  flex-direction: column;
}

.info-item label {
  font-size: 0.85rem;
  color: #888;
  margin-bottom: 0.25rem;
  font-weight: 500;
}

.info-item span {
  color: #333;
  font-weight: 600;
}

.card-content p {
  color: #666;
  margin: 0;
  line-height: 1.5;
}

.card-footer {
  display: flex;
  gap: 0.5rem;
  padding: 1rem 1.5rem;
  background: #f9f9f9;
  border-top: 1px solid #eee;
}

.btn-view,
.btn-status,
.btn-deliverables {
  flex: 1;
  padding: 0.5rem 1rem;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-weight: 500;
  transition: all 0.3s;
}

.btn-view {
  background: #007bff;
  color: white;
}

.btn-view:hover {
  background: #0056b3;
}

.btn-status {
  background: #28a745;
  color: white;
}

.btn-status:hover {
  background: #218838;
}

.btn-deliverables {
  background: #6c757d;
  color: white;
}

.btn-deliverables:hover {
  background: #5a6268;
}

/* Modal Styles */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  border-radius: 8px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
  max-width: 400px;
  width: 90%;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1.5rem;
  border-bottom: 1px solid #eee;
}

.modal-header h3 {
  margin: 0;
}

.close-btn {
  background: none;
  border: none;
  font-size: 2rem;
  cursor: pointer;
  color: #999;
}

.modal-body {
  padding: 1.5rem;
}

.form-group {
  margin-bottom: 1rem;
}

.form-group label {
  display: block;
  margin-bottom: 0.5rem;
  color: #333;
  font-weight: 500;
}

.form-group select {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 1rem;
}

.info-note {
  background: #e7f3ff;
  color: #004085;
  padding: 0.75rem;
  border-radius: 4px;
  font-size: 0.9rem;
}

.modal-footer {
  display: flex;
  gap: 0.5rem;
  padding: 1rem 1.5rem;
  border-top: 1px solid #eee;
  background: #f9f9f9;
}

.btn-cancel,
.btn-confirm {
  flex: 1;
  padding: 0.75rem;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-weight: 600;
}

.btn-cancel {
  background: #e9ecef;
  color: #333;
}

.btn-cancel:hover {
  background: #dee2e6;
}

.btn-confirm {
  background: #007bff;
  color: white;
}

.btn-confirm:hover:not(:disabled) {
  background: #0056b3;
}

.btn-confirm:disabled {
  background: #ccc;
  cursor: not-allowed;
}

@media (max-width: 768px) {
  .card-footer {
    flex-direction: column;
  }

  .info-grid {
    grid-template-columns: 1fr 1fr;
  }
}
</style>
