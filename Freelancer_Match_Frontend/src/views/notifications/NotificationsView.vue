<template>
  <div class="notifications-container">
    <div class="page-header">
      <h1>通知中心</h1>
      <div class="header-actions">
        <button v-if="unreadCount > 0" @click="markAllAsRead" class="btn-mark-all-read">
          <i class="fas fa-check-double"></i> 全部標記為已讀
        </button>
      </div>
    </div>

    <div class="filters">
      <div class="filter-group">
        <label>篩選類型:</label>
        <select v-model="selectedType" class="filter-select">
          <option value="">全部</option>
          <option value="new_message">新消息</option>
          <option value="proposal_updated">提案更新</option>
          <option value="contract_status_changed">合約狀態變更</option>
          <option value="deliverable_submitted">交付物提交</option>
          <option value="deliverable_accepted">交付物已接受</option>
        </select>
      </div>
      <div class="filter-group">
        <label>
          <input type="checkbox" v-model="showUnreadOnly" />
          只顯示未讀
        </label>
      </div>
    </div>

    <div v-if="loading" class="loading">
      <i class="fas fa-spinner fa-spin"></i> 加載中...
    </div>

    <div v-else>
      <div v-if="filteredNotifications.length === 0" class="no-notifications">
        <i class="fas fa-check-circle"></i>
        <p>沒有通知</p>
      </div>

      <div v-else class="notifications-list">
        <div v-for="notification in filteredNotifications" :key="notification.id" class="notification-card" :class="{ 'unread': !notification.is_read }" @click="handleNotificationClick(notification)">
          <div class="notification-icon" :class="getIconClass(notification.notification_type)">
            <i :class="getIcon(notification.notification_type)"></i>
          </div>

          <div class="notification-main">
            <div class="notification-header">
              <h3 class="notification-title">{{ notification.title }}</h3>
              <span v-if="!notification.is_read" class="unread-badge">未讀</span>
            </div>
            <p class="notification-content">{{ notification.content }}</p>
            <div class="notification-meta">
              <span class="notification-time">{{ formatTime(notification.created_at) }}</span>
              <span class="notification-type">{{ getTypeLabel(notification.notification_type) }}</span>
            </div>
          </div>

          <div class="notification-actions">
            <button @click.stop="deleteNotification(notification.id)" class="btn-delete" title="刪除">
              <i class="fas fa-trash"></i>
            </button>
          </div>
        </div>
      </div>

      <div v-if="filteredNotifications.length < total" class="load-more">
        <button @click="loadMore" class="btn-load-more" :disabled="loading">
          加載更多
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import {
  getNotifications,
  markAllNotificationsRead,
  deleteNotification,
  markNotificationRead
} from '@/api/message';

const router = useRouter();

const notifications = ref([]);
const unreadCount = ref(0);
const total = ref(0);
const loading = ref(false);
const skip = ref(0);
const limit = ref(20);
const selectedType = ref('');
const showUnreadOnly = ref(false);

const filteredNotifications = computed(() => {
  let result = notifications.value;

  if (selectedType.value) {
    result = result.filter(n => n.notification_type === selectedType.value);
  }

  if (showUnreadOnly.value) {
    result = result.filter(n => !n.is_read);
  }

  return result;
});

onMounted(() => {
  loadNotifications();
});

const loadNotifications = async () => {
  try {
    loading.value = true;
    const response = await getNotifications(skip.value, limit.value, false);
    if (skip.value === 0) {
      notifications.value = response.data.notifications;
    }
    total.value = response.data.total;
    unreadCount.value = response.data.unread_count;
  } catch (error) {
    console.error('Error loading notifications:', error);
  } finally {
    loading.value = false;
  }
};

const loadMore = async () => {
  try {
    loading.value = true;
    skip.value += limit.value;
    const response = await getNotifications(skip.value, limit.value, false);
    notifications.value.push(...response.data.notifications);
    total.value = response.data.total;
  } catch (error) {
    console.error('Error loading more notifications:', error);
  } finally {
    loading.value = false;
  }
};

const markAllAsRead = async () => {
  try {
    await markAllNotificationsRead();
    notifications.value.forEach(n => n.is_read = true);
    unreadCount.value = 0;
  } catch (error) {
    console.error('Error marking all as read:', error);
  }
};

const deleteNotification = async (notificationId) => {
  try {
    await deleteNotification(notificationId);
    const index = notifications.value.findIndex(n => n.id === notificationId);
    if (index > -1) {
      notifications.value.splice(index, 1);
      total.value--;
    }
  } catch (error) {
    console.error('Error deleting notification:', error);
  }
};

const handleNotificationClick = async (notification) => {
  try {
    if (!notification.is_read) {
      await markNotificationRead(notification.id);
      notification.is_read = true;
      unreadCount.value--;
    }

    if (notification.link_url) {
      router.push(notification.link_url);
    }
  } catch (error) {
    console.error('Error handling notification click:', error);
  }
};

const formatTime = (timestamp) => {
  const date = new Date(timestamp);
  const now = new Date();
  const diffMs = now - date;
  const diffMins = Math.floor(diffMs / 60000);

  if (diffMins < 1) return '剛剛';
  if (diffMins < 60) return `${diffMins} 分鐘前`;

  const diffHours = Math.floor(diffMins / 60);
  if (diffHours < 24) return `${diffHours} 小時前`;

  const diffDays = Math.floor(diffHours / 24);
  if (diffDays <= 7) return `${diffDays} 天前`;

  return date.toLocaleDateString('zh-TW');
};

