<template>
  <div class="projects-container">
    <div class="projects-header">
      <h1>Available Projects</h1>
      <div class="filters">
        <input
          v-model="searchQuery"
          type="text"
          placeholder="Search projects..."
          class="search-input"
        />
        <select v-model="statusFilter" class="filter-select">
          <option value="">All Status</option>
          <option value="招募中">Recruiting</option>
          <option value="進行中">In Progress</option>
        </select>
      </div>
    </div>

    <div v-if="loading" class="loading">Loading projects...</div>
    <div v-else-if="filteredProjects.length === 0" class="no-projects">
      No projects found. Try adjusting your filters.
    </div>
    <div v-else class="projects-list">
      <div
        v-for="project in filteredProjects"
        :key="project.project_id"
        class="project-card"
        @click="goToProject(project.project_id)"
      >
        <h3>{{ project.title }}</h3>
        <p class="description">{{ project.description.substring(0, 150) }}...</p>
        <div class="project-info">
          <span class="budget">💰 ${{ project.budget }} ({{ project.budget_type }})</span>
          <span class="status" :class="project.status">{{ project.status }}</span>
        </div>
        <div class="project-meta">
          <span v-if="project.work_type">📍 {{ project.work_type }}</span>
          <span v-if="project.deadline">⏰ Due: {{ formatDate(project.deadline) }}</span>
        </div>
      </div>
    </div>

    <div class="pagination">
      <button
        @click="previousPage"
        :disabled="skip === 0"
        class="btn-nav"
      >
        ← Previous
      </button>
      <span class="page-info">
        Page {{ currentPage }} of {{ totalPages }}
      </span>
      <button
        @click="nextPage"
        :disabled="!hasMore"
        class="btn-nav"
      >
        Next →
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getProjects } from '@/api/project'

const router = useRouter()

const projects = ref([])
const searchQuery = ref('')
const statusFilter = ref('')
const loading = ref(false)
const skip = ref(0)
const limit = ref(10)
const total = ref(0)

const currentPage = computed(() => Math.floor(skip.value / limit.value) + 1)
const totalPages = computed(() => Math.ceil(total.value / limit.value))
const hasMore = computed(() => skip.value + limit.value < total.value)

const filteredProjects = computed(() => {
  return projects.value.filter(p => {
    const matchesSearch = p.title.toLowerCase().includes(searchQuery.value.toLowerCase()) ||
                         p.description.toLowerCase().includes(searchQuery.value.toLowerCase())
    const matchesStatus = !statusFilter.value || p.status === statusFilter.value
    return matchesSearch && matchesStatus
  })
})

onMounted(() => {
  loadProjects()
})

const loadProjects = async () => {
  loading.value = true
  try {
    const response = await getProjects(skip.value, limit.value)
    projects.value = response.data
    total.value = response.data.length
  } catch (error) {
    console.error('Failed to load projects:', error)
  } finally {
    loading.value = false
  }
}

const goToProject = (projectId) => {
  router.push(`/projects/${projectId}`)
}

const previousPage = () => {
  skip.value = Math.max(0, skip.value - limit.value)
  loadProjects()
}

const nextPage = () => {
  skip.value += limit.value
  loadProjects()
}

const formatDate = (date) => {
  return new Date(date).toLocaleDateString()
}
</script>

<style scoped>
.projects-container {
  max-width: 1200px;
  margin: 2rem auto;
  padding: 0 2rem;
}

.projects-header {
  margin-bottom: 2rem;
}

.projects-header h1 {
  font-size: 2rem;
  margin-bottom: 1rem;
  color: #333;
}

.filters {
  display: flex;
  gap: 1rem;
  margin-bottom: 1.5rem;
}

.search-input,
.filter-select {
  padding: 0.75rem;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 1rem;
}

.search-input {
  flex: 1;
}

.loading,
.no-projects {
  text-align: center;
  padding: 2rem;
  color: #666;
  font-size: 1.1rem;
}

.projects-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 1.5rem;
  margin-bottom: 2rem;
}

.project-card {
  background: white;
  border: 1px solid #ddd;
  border-radius: 8px;
  padding: 1.5rem;
  cursor: pointer;
  transition: all 0.3s ease;
}

.project-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  transform: translateY(-4px);
}

.project-card h3 {
  font-size: 1.3rem;
  margin-bottom: 0.5rem;
  color: #333;
}

.description {
  color: #666;
  margin-bottom: 1rem;
  line-height: 1.5;
}

.project-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
  font-size: 0.95rem;
}

.budget {
  color: #28a745;
  font-weight: 600;
}

.status {
  padding: 0.25rem 0.75rem;
  border-radius: 20px;
  font-size: 0.85rem;
  font-weight: 600;
}

.status.recruiting {
  background: #d4edda;
  color: #155724;
}

.status.in_progress {
  background: #d1ecf1;
  color: #0c5460;
}

.project-meta {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  font-size: 0.9rem;
  color: #666;
}

.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 1rem;
  margin-top: 2rem;
}

.btn-nav {
  padding: 0.75rem 1.5rem;
  background: #007bff;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-weight: 600;
}

.btn-nav:hover:not(:disabled) {
  background: #0056b3;
}

.btn-nav:disabled {
  background: #ccc;
  cursor: not-allowed;
}

.page-info {
  color: #666;
  font-weight: 500;
}
</style>
