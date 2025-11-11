<template>
  <div class="create-project-container">
    <div class="form-box">
      <h2>Post a New Project</h2>

      <form @submit.prevent="handleSubmit">
        <div class="form-group">
          <label for="title">Project Title *</label>
          <input
            v-model="form.title"
            type="text"
            id="title"
            placeholder="e.g., Build a React Dashboard"
            required
          />
        </div>

        <div class="form-group">
          <label for="description">Project Description *</label>
          <textarea
            v-model="form.description"
            id="description"
            placeholder="Describe your project in detail..."
            rows="6"
            required
          ></textarea>
        </div>

        <div class="form-row">
          <div class="form-group">
            <label for="budget">Budget *</label>
            <input
              v-model="form.budget"
              type="number"
              id="budget"
              placeholder="0.00"
              step="0.01"
              required
            />
          </div>

          <div class="form-group">
            <label for="budgetType">Budget Type *</label>
            <select v-model="form.budget_type" id="budgetType" required>
              <option value="">Select budget type</option>
              <option value="時薪制">Hourly Rate</option>
              <option value="固定價格">Fixed Price</option>
              <option value="合約制">Contract</option>
            </select>
          </div>
        </div>

        <div class="form-row">
          <div class="form-group">
            <label for="workType">Work Type</label>
            <select v-model="form.work_type" id="workType">
              <option value="">Select work type</option>
              <option value="remote">Remote</option>
              <option value="onsite">On-site</option>
              <option value="hybrid">Hybrid</option>
            </select>
          </div>

          <div class="form-group">
            <label for="location">Location</label>
            <input
              v-model="form.location"
              type="text"
              id="location"
              placeholder="e.g., New York, NY"
            />
          </div>
        </div>

        <div class="form-row">
          <div class="form-group">
            <label for="startDate">Start Date</label>
            <input
              v-model="form.start_date"
              type="datetime-local"
              id="startDate"
            />
          </div>

          <div class="form-group">
            <label for="deadline">Deadline</label>
            <input
              v-model="form.deadline"
              type="datetime-local"
              id="deadline"
            />
          </div>
        </div>

        <div class="form-group">
          <label for="skills">Required Skills</label>
          <div class="skills-input">
            <input
              v-model="skillInput"
              type="text"
              id="skills"
              placeholder="Add a required skill"
              @keyup.enter="addSkill"
            />
            <button type="button" @click="addSkill" class="btn-add">Add</button>
          </div>
          <div v-if="form.required_skills && form.required_skills.length > 0" class="skill-list">
            <span v-for="(skill, index) in form.required_skills" :key="index" class="skill-tag">
              {{ skill }}
              <button type="button" @click="removeSkill(index)" class="remove-btn">×</button>
            </span>
          </div>
        </div>

        <div v-if="error" class="error">{{ error }}</div>

        <button type="submit" :disabled="loading" class="btn-submit">
          {{ loading ? 'Posting...' : 'Post Project' }}
        </button>

        <router-link to="/my-projects" class="btn-back">Back to My Projects</router-link>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { createProject } from '@/api/project'

const router = useRouter()

const form = ref({
  title: '',
  description: '',
  budget: '',
  budget_type: '',
  work_type: '',
  location: '',
  start_date: '',
  deadline: '',
  required_skills: []
})

const skillInput = ref('')
const loading = ref(false)
const error = ref('')

const addSkill = () => {
  if (skillInput.value && !form.value.required_skills.includes(skillInput.value)) {
    form.value.required_skills.push(skillInput.value)
    skillInput.value = ''
  }
}

const removeSkill = (index) => {
  form.value.required_skills.splice(index, 1)
}

const handleSubmit = async () => {
  error.value = ''
  loading.value = true

  try {
    await createProject(form.value)
    router.push('/my-projects')
  } catch (err) {
    error.value = err.response?.data?.detail || 'Failed to create project'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.create-project-container {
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
textarea,
select {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 1rem;
  font-family: inherit;
  box-sizing: border-box;
}

input:focus,
textarea:focus,
select:focus {
  outline: none;
  border-color: #007bff;
  box-shadow: 0 0 5px rgba(0, 123, 255, 0.2);
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1rem;
}

.skills-input {
  display: flex;
  gap: 0.5rem;
  margin-bottom: 1rem;
}

.skills-input input {
  flex: 1;
}

.btn-add {
  padding: 0.75rem 1rem;
  background: #28a745;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-weight: 600;
}

.btn-add:hover {
  background: #218838;
}

.skill-list {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}

.skill-tag {
  background: #e7f3ff;
  color: #007bff;
  padding: 0.5rem 0.75rem;
  border-radius: 20px;
  font-size: 0.9rem;
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
}

.remove-btn {
  background: none;
  border: none;
  color: #007bff;
  cursor: pointer;
  font-size: 1.2rem;
  padding: 0;
}

.remove-btn:hover {
  color: #0056b3;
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
}
</style>
