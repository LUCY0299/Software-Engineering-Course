<template>
  <div class="job-recommendations-container">
    <!-- Header -->
    <div class="recommendations-header">
      <h1>🎯 推薦的項目</h1>
      <p class="subtitle">根據您的技能為您推薦的項目</p>
    </div>

    <!-- Filters -->
    <div class="filters-section">
      <input 
        v-model="searchQuery"
        type="text" 
        placeholder="搜索項目..." 
        class="search-input"
      />
      <select v-model="sortBy" class="sort-select">
        <option value="score">推薦評分(高到低)</option>
        <option value="budget">預算(高到低)</option>
        <option value="recent">最新(新到舊)</option>
      </select>
    </div>

    <!-- Loading State -->
    <div v-if="loading" class="loading-state">
      <div class="spinner"></div>
      <p>正在加載推薦項目...</p>
    </div>

    <!-- Error State -->
    <div v-else-if="error" class="error-state">
      <p>❌ {{ error }}</p>
      <button @click="loadRecommendations" class="retry-btn">重試</button>
    </div>

    <!-- No Results -->
    <div v-else-if="filteredRecommendations.length === 0" class="no-results">
      <div class="no-results-icon">📭</div>
      <p>暫無推薦項目</p>
      <p class="hint">請完善您的檔案和技能，以獲得更好的推薦</p>
    </div>

    <!-- Recommendations List -->
    <div v-else class="recommendations-grid">
      <div 
        v-for="(rec, index) in paginatedRecommendations" 
        :key="index"
        class="recommendation-card"
        @click="viewProjectDetails(rec.project)"
      >
        <!-- Score Badge -->
        <div class="score-badge" :class="getScoreBadgeClass(rec.score)">
          {{ Math.round(rec.score) }}%
        </div>

        <!-- Project Header -->
        <div class="card-header">
          <h3 class="project-title">{{ rec.project.title }}</h3>
          <span class="status-badge" :class="rec.project.status">
            {{ getStatusLabel(rec.project.status) }}
          </span>
        </div>

        <!-- Description -->
        <p class="project-description">
          {{ truncateText(rec.project.description, 100) }}
        </p>

        <!-- Matched Skills -->
        <div v-if="rec.matched_skills.length > 0" class="matched-skills">
          <strong>✓ 匹配的技能：</strong>
          <div class="skill-tags">
            <span 
              v-for="skill in rec.matched_skills.slice(0, 3)" 
              :key="skill"
              class="skill-tag matched"
            >
              {{ skill }}
            </span>
            <span v-if="rec.matched_skills.length > 3" class="skill-tag">
              +{{ rec.matched_skills.length - 3 }}
            </span>
          </div>
        </div>

        <!-- Required Skills -->
        <div class="required-skills">
          <strong>需要的技能：</strong>
          <div class="skill-tags">
            <span 
              v-for="skill in rec.project.skills.slice(0, 3)" 
              :key="skill"
              class="skill-tag"
            >
              {{ skill }}
            </span>
            <span v-if="rec.project.skills.length > 3" class="skill-tag">
              +{{ rec.project.skills.length - 3 }}
            </span>
          </div>
        </div>

        <!-- Budget & Timeline -->
        <div class="project-meta">
          <div class="meta-item">
            <span class="label">💰 預算：</span>
            <span class="value">${{ rec.project.budget }}</span>
          </div>
          <div class="meta-item">
            <span class="label">⏱️ 時間線：</span>
            <span class="value">{{ rec.project.timeline }}</span>
          </div>
        </div>

        <!-- Employer Info -->
        <div class="employer-info">
          <span class="label">僱主：</span>
          <span class="employer-name">{{ rec.project.employer.username }}</span>
        </div>

        <!-- Action Button -->
        <button 
          @click.stop="viewProject(rec.project)"
          class="view-btn"
        >
          查看詳情 →
        </button>
      </div>
    </div>

    <!-- Pagination -->
    <div v-if="filteredRecommendations.length > pageSize" class="pagination">
      <button 
        @click="previousPage"
        :disabled="currentPage === 1"
        class="pagination-btn"
      >
        ← 上一頁
      </button>
      <span class="page-info">
        第 {{ currentPage }} 頁 / {{ totalPages }}
      </span>
      <button 
        @click="nextPage"
        :disabled="currentPage === totalPages"
        class="pagination-btn"
      >
        下一頁 →
      </button>
    </div>

    <!-- Load More Button -->
    <div v-if="!loading && hasMore" class="load-more">
      <button @click="loadMore" class="load-more-btn">
        加載更多推薦
      </button>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getRecommendedJobs } from '@/api/recommendation'

