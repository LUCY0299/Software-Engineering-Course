<template>
  <div class="my-contracts-container">
    <div class="page-header">
      <h1>我的合約</h1>
    </div>

    <!-- Filters -->
    <div class="filters-section">
      <div class="filter-group">
        <label>篩選狀態:</label>
        <select v-model="selectedStatus" class="filter-select">
          <option value="">全部</option>
          <option value="in_progress">進行中</option>
          <option value="negotiating">協商中</option>
          <option value="freelancer_acceptance_requested">工作者要求驗收</option>
          <option value="completed">已完成</option>
          <option value="employer_modification_requested">雇主請求修改</option>
          <option value="freelancer_modification_requested">工作者請求修改</option>
          <option value="terminated">終止</option>
        </select>
      </div>
    </div>

    <div v-if="loading" class="loading">
      <i class="fas fa-spinner fa-spin"></i> 加載中...
    </div>

    <div v-else-if="filteredContracts.length === 0" class="empty-state">
      <p>暫無合約</p>
    </div>

    <div v-else class="contracts-grid">
      <div v-for="contract in filteredContracts" :key="contract.contract_id" class="contract-card" @click="selectContract(contract)">
        <div class="card-header">
          <div>
            <h3>{{ contract.title }}</h3>
            <p class="contract-id">{{ contract.contract_id.substring(0, 8) }}...</p>
          </div>
          <span :class="['status-badge', `status-${normalizeStatus(contract.status)}`]">
            {{ getStatusLabel(contract.status) }}
          </span>
        </div>

        <div class="card-body">
          <div class="info-grid">
            <div class="info-item">
              <label>金額:</label>
              <span>${{ parseFloat(contract.amount).toFixed(2) }}</span>
            </div>
            <div class="info-item">
              <label>已支付:</label>
              <span>${{ parseFloat(contract.amount_paid).toFixed(2) }}</span>
            </div>
            <div class="info-item">
              <label>期間:</label>
              <span>{{ formatDate(contract.start_date) }} - {{ formatDate(contract.end_date) }}</span>
            </div>
            <div class="info-item">
              <label>身份:</label>
              <span>{{ isEmployer(contract) ? '雇主' : '工作者' }}</span>
            </div>
          </div>
        </div>

        <div class="card-footer">
          <button @click.stop="viewDetails(contract)" class="btn-view">
            查看詳情
          </button>
        </div>
      </div>
    </div>

    <!-- Contract Details Modal -->
    <div v-if="selectedContractData" class="modal-overlay" @click="closeDetailsModal">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h3>{{ selectedContractData.title }}</h3>
          <button @click="closeDetailsModal" class="close-btn">×</button>
        </div>

        <div class="modal-body">
          <div class="detail-section">
            <h4>基本信息</h4>
            <div class="detail-row">
              <span class="label">合約ID:</span>
              <span class="value">{{ selectedContractData.contract_id }}</span>
            </div>
            <div class="detail-row">
              <span class="label">狀態:</span>
              <span :class="['status-badge', `status-${normalizeStatus(selectedContractData.status)}`]">
                {{ getStatusLabel(selectedContractData.status) }}
              </span>
            </div>
            <div class="detail-row">
              <span class="label">金額:</span>
              <span class="value">${{ parseFloat(selectedContractData.amount).toFixed(2) }}</span>
            </div>
            <div class="detail-row">
              <span class="label">已支付:</span>
              <span class="value">${{ parseFloat(selectedContractData.amount_paid).toFixed(2) }}</span>
            </div>
            <div class="detail-row">
              <span class="label">期間:</span>
              <span class="value">{{ formatDate(selectedContractData.start_date) }} 至 {{ formatDate(selectedContractData.end_date) }}</span>
            </div>
          </div>

          <div class="detail-section">
            <h4>合約內容</h4>
            <div class="contract-content">
              {{ selectedContractData.content }}
            </div>
          </div>

          <div class="detail-section">
            <h4>參與方</h4>
            <div class="detail-row">
              <span class="label">您的身份:</span>
              <span class="value">{{ isEmployer(selectedContractData) ? '雇主' : '工作者' }}</span>
            </div>
          </div>
        </div>

        <div class="modal-footer">
          <button v-if="isFreelancer(selectedContractData)" @click="viewDeliverables" class="btn-deliverables">
            <i class="fas fa-box"></i> 查看交付物
          </button>
          <button @click="openStatusModal" class="btn-status">
            <i class="fas fa-edit"></i> 更新狀態
          </button>
          <button @click="closeDetailsModal" class="btn-close">
            關閉
          </button>
        </div>
      </div>
    </div>

    <!-- Status Update Modal -->
    <div v-if="showStatusModal" class="modal-overlay" @click="closeStatusModal">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h3>更新合約狀態</h3>
          <button @click="closeStatusModal" class="close-btn">×</button>
        </div>

        <div class="modal-body">
          <div class="form-group">
            <label for="status">新狀態:</label>
            <select v-model="selectedStatus2" id="status" class="form-control">
              <option value="">選擇狀態...</option>
              <option v-for="status in availableStatuses" :key="status" :value="status">
                {{ getStatusLabel(status) }}
              </option>
            </select>
          </div>
        </div>

        <div class="modal-footer">
          <button @click="closeStatusModal" class="btn-cancel">取消</button>
          <button @click="submitStatusUpdate" :disabled="!selectedStatus2 || statusUpdating" class="btn-confirm">
            {{ statusUpdating ? '更新中...' : '確認更新' }}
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
const selectedStatus = ref('')
const selectedStatus2 = ref('')
const selectedContractData = ref(null)

