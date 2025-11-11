<template>
  <div class="project-detail-container">
    <div v-if="loading" class="loading">Loading project...</div>
    <div v-else-if="!project" class="error">Project not found</div>
    <div v-else class="project-detail">
      <div class="project-header">
        <h1>{{ project.title }}</h1>
        <span class="status" :class="project.status">{{ project.status }}</span>
      </div>

      <div class="project-content">
        <div class="main-content">
          <div class="section">
            <h2>Project Description</h2>
            <p>{{ project.description }}</p>
          </div>

          <div class="section">
            <h2>Project Details</h2>
            <div class="details-grid">
              <div class="detail-item">
                <strong>Budget:</strong>
                <span>${{ project.budget }} ({{ project.budget_type }})</span>
              </div>
              <div class="detail-item">
                <strong>Work Type:</strong>
                <span>{{ project.work_type || 'N/A' }}</span>
              </div>
              <div class="detail-item">
                <strong>Location:</strong>
                <span>{{ project.location || 'N/A' }}</span>
              </div>
              <div class="detail-item">
                <strong>Deadline:</strong>
                <span>{{ formatDate(project.deadline) }}</span>
              </div>
            </div>
          </div>

          <div v-if="project.required_skills" class="section">
            <h2>Required Skills</h2>
            <div class="skills-list">
              <span v-for="(skill, index) in getRequiredSkills()" :key="index" class="skill-tag">
                {{ skill }}
              </span>
            </div>
          </div>
        </div>

        <div class="sidebar">
          <div class="proposal-card">
            <h3>Submit a Proposal</h3>
            <form @submit.prevent="submitProposal">
              <div class="form-group">
                <label for="coverLetter">Cover Letter</label>
                <textarea
                  v-model="proposalForm.cover_letter"
                  id="coverLetter"
                  placeholder="Tell the employer why you're a good fit..."
                  rows="5"
                ></textarea>
              </div>

              <div class="form-group">
                <label for="proposedRate">Proposed Rate ($)</label>
                <input
                  v-model="proposalForm.proposed_rate"
                  type="number"
                  id="proposedRate"
                  placeholder="Your proposed rate"
                  step="0.01"
                />
              </div>

              <div class="form-group">
                <label for="estimatedDuration">Estimated Duration</label>
                <input
                  v-model="proposalForm.estimated_duration"
                  type="text"
                  id="estimatedDuration"
                  placeholder="e.g., 2 weeks, 1 month"
                />
              </div>

              <button
                type="submit"
                :disabled="submittingProposal"
                class="btn-submit"
              >
                {{ submittingProposal ? 'Submitting...' : 'Submit Proposal' }}
              </button>
            </form>
            <p v-if="proposalError" class="error-msg">{{ proposalError }}</p>
            <p v-if="proposalSuccess" class="success-msg">Proposal submitted successfully!</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { getProject, submitProposal as apiSubmitProposal } from '@/api/project'

const route = useRoute()
const project = ref(null)
const loading = ref(true)
const submittingProposal = ref(false)
const proposalError = ref('')
const proposalSuccess = ref(false)

const proposalForm = ref({
  cover_letter: '',
  proposed_rate: null,
  estimated_duration: ''
})

onMounted(async () => {
  try {
    const response = await getProject(route.params.projectId)
    project.value = response.data
  } catch (error) {
    console.error('Failed to load project:', error)
  } finally {
    loading.value = false
  }
})

const submitProposal = async () => {
  proposalError.value = ''
  proposalSuccess.value = false
  submittingProposal.value = true

  try {
    await apiSubmitProposal(project.value.project_id, proposalForm.value)
    proposalSuccess.value = true
    proposalForm.value = {
      cover_letter: '',
      proposed_rate: null,
      estimated_duration: ''
    }
    setTimeout(() => {
      proposalSuccess.value = false
    }, 3000)
  } catch (error) {
    proposalError.value = error.response?.data?.detail || 'Failed to submit proposal'
  } finally {
    submittingProposal.value = false
  }
}

const formatDate = (date) => {
  return new Date(date).toLocaleDateString()
}

const getRequiredSkills = () => {
  if (!project.value.required_skills) return []
  try {
    return JSON.parse(project.value.required_skills)
  } catch {
    return []
  }
}
</script>

<style scoped>
.project-detail-container {
  max-width: 1200px;
  margin: 2rem auto;
  padding: 0 2rem;
}

.loading,
.error {
  text-align: center;
  padding: 2rem;
  font-size: 1.1rem;
}

.error {
  color: #ff6b6b;
}

.project-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
  border-bottom: 2px solid #eee;
  padding-bottom: 1rem;
}

.project-header h1 {
  font-size: 2rem;
  color: #333;
}

.status {
  padding: 0.5rem 1rem;
  border-radius: 20px;
  font-weight: 600;
  font-size: 0.95rem;
}

.status.recruiting {
  background: #d4edda;
  color: #155724;
}

.project-content {
  display: grid;
  grid-template-columns: 1fr 350px;
  gap: 2rem;
}

.section {
  background: white;
  padding: 1.5rem;
  border-radius: 8px;
  border: 1px solid #ddd;
  margin-bottom: 1.5rem;
}

.section h2 {
  font-size: 1.3rem;
  margin-bottom: 1rem;
  color: #333;
}

.section p {
  color: #666;
  line-height: 1.6;
}

.details-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1rem;
}

.detail-item {
  padding: 0.75rem;
  background: #f5f5f5;
  border-radius: 4px;
}

.detail-item strong {
  display: block;
  color: #333;
  margin-bottom: 0.25rem;
}

.detail-item span {
  color: #666;
}

.skills-list {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}

.skill-tag {
  background: #e7f3ff;
  color: #007bff;
  padding: 0.5rem 1rem;
  border-radius: 20px;
  font-size: 0.9rem;
}

.sidebar {
  position: sticky;
  top: 20px;
}

.proposal-card {
  background: white;
  border: 1px solid #ddd;
  border-radius: 8px;
  padding: 1.5rem;
}

.proposal-card h3 {
  font-size: 1.2rem;
  margin-bottom: 1rem;
  color: #333;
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

.form-group textarea,
.form-group input {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 0.95rem;
  font-family: inherit;
}

.form-group textarea:focus,
.form-group input:focus {
  outline: none;
  border-color: #007bff;
  box-shadow: 0 0 5px rgba(0, 123, 255, 0.2);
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
  margin-top: 0.5rem;
}

.btn-submit:hover:not(:disabled) {
  background: #0056b3;
}

.btn-submit:disabled {
  background: #ccc;
  cursor: not-allowed;
}

.error-msg {
  color: #ff6b6b;
  font-size: 0.9rem;
  margin-top: 0.75rem;
}

.success-msg {
  color: #51cf66;
  font-size: 0.9rem;
  margin-top: 0.75rem;
}

@media (max-width: 768px) {
  .project-content {
    grid-template-columns: 1fr;
  }

  .details-grid {
    grid-template-columns: 1fr;
  }

  .sidebar {
    position: static;
  }
}
</style>
