<template>
  <div class="my-projects-container">
    <div class="header">
      <h2>My Projects</h2>
      <router-link to="/projects/create" class="btn-create">+ Create New Project</router-link>
    </div>

    <div v-if="loading" class="loading">Loading your projects...</div>

    <div v-else-if="error" class="error">{{ error }}</div>

    <div v-else-if="projects.length === 0" class="no-projects">
      <p>You haven't posted any projects yet.</p>
      <router-link to="/projects/create" class="btn-create">Post Your First Project</router-link>
    </div>

    <div v-else class="projects-table-container">
      <table class="projects-table">
        <thead>
          <tr>
            <th>Project Name</th>
            <th>Status</th>
            <th>Budget</th>
            <th>Proposals</th>
            <th>Created Date</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="project in projects" :key="project.id" :class="`status-${project.status}`">
            <td class="project-name">{{ project.title }}</td>
            <td class="status-badge">
              <span :class="`badge badge-${getStatusClass(project.status)}`">
                {{ project.status }}
              </span>
            </td>
            <td>{{ formatCurrency(project.budget) }}</td>
            <td class="proposal-count">
              <span v-if="project.proposal_count > 0" class="count-badge">
                {{ project.proposal_count }}
              </span>
              <span v-else class="count-badge empty">0</span>
            </td>
            <td>{{ formatDate(project.created_at) }}</td>
            <td class="actions">
              <router-link :to="`/projects/${project.id}`" class="btn-action">View</router-link>
              <button @click="viewProposals(project.id)" class="btn-action">Proposals</button>
              <button
                v-if="project.status === '招募中'"
                @click="closeProject(project.id)"
                class="btn-action btn-close"
              >
                Close
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Modal for viewing proposals -->
    <div v-if="showProposalModal" class="modal-overlay" @click="closeProposalModal">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h3>Proposals for {{ selectedProjectTitle }}</h3>
          <button class="close-btn" @click="closeProposalModal">×</button>
        </div>

        <div v-if="proposalLoading" class="loading">Loading proposals...</div>
        <div v-else-if="proposalError" class="error">{{ proposalError }}</div>
        <div v-else-if="proposals.length === 0" class="no-proposals">No proposals yet</div>
        <div v-else class="proposals-list">
          <div v-for="proposal in proposals" :key="proposal.id" class="proposal-card">
            <div class="proposal-header">
              <h4>{{ proposal.freelancer_name }}</h4>
              <span :class="`status-badge badge-${getProposalStatusClass(proposal.status)}`">
                {{ proposal.status }}
              </span>
            </div>
            <p class="cover-letter">{{ proposal.cover_letter }}</p>
            <div class="proposal-details">
              <div><strong>Proposed Rate:</strong> {{ formatCurrency(proposal.proposed_rate) }}</div>
              <div><strong>Estimated Duration:</strong> {{ proposal.estimated_duration }}</div>
              <div><strong>Submitted:</strong> {{ formatDate(proposal.created_at) }}</div>
            </div>
            <div class="proposal-actions">
              <button
                v-if="proposal.status === '待審核'"
                @click="updateProposalStatus(proposal.proposal_id, '已接受')"
                class="btn-accept"
              >
                Accept
              </button>
              <button
                v-if="proposal.status === '待審核'"
                @click="updateProposalStatus(proposal.proposal_id, '已拒絕')"
                class="btn-reject"
              >
                Reject
              </button>
              <router-link
                v-if="proposal.status === '已接受'"
                :to="`/contracts/create/${selectedProjectId}?proposalId=${proposal.proposal_id}`"
                class="btn-contract"
              >
                Create Contract
              </router-link>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getMyProjects, getProjectProposals, updateProposalStatus as updateProposalStatusAPI } from '@/api/project'

const router = useRouter()

const projects = ref([])
const proposals = ref([])
const loading = ref(false)
const error = ref('')
const proposalLoading = ref(false)
const proposalError = ref('')
const showProposalModal = ref(false)
const selectedProjectId = ref(null)
const selectedProjectTitle = ref('')

const formatCurrency = (amount) => {
  return `$${parseFloat(amount).toFixed(2)}`
}

const formatDate = (dateString) => {
  return new Date(dateString).toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric'
  })
}

const getStatusClass = (status) => {
  const statusMap = {
    '招募中': 'recruiting',
    '進行中': 'in-progress',
    '已完成': 'completed',
    '已關閉': 'closed',
    '已取消': 'cancelled'
  }
  return statusMap[status] || 'recruiting'
}

const getProposalStatusClass = (status) => {
  const statusMap = {
    '待審核': 'pending',
    '已接受': 'accepted',
    '已拒絕': 'rejected',
    '已取消': 'cancelled'
  }
  return statusMap[status] || 'pending'
}

const viewProposals = async (projectId) => {
  selectedProjectId.value = projectId
  const project = projects.value.find((p) => p.id === projectId)
  selectedProjectTitle.value = project?.title || 'Project'
  showProposalModal.value = true

  proposalLoading.value = true
  proposalError.value = ''

  try {
    const data = await getProjectProposals(projectId)
    proposals.value = data
  } catch (err) {
    proposalError.value = err.response?.data?.detail || 'Failed to load proposals'
  } finally {
    proposalLoading.value = false
  }
}

const closeProposalModal = () => {
  showProposalModal.value = false
  selectedProjectId.value = null
  proposals.value = []
}

const updateProposalStatus = async (proposalId, newStatus) => {
  try {
    await updateProposalStatusAPI(proposalId, newStatus)
    // Refresh proposals
    if (selectedProjectId.value) {
      await viewProposals(selectedProjectId.value)
    }
  } catch (err) {
    proposalError.value = err.response?.data?.detail || 'Failed to update proposal status'
  }
}

