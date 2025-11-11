<template>
  <div class="freelancer-recommendations-container">
    <!-- Header -->
    <div class="recommendations-header">
      <h1>👥 推薦的自由工作者</h1>
      <p class="subtitle">根據您的項目需求推薦的合適人才</p>
    </div>

    <!-- Filters -->
    <div class="filters-section">
      <input 
        v-model="searchQuery"
        type="text" 
        placeholder="搜索自由工作者..." 
        class="search-input"
      />
      <select v-model="projectFilter" class="filter-select">
        <option value="">所有項目</option>
        <option 
          v-for="project in userProjects" 
          :key="project.id"
          :value="project.id"
        >
          {{ project.title }}
        </option>
      </select>
      <select v-model="sortBy" class="sort-select">
        <option value="score">推薦評分(高到低)</option>
        <option value="skills">技能匹配(多到少)</option>
        <option value="name">名稱(A-Z)</option>
      </select>
    </div>

    <!-- Loading State -->
    <div v-if="loading" class="loading-state">
      <div class="spinner"></div>
      <p>正在加載推薦自由工作者...</p>
    </div>

    <!-- Error State -->
    <div v-else-if="error" class="error-state">
      <p>❌ {{ error }}</p>
      <button @click="loadRecommendations" class="retry-btn">重試</button>
    </div>

    <!-- No Results -->
    <div v-else-if="filteredRecommendations.length === 0" class="no-results">
      <div class="no-results-icon">👤</div>
      <p>暫無推薦的自由工作者</p>
      <p class="hint">請確保您的項目中有技能要求</p>
    </div>

    <!-- Recommendations List -->
    <div v-else class="recommendations-grid">
      <div 
        v-for="(rec, index) in paginatedRecommendations" 
        :key="index"
        class="recommendation-card"
      >
        <!-- Score Badge -->
        <div class="score-badge" :class="getScoreBadgeClass(rec.score)">
          {{ Math.round(rec.score) }}%
        </div>

        <!-- Freelancer Header -->
        <div class="freelancer-header">
          <div class="avatar">
            {{ rec.freelancer.username.charAt(0).toUpperCase() }}
          </div>
          <div class="name-section">
            <h3 class="freelancer-name">{{ rec.freelancer.username }}</h3>
            <p class="email">{{ rec.freelancer.email }}</p>
          </div>
        </div>

        <!-- Bio -->
        <p v-if="rec.freelancer.profile?.bio" class="freelancer-bio">
          {{ truncateText(rec.freelancer.profile.bio, 120) }}
        </p>

        <!-- Matched Skills -->
        <div v-if="rec.matched_skills.length > 0" class="matched-skills">
          <strong>✓ 匹配的技能：</strong>
          <div class="skill-tags">
            <span 
              v-for="skill in rec.matched_skills.slice(0, 4)" 
              :key="skill"
              class="skill-tag matched"
            >
              {{ skill }}
            </span>
            <span v-if="rec.matched_skills.length > 4" class="skill-tag">
              +{{ rec.matched_skills.length - 4 }}
            </span>
          </div>
        </div>

        <!-- All Skills -->
        <div v-if="rec.freelancer.profile?.skills" class="all-skills">
          <strong>所有技能：</strong>
          <div class="skill-tags">
            <span 
              v-for="skill in rec.freelancer.profile.skills.slice(0, 5)" 
              :key="skill"
              class="skill-tag"
              :class="{ 'matched': rec.matched_skills.includes(skill) }"
            >
              {{ skill }}
            </span>
            <span v-if="rec.freelancer.profile.skills.length > 5" class="skill-tag">
              +{{ rec.freelancer.profile.skills.length - 5 }}
            </span>
          </div>
        </div>

        <!-- Actions -->
        <div class="action-buttons">
          <button 
            @click="viewProfile(rec.freelancer)"
            class="view-profile-btn"
          >
            查看檔案
          </button>
          <button 
            @click="inviteToProject(rec.freelancer)"
            class="invite-btn"
          >
            邀請
          </button>
        </div>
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

    <!-- Invite Modal -->
    <div v-if="showInviteModal" class="modal-overlay" @click="closeInviteModal">
      <div class="modal-content" @click.stop>
        <h2>邀請 {{ selectedFreelancer?.username }} 到項目</h2>
        <select v-model="selectedProjectForInvite" class="invite-select">
          <option value="">選擇一個項目...</option>
          <option 
            v-for="project in userProjects" 
            :key="project.id"
            :value="project.id"
          >
            {{ project.title }}
          </option>
        </select>
        <textarea 
          v-model="inviteMessage"
          placeholder="邀請消息（可選）..."
          class="invite-message"
          rows="4"
        ></textarea>
        <div class="modal-actions">
          <button @click="closeInviteModal" class="cancel-btn">取消</button>
          <button 
            @click="sendInvite"
            :disabled="!selectedProjectForInvite"
            class="send-invite-btn"
          >
            發送邀請
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getRecommendedFreelancers, getMyProjects } from '@/api/recommendation'

