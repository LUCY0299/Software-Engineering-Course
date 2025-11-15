<template>
  <div class="chat-rooms-container">
    <div class="page-header">
      <h1>我的對話</h1>
      <p class="subtitle">管理您的項目和合約對話</p>
    </div>

    <div v-if="loading" class="loading">
      <i class="fas fa-spinner fa-spin"></i> 加載中...
    </div>

    <div v-else>
      <div v-if="chatRooms.length === 0" class="no-rooms">
        <i class="fas fa-comments"></i>
        <p>還沒有對話</p>
        <small>當您開始項目或合約時，對話將出現在這裡</small>
      </div>

      <div v-else class="rooms-list">
        <div v-for="room in chatRooms" :key="room.id" class="room-card" @click="openRoom(room)">
          <div class="room-header">
            <h3 class="room-name">{{ room.name }}</h3>
            <span class="participants-badge">
              <i class="fas fa-users"></i> {{ room.participants_count }}
            </span>
          </div>
          
          <p v-if="room.description" class="room-description">{{ room.description }}</p>
          
          <div class="room-meta">
            <span class="room-type" :class="room.project_id ? 'project' : 'contract'">
              <i :class="room.project_id ? 'fas fa-folder' : 'fas fa-file-contract'"></i>
              {{ room.project_id ? '項目' : '合約' }}
            </span>
            <span class="created-time">
              {{ formatDate(room.created_at) }}
            </span>
          </div>

          <div class="room-action">
            <button class="btn-open">
              <i class="fas fa-comment"></i> 打開對話
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { getMyChatRooms } from '@/api/message';

const router = useRouter();
const chatRooms = ref([]);
const loading = ref(false);

onMounted(async () => {
  try {
    loading.value = true;
    const response = await getMyChatRooms(0, 50);
    console.log('Chat rooms loaded:', response);
    chatRooms.value = response.data || response;
  } catch (error) {
    console.error('Error loading chat rooms:', error);
    alert('加載對話列表失敗: ' + (error.response?.data?.detail || error.message));
  } finally {
    loading.value = false;
  }
});

const openRoom = (room) => {
  const query = {
    type: room.project_id ? 'project' : 'contract',
    projectId: room.project_id,
    contractId: room.contract_id
  };
  router.push({
    name: 'ChatRoom',
    params: { roomId: room.id },
    query
  });
};

const formatDate = (timestamp) => {
  const date = new Date(timestamp);
  const now = new Date();
  const diffMs = now - date;
  const diffDays = Math.floor(diffMs / (1000 * 60 * 60 * 24));

  if (diffDays === 0) {
    const diffHours = Math.floor(diffMs / (1000 * 60 * 60));
    if (diffHours === 0) {
      const diffMins = Math.floor(diffMs / (1000 * 60));
      return diffMins === 0 ? '剛剛' : `${diffMins} 分鐘前`;
    }
    return `${diffHours} 小時前`;
  }

  if (diffDays === 1) return '昨天';
  if (diffDays <= 7) return `${diffDays} 天前`;

  return date.toLocaleDateString('zh-TW');
};
</script>

<style scoped>
.chat-rooms-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 2rem;
}

.page-header {
  margin-bottom: 2rem;
}

.page-header h1 {
  margin: 0 0 0.5rem 0;
  font-size: 2rem;
}

.subtitle {
  margin: 0;
  color: #666;
  font-size: 0.95rem;
}

.loading {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 400px;
  color: #666;
  font-size: 1.1rem;
}

.loading i {
  margin-right: 0.5rem;
}

.no-rooms {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 400px;
  color: #999;
}

.no-rooms i {
  font-size: 3rem;
  margin-bottom: 1rem;
  opacity: 0.5;
}

.no-rooms p {
  font-size: 1.2rem;
  margin: 0.5rem 0;
}

.no-rooms small {
  color: #bbb;
}

.rooms-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 1.5rem;
}

.room-card {
  background: white;
  border-radius: 0.5rem;
  padding: 1.5rem;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  cursor: pointer;
  transition: all 0.3s ease;
  border-left: 4px solid #007bff;
}

.room-card:hover {
  box-shadow: 0 4px 12px rgba(0,0,0,0.15);
  transform: translateY(-2px);
}

.room-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 0.5rem;
}

.room-name {
  margin: 0;
  font-size: 1.1rem;
  color: #333;
}

.participants-badge {
  background: #e7f3ff;
  color: #007bff;
  padding: 0.25rem 0.75rem;
  border-radius: 1rem;
  font-size: 0.85rem;
  white-space: nowrap;
}

.room-description {
  margin: 0.5rem 0;
  color: #666;
  font-size: 0.9rem;
}

.room-meta {
  display: flex;
  gap: 1rem;
  margin: 1rem 0;
  font-size: 0.85rem;
}

.room-type {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.25rem 0.75rem;
  border-radius: 0.25rem;
  color: white;
}

.room-type.project {
  background: #28a745;
}

.room-type.contract {
  background: #ffc107;
  color: #333;
}

.created-time {
  color: #999;
}

.room-action {
  margin-top: 1rem;
  padding-top: 1rem;
  border-top: 1px solid #f0f0f0;
}

.btn-open {
  width: 100%;
  background: #007bff;
  color: white;
  border: none;
  padding: 0.75rem;
  border-radius: 0.25rem;
  cursor: pointer;
  font-weight: 600;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  transition: background 0.3s ease;
}

.btn-open:hover {
  background: #0056b3;
}
</style>