const closeProject = async (projectId) => {
  if (!confirm('Are you sure you want to close this project?')) return

  try {
    // Implement close project functionality
    // For now, this would be a backend call to update project status
    alert('Close project functionality coming soon')
  } catch (err) {
    error.value = err.response?.data?.detail || 'Failed to close project'
  }
}

const loadProjects = async () => {
  loading.value = true
  error.value = ''

  try {
    const data = await getMyProjects()
    projects.value = data
  } catch (err) {
    error.value = err.response?.data?.detail || 'Failed to load projects'
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadProjects()
})
</script>

<style scoped>
.my-projects-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 2rem;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
}

.header h2 {
  color: #333;
  margin: 0;
}

.btn-create {
  background: #007bff;
  color: white;
  padding: 0.75rem 1.5rem;
  border-radius: 4px;
  text-decoration: none;
  font-weight: 600;
  transition: background 0.3s;
}

.btn-create:hover {
  background: #0056b3;
}

.loading,
.error,
.no-projects {
  text-align: center;
  padding: 2rem;
}

.error {
  background: #ffe7e7;
  color: #ff6b6b;
  border-radius: 4px;
}

.no-projects {
  background: #f8f9fa;
  border-radius: 8px;
}

.no-projects p {
  color: #666;
  margin-bottom: 1rem;
}

.projects-table-container {
  background: white;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
}

.projects-table {
  width: 100%;
  border-collapse: collapse;
}

.projects-table thead {
  background: #f8f9fa;
  border-bottom: 2px solid #dee2e6;
}

.projects-table th {
  padding: 1rem;
  text-align: left;
  font-weight: 600;
  color: #333;
}

.projects-table td {
  padding: 1rem;
  border-bottom: 1px solid #dee2e6;
}

.projects-table tbody tr:hover {
  background: #f8f9fa;
}

.project-name {
  font-weight: 500;
  color: #007bff;
}

.status-badge {
  display: inline-block;
}

.badge {
  padding: 0.35rem 0.75rem;
  border-radius: 20px;
  font-size: 0.85rem;
  font-weight: 600;
}

.badge-recruiting {
  background: #d4edda;
  color: #155724;
}

.badge-in-progress {
  background: #cce5ff;
  color: #004085;
}

.badge-completed {
  background: #d1ecf1;
  color: #0c5460;
}

.badge-closed {
  background: #f8d7da;
  color: #721c24;
}

.badge-cancelled {
  background: #e2e3e5;
  color: #383d41;
}

.proposal-count {
  text-align: center;
}

.count-badge {
  display: inline-block;
  background: #007bff;
  color: white;
  padding: 0.35rem 0.75rem;
  border-radius: 20px;
  font-weight: 600;
  min-width: 2rem;
  text-align: center;
}

.count-badge.empty {
  background: #e9ecef;
  color: #666;
}

.actions {
  display: flex;
  gap: 0.5rem;
  flex-wrap: wrap;
}

.btn-action {
  padding: 0.5rem 0.75rem;
  border: 1px solid #dee2e6;
  background: white;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.9rem;
  transition: all 0.3s;
}

.btn-action:hover {
  background: #f8f9fa;
  border-color: #007bff;
  color: #007bff;
}

.btn-close {
  color: #dc3545;
  border-color: #dc3545;
}

.btn-close:hover {
  background: #ffe7e7;
  color: #dc3545;
}

/* Modal */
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
  max-width: 600px;
  width: 90%;
  max-height: 80vh;
  overflow-y: auto;
  box-shadow: 0 5px 30px rgba(0, 0, 0, 0.3);
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1.5rem;
  border-bottom: 1px solid #dee2e6;
  background: #f8f9fa;
}

.modal-header h3 {
  margin: 0;
  color: #333;
}

.close-btn {
  background: none;
  border: none;
  font-size: 1.5rem;
  cursor: pointer;
  color: #666;
}

.close-btn:hover {
  color: #333;
}

.no-proposals {
  text-align: center;
  padding: 2rem;
  color: #666;
}

.proposals-list {
  padding: 1rem;
}

.proposal-card {
  border: 1px solid #dee2e6;
  border-radius: 4px;
  padding: 1rem;
  margin-bottom: 1rem;
}

.proposal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.proposal-header h4 {
  margin: 0;
  color: #333;
}

.cover-letter {
  color: #666;
  margin: 1rem 0;
  padding: 0.75rem;
  background: #f8f9fa;
  border-radius: 4px;
}

.proposal-details {
  color: #666;
  font-size: 0.9rem;
  margin: 1rem 0;
}

.proposal-details div {
  margin: 0.5rem 0;
}

.proposal-actions {
  display: flex;
  gap: 0.5rem;
  margin-top: 1rem;
}

.btn-accept {
  flex: 1;
  padding: 0.5rem;
  background: #28a745;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-weight: 600;
}

.btn-accept:hover {
  background: #218838;
}

.btn-reject {
  flex: 1;
  padding: 0.5rem;
  background: #dc3545;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-weight: 600;
}

.btn-reject:hover {
  background: #c82333;
}

.btn-contract {
  flex: 1;
  padding: 0.5rem;
  background: #6f42c1;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-weight: 600;
  text-decoration: none;
  display: flex;
  align-items: center;
  justify-content: center;
}

.btn-contract:hover {
  background: #5a32a3;
}

@media (max-width: 768px) {
  .header {
    flex-direction: column;
    gap: 1rem;
  }

  .btn-create {
    width: 100%;
    text-align: center;
  }

  .projects-table {
    font-size: 0.9rem;
  }

  .projects-table th,
  .projects-table td {
    padding: 0.75rem;
  }

  .actions {
    flex-direction: column;
  }

  .btn-action {
    width: 100%;
  }
}
</style>