export default {
  name: 'JobRecommendationsView',
  setup() {
    const router = useRouter()

    // State
    const recommendations = ref([])
    const loading = ref(false)
    const error = ref(null)
    const searchQuery = ref('')
    const sortBy = ref('score')
    const currentPage = ref(1)
    const pageSize = ref(9)
    const limit = ref(10)
    const totalResults = ref(0)
    const hasMore = ref(false)

    // Load recommendations
    const loadRecommendations = async () => {
      loading.value = true
      error.value = null

      try {
        const response = await getRecommendedJobs({
          limit: limit.value,
          offset: (currentPage.value - 1) * pageSize.value
        })
        recommendations.value = response.data || response
        totalResults.value = recommendations.value.length
        hasMore.value = recommendations.value.length >= limit.value
      } catch (err) {
        error.value = '加載推薦失敗：' + (err.response?.data?.detail || err.message)
        console.error('推薦加載錯誤:', err)
      } finally {
        loading.value = false
      }
    }

    // Load more recommendations
    const loadMore = async () => {
      const newLimit = limit.value + 10
      try {
        const response = await getRecommendedJobs({
          limit: newLimit,
          offset: 0
        })
        recommendations.value = response.data || response
        totalResults.value = recommendations.value.length
        hasMore.value = recommendations.value.length >= newLimit
        limit.value = newLimit
      } catch (err) {
        error.value = '加載更多推薦失敗'
      }
    }

    // Filtered and sorted recommendations
    const filteredRecommendations = computed(() => {
      let filtered = recommendations.value.filter(rec => {
        const searchLower = searchQuery.value.toLowerCase()
        return (
          rec.project.title.toLowerCase().includes(searchLower) ||
          rec.project.description.toLowerCase().includes(searchLower)
        )
      })

      // Sort
      filtered.sort((a, b) => {
        if (sortBy.value === 'score') {
          return b.score - a.score
        } else if (sortBy.value === 'budget') {
          return b.project.budget - a.project.budget
        } else if (sortBy.value === 'recent') {
          return new Date(b.project.created_at) - new Date(a.project.created_at)
        }
        return 0
      })

      return filtered
    })

    // Paginated recommendations
    const totalPages = computed(() => 
      Math.ceil(filteredRecommendations.value.length / pageSize.value)
    )

    const paginatedRecommendations = computed(() => {
      const start = (currentPage.value - 1) * pageSize.value
      return filteredRecommendations.value.slice(start, start + pageSize.value)
    })

    // Helper functions
    const getScoreBadgeClass = (score) => {
      if (score >= 80) return 'score-excellent'
      if (score >= 60) return 'score-good'
      if (score >= 40) return 'score-fair'
      return 'score-low'
    }

    const getStatusLabel = (status) => {
      const labels = {
        'open': '開放中',
        'in_progress': '進行中',
        'completed': '已完成',
        'cancelled': '已取消'
      }
      return labels[status] || status
    }

    const truncateText = (text, length) => {
      if (text.length > length) {
        return text.substring(0, length) + '...'
      }
      return text
    }

    const viewProject = (project) => {
      router.push(`/projects/${project.id}`)
    }

    const viewProjectDetails = (project) => {
      // 可以展示詳細模態框或導航
      viewProject(project)
    }

    const nextPage = () => {
      if (currentPage.value < totalPages.value) {
        currentPage.value++
      }
    }

    const previousPage = () => {
      if (currentPage.value > 1) {
        currentPage.value--
      }
    }

    // Lifecycle
    onMounted(() => {
      loadRecommendations()
    })

    return {
      recommendations,
      loading,
      error,
      searchQuery,
      sortBy,
      currentPage,
      pageSize,
      totalPages,
      filteredRecommendations,
      paginatedRecommendations,
      hasMore,
      loadRecommendations,
      loadMore,
      getScoreBadgeClass,
      getStatusLabel,
      truncateText,
      viewProject,
      viewProjectDetails,
      nextPage,
      previousPage
    }
  }
}
</script>