const showStatusModal = ref(false)
const statusUpdating = ref(false)

const statusOptions = [
  'in_progress',
  'negotiating',
  'freelancer_acceptance_requested',
  'completed',
  'employer_modification_requested',
  'freelancer_modification_requested',
  'terminated'
]

const filteredContracts = computed(() => {
  if (!selectedStatus.value) {
    return contracts.value
  }
  return contracts.value.filter(c => c.status === selectedStatus.value)
})

const availableStatuses = computed(() => {
  if (!selectedContractData.value) return statusOptions
  return statusOptions.filter(status => status !== selectedContractData.value.status)
})

onMounted(async () => {
  await loadContracts()
})

const loadContracts = async () => {
  loading.value = true
  try {
    console.log('Loading contracts...');
    const response = await getMyContracts()
    console.log('Contracts response:', response);
    contracts.value = response.data || response
    error.value = null
  } catch (err) {
    console.error('Error loading contracts:', err);
    const errorMsg = err.response?.data?.detail || err.message || '加載合約失敗'
    error.value = errorMsg
    alert('加載合約失敗: ' + errorMsg)
  } finally {
    loading.value = false
  }
}

const formatDate = (dateString) => {
  return new Date(dateString).toLocaleDateString('zh-TW', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit'
  })
}

const normalizeStatus = (status) => {
  return status.toLowerCase().replace(/\s+/g, '-')
}

const getStatusLabel = (status) => {
  const labels = {
    'in_progress': '進行中',
    'negotiating': '協商中',
    'freelancer_acceptance_requested': '工作者要求驗收',
    'completed': '已完成',
    'employer_modification_requested': '雇主請求修改',
    'freelancer_modification_requested': '工作者請求修改',
    'terminated': '終止'
  }
  return labels[status] || status
}

const isEmployer = (contract) => {
  return contract.employer_id === authStore.userId
}

const isFreelancer = (contract) => {
  return contract.freelancer_id === authStore.userId
}

const selectContract = (contract) => {
  selectedContractData.value = contract
  selectedStatus2.value = ''
}

const closeDetailsModal = () => {
  selectedContractData.value = null
}

const viewDetails = (contract) => {
  router.push(`/contracts/${contract.contract_id}`)
}

const viewDeliverables = () => {
  if (selectedContractData.value) {
    router.push(`/contracts/${selectedContractData.value.contract_id}/deliverables`)
  }
}

const openStatusModal = () => {
  showStatusModal.value = true
}

const closeStatusModal = () => {
  showStatusModal.value = false
  selectedStatus2.value = ''
}