export default {
  name: 'FreelancerRecommendationsView',
  setup() {
    const router = useRouter()

    // State
    const recommendations = ref([])
    const userProjects = ref([])
    const loading = ref(false)
    const error = ref(null)
    const searchQuery = ref('')
    const projectFilter = ref('')
    const sortBy = ref('score')
    const currentPage = ref(1)
    const pageSize = ref(9)
    const limit = ref(10)
    const totalResults = ref(0)
    const hasMore = ref(false)
    const showInviteModal = ref(false)
    const selectedFreelancer = ref(null)
    const selectedProjectForInvite = ref('')
    const inviteMessage = ref('')

    // Load recommendations
    const loadRecommendations = async () => {
      loading.value = true
      error.value = null

      try {
        const response = await getRecommendedFreelancers({
          project_id: projectFilter.value || null,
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

    // Load user's projects
    const loadUserProjects = async () => {
      try {
        const response = await getMyProjects()
        userProjects.value = response.data || response
      } catch (err) {
        console.error('加載項目失敗:', err)
      }
    }

    // Load more recommendations
    const loadMore = async () => {
      const newLimit = limit.value + 10
      try {
        const response = await getRecommendedFreelancers({
          project_id: projectFilter.value || null,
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
          rec.freelancer.username.toLowerCase().includes(searchLower) ||
          rec.freelancer.email.toLowerCase().includes(searchLower) ||
          (rec.freelancer.profile?.bio?.toLowerCase().includes(searchLower) || false)
        )
      })

      // Sort
      filtered.sort((a, b) => {
        if (sortBy.value === 'score') {
          return b.score - a.score
        } else if (sortBy.value === 'skills') {
          return b.matched_skills.length - a.matched_skills.length
        } else if (sortBy.value === 'name') {
          return a.freelancer.username.localeCompare(b.freelancer.username)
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

    const truncateText = (text, length) => {
      if (text.length > length) {
        return text.substring(0, length) + '...'
      }
      return text
    }

    const viewProfile = (freelancer) => {
      router.push(`/profile/${freelancer.id}`)
    }

    const inviteToProject = (freelancer) => {
      selectedFreelancer.value = freelancer
      selectedProjectForInvite.value = projectFilter.value
      inviteMessage.value = ''
      showInviteModal.value = true
    }

    const closeInviteModal = () => {
      showInviteModal.value = false
      selectedFreelancer.value = null
      selectedProjectForInvite.value = ''
      inviteMessage.value = ''
    }

    const sendInvite = async () => {
      // TODO: 實現發送邀請的 API 調用
      console.log('Sending invite to:', selectedFreelancer.value.username, 'for project:', selectedProjectForInvite.value)
      closeInviteModal()
      // Show success message
      alert('邀請已發送！')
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
      loadUserProjects()
      loadRecommendations()
    })

    return {
      recommendations,
      userProjects,
      loading,
      error,
      searchQuery,
      projectFilter,
      sortBy,
      currentPage,
      pageSize,
      totalPages,
      filteredRecommendations,
      paginatedRecommendations,
      hasMore,
      showInviteModal,
      selectedFreelancer,
      selectedProjectForInvite,
      inviteMessage,
      loadRecommendations,
      loadMore,
      loadUserProjects,
      getScoreBadgeClass,
      truncateText,
      viewProfile,
      inviteToProject,
      closeInviteModal,
      sendInvite,
      nextPage,
      previousPage
    }
  }
}
</script>

<style scoped>
.freelancer-recommendations-container {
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
.filter-select,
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

.filter-select,
.sort-select {
  min-width: 180px;
  cursor: pointer;
}

.search-input:focus,
.filter-select:focus,
.sort-select:focus {
  outline: none;
  border-color: #3498db;
  box-shadow: 0 0 0 3px rgba(52, 152, 219, 0.1);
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
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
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

.freelancer-header {
  display: flex;
  gap: 15px;
  margin-bottom: 15px;
}

.avatar {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.5rem;
  font-weight: 700;
  flex-shrink: 0;
}

.name-section {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.freelancer-name {
  font-size: 1.2rem;
  color: #2c3e50;
  margin: 0;
  font-weight: 600;
}

.email {
  font-size: 0.9rem;
  color: #7f8c8d;
  margin: 4px 0 0 0;
}

.freelancer-bio {
  color: #555;
  font-size: 0.95rem;
  line-height: 1.5;
  margin: 12px 0;
  font-style: italic;
  color: #666;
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
  font-size: 0.9rem;
}

.all-skills {
  margin: 15px 0;
}

.all-skills strong {
  color: #2c3e50;
  display: block;
  margin-bottom: 8px;
  font-size: 0.9rem;
}

.skill-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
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

.action-buttons {
  display: flex;
  gap: 10px;
  margin-top: 20px;
}

.view-profile-btn,
.invite-btn {
  flex: 1;
  padding: 10px;
  border: none;
  border-radius: 6px;
  font-size: 0.95rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.view-profile-btn {
  background: #ecf0f1;
  color: #2c3e50;
  border: 2px solid #bdc3c7;
}

.view-profile-btn:hover {
  background: #bdc3c7;
  transform: scale(1.02);
}

.invite-btn {
  background: linear-gradient(135deg, #27ae60 0%, #2ecc71 100%);
  color: white;
}

.invite-btn:hover {
  transform: scale(1.02);
  box-shadow: 0 4px 12px rgba(39, 174, 96, 0.4);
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
  border-radius: 12px;
  padding: 30px;
  max-width: 500px;
  width: 90%;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.3);
  animation: slideUp 0.3s ease-out;
}

.modal-content h2 {
  color: #2c3e50;
  margin-top: 0;
  margin-bottom: 20px;
  font-size: 1.3rem;
}

.invite-select,
.invite-message {
  width: 100%;
  padding: 12px;
  margin-bottom: 15px;
  border: 2px solid #e0e0e0;
  border-radius: 6px;
  font-size: 1rem;
  font-family: inherit;
  transition: border-color 0.3s;
}

.invite-select:focus,
.invite-message:focus {
  outline: none;
  border-color: #3498db;
}

.modal-actions {
  display: flex;
  gap: 10px;
  justify-content: flex-end;
}

.cancel-btn,
.send-invite-btn {
  padding: 10px 20px;
  border: none;
  border-radius: 6px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.cancel-btn {
  background: #ecf0f1;
  color: #2c3e50;
}

.cancel-btn:hover {
  background: #bdc3c7;
}

.send-invite-btn {
  background: #27ae60;
  color: white;
}

.send-invite-btn:hover:not(:disabled) {
  background: #229954;
}

.send-invite-btn:disabled {
  background: #bdc3c7;
  cursor: not-allowed;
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

@keyframes slideUp {
  from {
    opacity: 0;
    transform: translateY(20px);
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
  .filter-select,
  .sort-select {
    width: 100%;
  }

  .freelancer-header {
    flex-direction: column;
    align-items: center;
    text-align: center;
  }

  .action-buttons {
    flex-direction: column;
  }
}
</style>