<style scoped>
.job-recommendations-container {
  max-width: 1400px;
  margin: 0 auto;
  padding: 30px 20px;
  min-height: 100vh;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
}

.recommendations-header {
  text-align: center;
  margin-bottom: 40px;
  animation: slideInDown 0.5s ease-out;
}

.recommendations-header h1 {
  font-size: 2.5rem;
  color: #2c3e50;
  margin: 0;
  font-weight: 700;
}

.subtitle {
  font-size: 1.1rem;
  color: #7f8c8d;
  margin: 10px 0 0 0;
}

.filters-section {
  display: flex;
  gap: 15px;
  margin-bottom: 30px;
  flex-wrap: wrap;
}

.search-input,
.sort-select {
  padding: 12px 16px;
  border: 2px solid #e0e0e0;
  border-radius: 8px;
  font-size: 1rem;
  transition: all 0.3s ease;
  background: white;
}

.search-input {
  flex: 1;
  min-width: 250px;
}

.search-input:focus,
.sort-select:focus {
  outline: none;
  border-color: #3498db;
  box-shadow: 0 0 0 3px rgba(52, 152, 219, 0.1);
}

.sort-select {
  min-width: 200px;
  cursor: pointer;
}

.loading-state,
.error-state,
.no-results {
  text-align: center;
  padding: 60px 20px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
}

.spinner {
  width: 40px;
  height: 40px;
  margin: 0 auto 20px;
  border: 4px solid #e0e0e0;
  border-top-color: #3498db;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.error-state p {
  color: #e74c3c;
  font-size: 1.1rem;
  margin-bottom: 20px;
}

.retry-btn {
  padding: 10px 20px;
  background: #3498db;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 1rem;
  transition: background 0.3s;
}

.retry-btn:hover {
  background: #2980b9;
}

.no-results-icon {
  font-size: 3rem;
  margin-bottom: 10px;
}

.no-results p {
  color: #7f8c8d;
  font-size: 1.1rem;
  margin: 5px 0;
}

.hint {
  font-size: 0.95rem !important;
  color: #95a5a6 !important;
}

.recommendations-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(380px, 1fr));
  gap: 24px;
  margin-bottom: 40px;
  animation: fadeIn 0.5s ease-out;
}

.recommendation-card {
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
  transition: all 0.3s ease;
  cursor: pointer;
  position: relative;
  overflow: hidden;
}

.recommendation-card:hover {
  transform: translateY(-8px);
  box-shadow: 0 12px 24px rgba(0, 0, 0, 0.15);
}

.score-badge {
  position: absolute;
  top: 12px;
  right: 12px;
  width: 50px;
  height: 50px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  font-size: 1rem;
  color: white;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
}