const submitStatusUpdate = async () => {
  if (!selectedStatus2.value || !selectedContractData.value) return

  statusUpdating.value = true
  try {
    await updateContractStatus(selectedContractData.value.contract_id, selectedStatus2.value)
    await loadContracts()
    closeStatusModal()
    
    // Re-select the contract to show updated status
    const updated = contracts.value.find(c => c.contract_id === selectedContractData.value.contract_id)
    if (updated) {
      selectedContractData.value = updated
    }
  } catch (err) {
    error.value = err.response?.data?.detail || '更新合約狀態失敗'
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

.page-header {
  margin-bottom: 2rem;
}

.page-header h1 {
  margin: 0;
  font-size: 2rem;
  color: #333;
}

.filters-section {
  background: white;
  padding: 1rem;
  border-radius: 0.5rem;
  margin-bottom: 2rem;
  box-shadow: 0 2px 4px rgba(0,0,0,0.05);
}

.filter-group {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.filter-group label {
  font-weight: 600;
  color: #333;
}

.filter-select {
  padding: 0.5rem 0.75rem;
  border: 1px solid #ddd;
  border-radius: 0.25rem;
  font-size: 0.95rem;
  min-width: 200px;
}

.filter-select:focus {
  outline: none;
  border-color: #007bff;
  box-shadow: 0 0 0 3px rgba(0,123,255,0.1);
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
  border-radius: 0.5rem;
  color: #666;
}

.contracts-grid {
  display: grid;
  gap: 1.5rem;
}

.contract-card {
  background: white;
  border: 1px solid #ddd;
  border-radius: 0.5rem;
  overflow: hidden;
  transition: all 0.3s;
  cursor: pointer;
}

.contract-card:hover {
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
  border-color: #007bff;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  padding: 1.5rem;
  border-bottom: 1px solid #eee;
  background: #fafafa;
}

.card-header h3 {
  margin: 0;
  color: #333;
  font-size: 1.1rem;
}

.contract-id {
  margin: 0.5rem 0 0;
  font-size: 0.85rem;
  color: #999;
}

.status-badge {
  padding: 0.5rem 1rem;
  border-radius: 0.25rem;
  font-size: 0.85rem;
  font-weight: 600;
  white-space: nowrap;
}

.status-in-progress {
  background: #cfe2ff;
  color: #084298;
}

.status-negotiating {
  background: #fff3cd;
  color: #664d03;
}

.status-freelancer-acceptance-requested {
  background: #e2e3e5;
  color: #383d41;
}

.status-completed {
  background: #d1e7dd;
  color: #0f5132;
}

.status-employer-modification-requested,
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

.card-footer {
  display: flex;
  gap: 0.5rem;
  padding: 1rem 1.5rem;
  background: #f9f9f9;
  border-top: 1px solid #eee;
}

.btn-view {
  flex: 1;
  padding: 0.75rem 1rem;
  background: #007bff;
  color: white;
  border: none;
  border-radius: 0.25rem;
  cursor: pointer;
  font-weight: 600;
  transition: background 0.3s;
}

.btn-view:hover {
  background: #0056b3;
}

/* Modal Styles */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0,0,0,0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  border-radius: 0.5rem;
  box-shadow: 0 10px 40px rgba(0,0,0,0.2);
  max-width: 600px;
  width: 95%;
  max-height: 90vh;
  overflow-y: auto;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1.5rem;
  border-bottom: 1px solid #eee;
  background: #fafafa;
}

.modal-header h3 {
  margin: 0;
}

.close-btn {
  background: none;
  border: none;
  font-size: 1.5rem;
  cursor: pointer;
  color: #999;
  padding: 0;
}

.close-btn:hover {
  color: #333;
}

.modal-body {
  padding: 1.5rem;
}

.detail-section {
  margin-bottom: 1.5rem;
  padding-bottom: 1.5rem;
  border-bottom: 1px solid #eee;
}

.detail-section:last-child {
  margin-bottom: 0;
  border-bottom: none;
}

.detail-section h4 {
  margin: 0 0 1rem 0;
  color: #333;
  font-size: 1rem;
}

.detail-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.75rem;
  padding: 0.5rem 0;
}

.detail-row .label {
  font-weight: 600;
  color: #666;
  min-width: 100px;
}

.detail-row .value {
  color: #333;
  text-align: right;
  flex: 1;
}

.contract-content {
  background: #f9f9f9;
  padding: 1rem;
  border-radius: 0.25rem;
  color: #333;
  line-height: 1.6;
  white-space: pre-wrap;
  word-break: break-word;
  max-height: 300px;
  overflow-y: auto;
}

.form-control {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #ddd;
  border-radius: 0.25rem;
  font-size: 1rem;
}

.form-control:focus {
  outline: none;
  border-color: #007bff;
  box-shadow: 0 0 0 3px rgba(0,123,255,0.1);
}

.modal-footer {
  display: flex;
  gap: 0.5rem;
  padding: 1rem 1.5rem;
  border-top: 1px solid #eee;
  background: #fafafa;
}

.btn-deliverables,
.btn-status,
.btn-cancel,
.btn-confirm,
.btn-close {
  flex: 1;
  padding: 0.75rem;
  border: none;
  border-radius: 0.25rem;
  cursor: pointer;
  font-weight: 600;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  transition: all 0.3s;
}

.btn-deliverables {
  background: #6c757d;
  color: white;
}

.btn-deliverables:hover {
  background: #5a6268;
}

.btn-status {
  background: #28a745;
  color: white;
}

.btn-status:hover {
  background: #218838;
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

.btn-close {
  background: #e9ecef;
  color: #333;
}

.btn-close:hover {
  background: #dee2e6;
}

@media (max-width: 768px) {
  .card-footer {
    flex-direction: column;
  }

  .info-grid {
    grid-template-columns: 1fr 1fr;
  }

  .modal-footer {
    flex-direction: column;
  }
}
</style>