const getIcon = (type) => {
  const icons = {
    'new_message': 'fas fa-comment',
    'proposal_updated': 'fas fa-file-alt',
    'contract_status_changed': 'fas fa-file-contract',
    'deliverable_submitted': 'fas fa-box',
    'deliverable_accepted': 'fas fa-check-circle',
    'deliverable_rejected': 'fas fa-times-circle'
  };
  return icons[type] || 'fas fa-bell';
};

const getIconClass = (type) => {
  const classes = {
    'new_message': 'icon-message',
    'proposal_updated': 'icon-proposal',
    'contract_status_changed': 'icon-contract',
    'deliverable_submitted': 'icon-deliverable',
    'deliverable_accepted': 'icon-success',
    'deliverable_rejected': 'icon-error'
  };
  return classes[type] || 'icon-default';
};

const getTypeLabel = (type) => {
  const labels = {
    'new_message': '新消息',
    'proposal_updated': '提案更新',
    'contract_status_changed': '合約變更',
    'deliverable_submitted': '交付物提交',
    'deliverable_accepted': '交付物已接受',
    'deliverable_rejected': '交付物被拒'
  };
  return labels[type] || '通知';
};
</script>

<style scoped>
.notifications-container {
  max-width: 900px;
  margin: 0 auto;
  padding: 2rem;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
}

.page-header h1 {
  margin: 0;
  font-size: 2rem;
}

.btn-mark-all-read {
  background: #007bff;
  color: white;
  border: none;
  padding: 0.75rem 1.5rem;
  border-radius: 0.25rem;
  cursor: pointer;
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.btn-mark-all-read:hover {
  background: #0056b3;
}

.filters {
  display: flex;
  gap: 1.5rem;
  margin-bottom: 2rem;
  padding: 1rem;
  background: white;
  border-radius: 0.5rem;
  box-shadow: 0 2px 4px rgba(0,0,0,0.05);
}

.filter-group {
  display: flex;
  align-items: center;
  gap: 0.75rem;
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
}

.filter-select:focus {
  outline: none;
  border-color: #007bff;
  box-shadow: 0 0 0 3px rgba(0,123,255,0.1);
}

.filter-group input[type="checkbox"] {
  width: 18px;
  height: 18px;
  cursor: pointer;
}

.loading {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 300px;
  color: #666;
  font-size: 1.1rem;
}

.loading i {
  margin-right: 0.5rem;
}

.no-notifications {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 300px;
  color: #999;
}

.no-notifications i {
  font-size: 3rem;
  margin-bottom: 1rem;
  opacity: 0.5;
}

.notifications-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.notification-card {
  display: flex;
  gap: 1rem;
  padding: 1.5rem;
  background: white;
  border-radius: 0.5rem;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
  cursor: pointer;
  transition: all 0.3s ease;
  border-left: 4px solid transparent;
}

.notification-card:hover {
  box-shadow: 0 4px 8px rgba(0,0,0,0.15);
  transform: translateX(4px);
}

.notification-card.unread {
  background: #f0f7ff;
  border-left-color: #007bff;
}

.notification-icon {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  font-size: 1.25rem;
}

.icon-message {
  background: #e3f2fd;
  color: #1976d2;
}

.icon-proposal {
  background: #f3e5f5;
  color: #7b1fa2;
}

.icon-contract {
  background: #e0f2f1;
  color: #00796b;
}

.icon-deliverable {
  background: #fff3e0;
  color: #f57c00;
}

.icon-success {
  background: #e8f5e9;
  color: #388e3c;
}

.icon-error {
  background: #ffebee;
  color: #c62828;
}

.icon-default {
  background: #f5f5f5;
  color: #666;
}

.notification-main {
  flex: 1;
  min-width: 0;
}

.notification-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 0.5rem;
}

.notification-title {
  margin: 0;
  font-size: 1rem;
  font-weight: 600;
  color: #333;
}

.unread-badge {
  background: #ff6b6b;
  color: white;
  padding: 0.25rem 0.75rem;
  border-radius: 1rem;
  font-size: 0.75rem;
  font-weight: bold;
  white-space: nowrap;
}

.notification-content {
  margin: 0.5rem 0;
  font-size: 0.95rem;
  color: #666;
  line-height: 1.4;
}

.notification-meta {
  display: flex;
  gap: 1rem;
  font-size: 0.85rem;
  color: #999;
}

.notification-time {
  display: flex;
  align-items: center;
}

.notification-type {
  background: #f5f5f5;
  padding: 0.25rem 0.75rem;
  border-radius: 0.25rem;
  color: #666;
}

.notification-actions {
  display: flex;
  gap: 0.5rem;
  margin-left: auto;
}

.btn-delete {
  background: none;
  border: none;
  color: #999;
  cursor: pointer;
  font-size: 1rem;
  padding: 0.5rem;
  transition: color 0.3s ease;
}

.btn-delete:hover {
  color: #dc3545;
}

.load-more {
  display: flex;
  justify-content: center;
  margin-top: 2rem;
}

.btn-load-more {
  background: #f5f5f5;
  border: 1px solid #ddd;
  color: #007bff;
  padding: 0.75rem 2rem;
  border-radius: 0.25rem;
  cursor: pointer;
  font-weight: 600;
  transition: all 0.3s ease;
}

.btn-load-more:hover:not(:disabled) {
  background: #e0e0e0;
  border-color: #007bff;
}

.btn-load-more:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
</style>