.score-excellent {
  background: linear-gradient(135deg, #27ae60 0%, #2ecc71 100%);
}

.score-good {
  background: linear-gradient(135deg, #3498db 0%, #5dade2 100%);
}

.score-fair {
  background: linear-gradient(135deg, #f39c12 0%, #f1c40f 100%);
}

.score-low {
  background: linear-gradient(135deg, #95a5a6 0%, #bdc3c7 100%);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 12px;
  gap: 10px;
}

.project-title {
  font-size: 1.3rem;
  color: #2c3e50;
  margin: 0;
  font-weight: 600;
  flex: 1;
}

.status-badge {
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 0.85rem;
  font-weight: 500;
  white-space: nowrap;
}

.status-badge.open {
  background: #d4edda;
  color: #155724;
}

.status-badge.in_progress {
  background: #cce5ff;
  color: #004085;
}

.status-badge.completed {
  background: #d1ecf1;
  color: #0c5460;
}

.project-description {
  color: #555;
  font-size: 0.95rem;
  line-height: 1.5;
  margin: 12px 0;
}

.matched-skills {
  margin: 15px 0;
  padding: 12px;
  background: #f0f8ff;
  border-left: 3px solid #3498db;
  border-radius: 4px;
}

.matched-skills strong {
  color: #2c3e50;
  display: block;
  margin-bottom: 8px;
}

.required-skills {
  margin: 15px 0;
}

.required-skills strong {
  color: #2c3e50;
  display: block;
  margin-bottom: 8px;
  font-size: 0.95rem;
}

.skill-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 8px;
}

.skill-tag {
  display: inline-block;
  padding: 6px 12px;
  background: #ecf0f1;
  color: #2c3e50;
  border-radius: 16px;
  font-size: 0.85rem;
  font-weight: 500;
  transition: all 0.3s;
}

.skill-tag.matched {
  background: #d4edda;
  color: #155724;
  border: 1px solid #c3e6cb;
}

.skill-tag:hover {
  background: #d5dbdb;
}

.project-meta {
  display: flex;
  gap: 20px;
  margin: 15px 0;
  padding: 12px;
  background: #f9f9f9;
  border-radius: 6px;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 0.9rem;
}

.meta-item .label {
  color: #7f8c8d;
  font-weight: 500;
}

.meta-item .value {
  color: #2c3e50;
  font-weight: 600;
}

.employer-info {
  margin: 12px 0;
  font-size: 0.9rem;
  color: #555;
}

.employer-info .label {
  color: #7f8c8d;
  margin-right: 5px;
}

.employer-name {
  color: #2980b9;
  font-weight: 500;
  cursor: pointer;
  text-decoration: none;
}

.employer-name:hover {
  text-decoration: underline;
}

.view-btn {
  width: 100%;
  padding: 12px;
  margin-top: 15px;
  background: linear-gradient(135deg, #3498db 0%, #2980b9 100%);
  color: white;
  border: none;
  border-radius: 6px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.view-btn:hover {
  transform: scale(1.02);
  box-shadow: 0 4px 12px rgba(52, 152, 219, 0.4);
}

.view-btn:active {
  transform: scale(0.98);
}

.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 20px;
  margin: 40px 0;
  padding: 20px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.pagination-btn {
  padding: 10px 20px;
  background: #3498db;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 0.95rem;
  transition: all 0.3s;
}

.pagination-btn:hover:not(:disabled) {
  background: #2980b9;
  transform: scale(1.05);
}

.pagination-btn:disabled {
  background: #bdc3c7;
  cursor: not-allowed;
  opacity: 0.6;
}

.page-info {
  color: #2c3e50;
  font-weight: 600;
  min-width: 150px;
  text-align: center;
}

.load-more {
  text-align: center;
  margin: 30px 0;
}

.load-more-btn {
  padding: 12px 30px;
  background: #27ae60;
  color: white;
  border: none;
  border-radius: 6px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.load-more-btn:hover {
  background: #229954;
  transform: scale(1.05);
}

@keyframes slideInDown {
  from {
    opacity: 0;
    transform: translateY(-20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

@media (max-width: 768px) {
  .recommendations-grid {
    grid-template-columns: 1fr;
  }

  .recommendations-header h1 {
    font-size: 2rem;
  }

  .filters-section {
    flex-direction: column;
  }

  .search-input,
  .sort-select {
    width: 100%;
  }

  .project-meta {
    flex-direction: column;
    gap: 10px;
  }
}
</style>
