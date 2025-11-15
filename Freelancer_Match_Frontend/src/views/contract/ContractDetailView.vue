<template>
  <div class="contract-detail-container">
    <div v-if="loading" class="loading">Loading contract details...</div>

    <div v-else-if="error" class="error">{{ error }}</div>

    <div v-else-if="contract" class="contract-detail">
      <!-- Header -->
      <div class="detail-header">
        <div>
          <h1>{{ contract.title }}</h1>
          <p class="contract-meta">
            Contract ID: {{ contract.contract_id }}
            <span class="status-badge" :class="`status-${normalizeStatus(contract.status)}`">
              {{ contract.status }}
            </span>
          </p>
        </div>
        <button v-if="canEdit" @click="openEditModal" class="btn-edit">Edit Contract</button>
      </div>

      <!-- Contract Info Grid -->
      <div class="info-section">
        <h3>Contract Information</h3>
        <div class="info-grid">
          <div class="info-item">
            <label>Employer:</label>
            <span>{{ contract.employer_id.substring(0, 8) }}...</span>
          </div>
          <div class="info-item">
            <label>Freelancer:</label>
            <span>{{ contract.freelancer_id.substring(0, 8) }}...</span>
          </div>
          <div class="info-item">
            <label>Project ID:</label>
            <span>{{ contract.project_id.substring(0, 8) }}...</span>
          </div>
          <div class="info-item">
            <label>Proposal ID:</label>
            <span>{{ contract.proposal_id.substring(0, 8) }}...</span>
          </div>
          <div class="info-item">
            <label>Contract Amount:</label>
            <span>${{ parseFloat(contract.amount).toFixed(2) }}</span>
          </div>
          <div class="info-item">
            <label>Amount Paid:</label>
            <span>${{ parseFloat(contract.amount_paid).toFixed(2) }}</span>
          </div>
          <div class="info-item">
            <label>Start Date:</label>
            <span>{{ formatDate(contract.start_date) }}</span>
          </div>
          <div class="info-item">
            <label>End Date:</label>
            <span>{{ formatDate(contract.end_date) }}</span>
          </div>
          <div class="info-item">
            <label>Created:</label>
            <span>{{ formatDate(contract.created_at) }}</span>
          </div>
          <div class="info-item">
            <label>Updated:</label>
            <span>{{ formatDate(contract.updated_at) }}</span>
          </div>
        </div>
      </div>

      <!-- Contract Content -->
      <div class="content-section">
        <h3>Contract Terms</h3>
        <div class="contract-content">
          {{ contract.content }}
        </div>
      </div>

      <!-- Deliverables Section (for Freelancer) -->
      <div v-if="isFreelancer" class="deliverables-section">
        <div class="section-header">
          <h3>Deliverables</h3>
          <button @click="showDeliverableForm = !showDeliverableForm" class="btn-add">
            {{ showDeliverableForm ? 'Cancel' : '+ Add Deliverable' }}
          </button>
        </div>

        <!-- Deliverable Submission Form -->
        <div v-if="showDeliverableForm" class="deliverable-form">
          <div class="form-group">
            <label for="delTitle">Deliverable Title *</label>
            <input
              v-model="newDeliverable.title"
              type="text"
              id="delTitle"
              placeholder="e.g., Dashboard UI Components"
              required
            />
          </div>

          <div class="form-group">
            <label for="delDesc">Description</label>
            <textarea
              v-model="newDeliverable.description"
              id="delDesc"
              placeholder="Describe the deliverable..."
              rows="4"
            ></textarea>
          </div>

          <div class="form-group">
            <label for="fileUrl">File URL</label>
            <input
              v-model="newDeliverable.file_url"
              type="url"
              id="fileUrl"
              placeholder="https://example.com/file"
            />
          </div>

          <div class="form-actions">
            <button @click="handleSubmitDeliverable" class="btn-submit">Submit Deliverable</button>
            <button @click="showDeliverableForm = false" class="btn-cancel">Cancel</button>
          </div>
        </div>

        <!-- Deliverables List -->
        <div v-if="deliverables.length > 0" class="deliverables-list">
          <div v-for="deliverable in deliverables" :key="deliverable.deliverable_id" class="deliverable-item">
            <div class="deliverable-header">
              <div>
                <h4>{{ deliverable.title }}</h4>
                <p class="deliverable-date">Submitted: {{ formatDate(deliverable.submission_date) }}</p>
              </div>
              <span :class="['status-badge', `status-${normalizeStatus(deliverable.status)}`]">
                {{ deliverable.status }}
              </span>
            </div>

            <div class="deliverable-body">
              <p v-if="deliverable.description">{{ deliverable.description }}</p>
              <a v-if="deliverable.file_url" :href="deliverable.file_url" target="_blank" class="file-link">
                📎 View File
              </a>
            </div>

            <div v-if="isEmployer && deliverable.status === '待驗收'" class="deliverable-actions">
              <button @click="acceptDeliverable(deliverable)" class="btn-accept">Accept</button>
              <button @click="requestRevision(deliverable)" class="btn-reject">Request Revision</button>
            </div>

            <div v-if="deliverable.rejection_reason" class="rejection-reason">
              Revision Reason: {{ deliverable.rejection_reason }}
            </div>
          </div>
        </div>

        <div v-else class="no-deliverables">
          No deliverables submitted yet.
        </div>
      </div>

      <!-- Action Buttons -->
      <div class="action-buttons">
        <button @click="openStatusModal" class="btn-primary">Update Status</button>
        <router-link to="/my-contracts" class="btn-back">Back to Contracts</router-link>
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
              <option value="協商中">Negotiating (協商中)</option>
              <option value="進行中">In Progress (進行中)</option>
              <option value="工作者要求驗收">Freelancer Acceptance Request</option>
              <option value="已完成">Completed (已完成)</option>
              <option value="雇主請求修改">Employer Modification Request</option>
              <option value="工作者請求修改">Freelancer Modification Request</option>
              <option value="終止">Terminated (終止)</option>
            </select>
          </div>
        </div>

        <div class="modal-footer">
          <button @click="closeStatusModal" class="btn-cancel">Cancel</button>
          <button
            @click="submitStatusUpdate"
            :disabled="!selectedStatus || statusUpdating"
            class="btn-confirm"
          >
            {{ statusUpdating ? 'Updating...' : 'Update' }}
          </button>
        </div>
      </div>
    </div>

    <!-- Edit Contract Modal -->
    <div v-if="showEditModal" class="modal-overlay" @click="closeEditModal">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h3>Edit Contract</h3>
          <button @click="closeEditModal" class="close-btn">&times;</button>
        </div>

        <div class="modal-body">
          <div class="form-group">
            <label for="editTitle">Title</label>
            <input v-model="editData.title" type="text" id="editTitle" />
          </div>

          <div class="form-group">
            <label for="editContent">Content</label>
            <textarea v-model="editData.content" id="editContent" rows="6"></textarea>
          </div>

          <div class="form-group">
            <label for="editAmount">Amount</label>
            <input v-model="editData.amount" type="number" id="editAmount" step="0.01" />
          </div>
        </div>

        <div class="modal-footer">
          <button @click="closeEditModal" class="btn-cancel">Cancel</button>
          <button
            @click="submitEdit"
            :disabled="editUpdating"
            class="btn-confirm"
          >
            {{ editUpdating ? 'Saving...' : 'Save' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/store/authStore'
import { getContract, updateContractStatus, updateContract, submitDeliverable, getContractDeliverables, updateDeliverableStatus } from '@/api/contract'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const contract = ref(null)
const deliverables = ref([])
const loading = ref(false)
const error = ref('')

const showStatusModal = ref(false)
const selectedStatus = ref('')
const statusUpdating = ref(false)

const showEditModal = ref(false)
const editData = ref({})
const editUpdating = ref(false)

const showDeliverableForm = ref(false)
const newDeliverable = ref({
  title: '',
  description: '',
  file_url: ''
})

const isEmployer = computed(() => contract.value?.employer_id === authStore.userId)
const isFreelancer = computed(() => contract.value?.freelancer_id === authStore.userId)
const canEdit = computed(() => contract.value?.status === '協商中' && (isEmployer.value || isFreelancer.value))

onMounted(async () => {
  await loadContract()
})

const loadContract = async () => {
  loading.value = true
  try {
    const data = await getContract(route.params.contractId)
    contract.value = data

    // Load deliverables if freelancer
    if (isFreelancer.value) {
      const dels = await getContractDeliverables(route.params.contractId)
      deliverables.value = dels
    }
  } catch (err) {
    error.value = err.response?.data?.detail || 'Failed to load contract'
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
  if (!status) return ''
  // Handle case where status might be an object (Enum) or non-string
  const statusStr = typeof status === 'string' ? status : String(status)
  return statusStr.toLowerCase().replace(/\s+/g, '-')
}

const openStatusModal = () => {
  showStatusModal.value = true
  selectedStatus.value = ''
}

const closeStatusModal = () => {
  showStatusModal.value = false
  selectedStatus.value = ''
}

const submitStatusUpdate = async () => {
  if (!selectedStatus.value) return

  statusUpdating.value = true
  try {
    await updateContractStatus(contract.value.contract_id, selectedStatus.value)
    await loadContract()
    closeStatusModal()
  } catch (err) {
    error.value = err.response?.data?.detail || 'Failed to update status'
  } finally {
    statusUpdating.value = false
  }
}

const openEditModal = () => {
  editData.value = {
    title: contract.value.title,
    content: contract.value.content,
    amount: contract.value.amount
  }
  showEditModal.value = true
}

const closeEditModal = () => {
  showEditModal.value = false
}

const submitEdit = async () => {
  editUpdating.value = true
  try {
    await updateContract(contract.value.contract_id, editData.value)
    await loadContract()
    closeEditModal()
  } catch (err) {
    error.value = err.response?.data?.detail || 'Failed to update contract'
  } finally {
    editUpdating.value = false
  }
}

const handleSubmitDeliverable = async () => {
  try {
    await submitDeliverable({
      contract_id: contract.value.contract_id,
      ...newDeliverable.value
    })
    newDeliverable.value = { title: '', description: '', file_url: '' }
    showDeliverableForm.value = false
    await loadContract()
  } catch (err) {
    error.value = err.response?.data?.detail || 'Failed to submit deliverable'
  }
}

const acceptDeliverable = async (deliverable) => {
  try {
    await updateDeliverableStatus(deliverable.deliverable_id, '已接受')
    await loadContract()
  } catch (err) {
    error.value = err.response?.data?.detail || 'Failed to accept deliverable'
  }
}

const requestRevision = async (deliverable) => {
  const reason = prompt('Enter revision reason:')
  if (reason) {
    try {
      await updateDeliverableStatus(deliverable.deliverable_id, '請求修改', reason)
      await loadContract()
    } catch (err) {
      error.value = err.response?.data?.detail || 'Failed to request revision'
    }
  }
}
</script>

<style scoped>
.contract-detail-container {
  max-width: 900px;
  margin: 2rem auto;
  padding: 0 2rem;
}

.loading,
.error {
  text-align: center;
  padding: 2rem;
}

.error {
  background: #ffe7e7;
  color: #ff6b6b;
  border-radius: 4px;
}

.contract-detail {
  background: white;
  border-radius: 8px;
  overflow: hidden;
}

.detail-header {
  display: flex;
  justify-content: space-between;
  align-items: start;
  padding: 2rem;
  border-bottom: 2px solid #eee;
  background: #fafafa;
}

.detail-header h1 {
  margin: 0;
  color: #333;
}

.contract-meta {
  margin: 0.5rem 0 0;
  color: #666;
  font-size: 0.9rem;
}

.status-badge {
  margin-left: 1rem;
  padding: 0.5rem 1rem;
  border-radius: 20px;
  font-size: 0.85rem;
  font-weight: 600;
}

.btn-edit {
  background: #007bff;
  color: white;
  border: none;
  padding: 0.75rem 1.5rem;
  border-radius: 4px;
  cursor: pointer;
  font-weight: 600;
}

.btn-edit:hover {
  background: #0056b3;
}

.info-section,
.content-section,
.deliverables-section {
  padding: 2rem;
  border-bottom: 1px solid #eee;
}

.info-section h3,
.content-section h3,
.deliverables-section h3 {
  margin-top: 0;
  color: #333;
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1.5rem;
}

.info-item {
  display: flex;
  flex-direction: column;
}

.info-item label {
  color: #888;
  font-size: 0.9rem;
  margin-bottom: 0.25rem;
  font-weight: 500;
}

.info-item span {
  color: #333;
  font-weight: 600;
}

.contract-content {
  background: #f9f9f9;
  padding: 1.5rem;
  border-radius: 4px;
  line-height: 1.6;
  white-space: pre-wrap;
  word-wrap: break-word;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
}

.section-header h3 {
  margin: 0;
}

.btn-add {
  background: #28a745;
  color: white;
  border: none;
  padding: 0.5rem 1rem;
  border-radius: 4px;
  cursor: pointer;
  font-weight: 600;
}

.btn-add:hover {
  background: #218838;
}

.deliverable-form {
  background: #f9f9f9;
  padding: 1.5rem;
  border-radius: 4px;
  margin-bottom: 1.5rem;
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

.form-group input,
.form-group textarea {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-family: inherit;
}

.form-actions {
  display: flex;
  gap: 0.5rem;
  justify-content: flex-end;
}

.btn-submit,
.btn-cancel {
  padding: 0.5rem 1rem;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-weight: 600;
}

.btn-submit {
  background: #007bff;
  color: white;
}

.btn-submit:hover {
  background: #0056b3;
}

.btn-cancel {
  background: #e9ecef;
  color: #333;
}

.btn-cancel:hover {
  background: #dee2e6;
}

.deliverables-list {
  display: grid;
  gap: 1rem;
}

.deliverable-item {
  background: #f9f9f9;
  padding: 1rem;
  border-radius: 4px;
  border-left: 4px solid #007bff;
}

.deliverable-header {
  display: flex;
  justify-content: space-between;
  align-items: start;
  margin-bottom: 0.5rem;
}

.deliverable-header h4 {
  margin: 0;
  color: #333;
}

.deliverable-date {
  margin: 0.25rem 0 0;
  font-size: 0.85rem;
  color: #999;
}

.deliverable-body {
  margin-bottom: 0.5rem;
  color: #666;
  font-size: 0.95rem;
}

.file-link {
  display: inline-block;
  color: #007bff;
  text-decoration: none;
  font-weight: 600;
  margin-top: 0.5rem;
}

.file-link:hover {
  text-decoration: underline;
}

.deliverable-actions {
  display: flex;
  gap: 0.5rem;
  margin-top: 0.5rem;
}

.btn-accept,
.btn-reject {
  flex: 1;
  padding: 0.5rem;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-weight: 600;
  font-size: 0.9rem;
}

.btn-accept {
  background: #28a745;
  color: white;
}

.btn-accept:hover {
  background: #218838;
}

.btn-reject {
  background: #dc3545;
  color: white;
}

.btn-reject:hover {
  background: #c82333;
}

.rejection-reason {
  background: #fff3cd;
  color: #856404;
  padding: 0.75rem;
  border-radius: 4px;
  margin-top: 0.5rem;
  font-size: 0.9rem;
}

.no-deliverables {
  text-align: center;
  padding: 1.5rem;
  color: #999;
}

.action-buttons {
  padding: 2rem;
  display: flex;
  gap: 1rem;
}

.btn-primary {
  flex: 1;
  padding: 0.75rem;
  background: #007bff;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-weight: 600;
}

.btn-primary:hover {
  background: #0056b3;
}

.btn-back {
  flex: 1;
  padding: 0.75rem;
  background: #e9ecef;
  color: #333;
  text-decoration: none;
  border-radius: 4px;
  text-align: center;
  font-weight: 600;
}

.btn-back:hover {
  background: #dee2e6;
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
  max-width: 500px;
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

.modal-footer {
  display: flex;
  gap: 0.5rem;
  padding: 1rem 1.5rem;
  border-top: 1px solid #eee;
  background: #f9f9f9;
}

.btn-confirm {
  flex: 1;
  padding: 0.75rem;
  background: #007bff;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-weight: 600;
}

.btn-confirm:hover:not(:disabled) {
  background: #0056b3;
}

.btn-confirm:disabled {
  background: #ccc;
  cursor: not-allowed;
}

@media (max-width: 768px) {
  .detail-header {
    flex-direction: column;
  }

  .info-grid {
    grid-template-columns: 1fr;
  }

  .action-buttons {
    flex-direction: column;
  }
}
</style>
