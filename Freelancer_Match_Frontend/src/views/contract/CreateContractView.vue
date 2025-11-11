<template>
  <div class="create-contract-container">
    <div class="form-box">
      <h2>Create Contract from Proposal</h2>

      <div v-if="error" class="error">{{ error }}</div>

      <form @submit.prevent="handleSubmit">
        <!-- Proposal Info (Pre-filled) -->
        <div class="section">
          <h3>Proposal Information</h3>
          <div class="info-grid">
            <div class="info-item">
              <label>Project:</label>
              <span>{{ proposalInfo.projectTitle }}</span>
            </div>
            <div class="info-item">
              <label>Freelancer:</label>
              <span>{{ proposalInfo.freelancerEmail }}</span>
            </div>
            <div class="info-item">
              <label>Proposed Rate:</label>
              <span>${{ proposalInfo.proposedRate }}</span>
            </div>
            <div class="info-item">
              <label>Estimated Duration:</label>
              <span>{{ proposalInfo.estimatedDuration }}</span>
            </div>
          </div>
        </div>

        <!-- Contract Details -->
        <div class="section">
          <h3>Contract Details</h3>

          <div class="form-group">
            <label for="title">Contract Title *</label>
            <input
              v-model="form.title"
              type="text"
              id="title"
              placeholder="e.g., React Dashboard Development"
              required
            />
          </div>

          <div class="form-group">
            <label for="content">Contract Content *</label>
            <textarea
              v-model="form.content"
              id="content"
              placeholder="Define the terms, deliverables, and conditions..."
              rows="8"
              required
            ></textarea>
          </div>

          <div class="form-row">
            <div class="form-group">
              <label for="amount">Contract Amount ($) *</label>
              <input
                v-model="form.amount"
                type="number"
                id="amount"
                placeholder="0.00"
                step="0.01"
                required
              />
            </div>

            <div class="form-group">
              <label for="startDate">Start Date *</label>
              <input
                v-model="form.start_date"
                type="datetime-local"
                id="startDate"
                required
              />
            </div>

            <div class="form-group">
              <label for="endDate">End Date *</label>
              <input
                v-model="form.end_date"
                type="datetime-local"
                id="endDate"
                required
              />
            </div>
          </div>
        </div>

        <button type="submit" :disabled="loading" class="btn-submit">
          {{ loading ? 'Creating Contract...' : 'Create Contract' }}
        </button>

        <router-link to="/my-projects" class="btn-back">Back to My Projects</router-link>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { getProjectProposals, getProject } from '@/api/project'
import { createContract } from '@/api/contract'

const router = useRouter()
const route = useRoute()

const projectId = ref('')
const proposalId = ref('')
const form = ref({
  title: '',
  content: '',
  amount: '',
  start_date: '',
  end_date: ''
})

const proposalInfo = ref({
  projectTitle: '',
  freelancerEmail: '',
  proposedRate: '',
  estimatedDuration: ''
})

const loading = ref(false)
const error = ref('')

onMounted(async () => {
  projectId.value = route.params.projectId
  proposalId.value = route.query.proposalId

  if (!projectId.value || !proposalId.value) {
    error.value = 'Missing project or proposal ID'
    return
  }

  try {
    // Load project info
    const project = await getProject(projectId.value)
    proposalInfo.value.projectTitle = project.title

    // Load proposal info
    const proposals = await getProjectProposals(projectId.value)
    const proposal = proposals.find(p => p.proposal_id === proposalId.value)

    if (!proposal) {
      error.value = 'Proposal not found'
      return
    }

    proposalInfo.value.freelancerEmail = proposal.freelancer_id // Will be updated to show email later
    proposalInfo.value.proposedRate = proposal.proposed_rate || 0
    proposalInfo.value.estimatedDuration = proposal.estimated_duration || 'Not specified'

    // Pre-fill contract amount
    form.value.amount = proposal.proposed_rate || ''
  } catch (err) {
    error.value = err.response?.data?.detail || 'Failed to load proposal information'
  }
}
)

const handleSubmit = async () => {
  error.value = ''
  loading.value = true

  try {
    const data = {
      proposal_id: proposalId.value,
      title: form.value.title,
      content: form.value.content,
      amount: parseFloat(form.value.amount),
      start_date: form.value.start_date,
      end_date: form.value.end_date
    }

    await createContract(data)
    router.push('/my-contracts')
  } catch (err) {
    error.value = err.response?.data?.detail || 'Failed to create contract'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.create-contract-container {
  max-width: 800px;
  margin: 2rem auto;
  padding: 0 2rem;
}

.form-box {
  background: white;
  padding: 2rem;
  border-radius: 8px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
}

.form-box h2 {
  margin-bottom: 1.5rem;
  color: #333;
}

.section {
  margin-bottom: 2rem;
  padding-bottom: 2rem;
  border-bottom: 1px solid #eee;
}

.section:last-of-type {
  border-bottom: none;
}

.section h3 {
  color: #555;
  margin-bottom: 1rem;
  font-size: 1rem;
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 1rem;
  background: #f9f9f9;
  padding: 1rem;
  border-radius: 4px;
}

.info-item {
  display: flex;
  flex-direction: column;
}

.info-item label {
  color: #888;
  font-size: 0.9rem;
  font-weight: 500;
  margin-bottom: 0.25rem;
}

.info-item span {
  color: #333;
  font-weight: 600;
}

.form-group {
  margin-bottom: 1.5rem;
}

label {
  display: block;
  margin-bottom: 0.5rem;
  color: #333;
  font-weight: 500;
}

input,
textarea {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 1rem;
  font-family: inherit;
  box-sizing: border-box;
}

input:focus,
textarea:focus {
  outline: none;
  border-color: #007bff;
  box-shadow: 0 0 5px rgba(0, 123, 255, 0.2);
}

.form-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
}

.error {
  background: #ffe7e7;
  color: #ff6b6b;
  padding: 1rem;
  border-radius: 4px;
  margin-bottom: 1.5rem;
}

.btn-submit {
  width: 100%;
  padding: 0.75rem;
  background: #007bff;
  color: white;
  border: none;
  border-radius: 4px;
  font-weight: 600;
  cursor: pointer;
  font-size: 1rem;
  margin-bottom: 1rem;
}

.btn-submit:hover:not(:disabled) {
  background: #0056b3;
}

.btn-submit:disabled {
  background: #ccc;
  cursor: not-allowed;
}

.btn-back {
  display: inline-block;
  color: #007bff;
  text-decoration: none;
  font-weight: 500;
}

.btn-back:hover {
  text-decoration: underline;
}

@media (max-width: 600px) {
  .form-row {
    grid-template-columns: 1fr;
  }

  .info-grid {
    grid-template-columns: 1fr;
  }
}
</style>
