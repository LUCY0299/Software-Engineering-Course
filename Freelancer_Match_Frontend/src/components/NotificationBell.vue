<template>
  <div class="notification-bell-container">
    <!-- Notification Bell Icon -->
    <div class="notification-bell" @click="togglePanel" :class="{ 'has-unread': unreadCount > 0 }">
      <i class="fas fa-bell"></i>
      <span v-if="unreadCount > 0" class="notification-badge">{{ unreadCount > 99 ? '99+' : unreadCount }}</span>
    </div>

    <!-- Notification Panel -->
    <transition name="slide">
      <div v-if="showPanel" class="notification-panel">
        <div class="notification-header">
          <h3>通知</h3>
          <div class="notification-actions">
            <button v-if="unreadCount > 0" @click="markAllAsRead" class="btn-small" title="全部標記為已讀">
              <i class="fas fa-check-double"></i>
            </button>
            <button @click="togglePanel" class="btn-close">
              <i class="fas fa-times"></i>
            </button>
          </div>
        </div>

        <div class="notification-list">
          <div v-if="notifications.length === 0" class="no-notifications">
            <i class="fas fa-check-circle"></i>
            <p>沒有通知</p>
          </div>

          <div v-for="notification in notifications" :key="notification.id" class="notification-item" :class="{ 'unread': !notification.is_read }">
            <div class="notification-icon" :class="getIconClass(notification.notification_type)">
              <i :class="getIcon(notification.notification_type)"></i>
            </div>

            <div class="notification-content">
              <h4 class="notification-title">{{ notification.title }}</h4>
              <p class="notification-message">{{ notification.content }}</p>
              <small class="notification-time">{{ formatTime(notification.created_at) }}</small>
            </div>

            <div class="notification-menu">
              <button @click="handleNotificationClick(notification)" class="btn-action" title="查看">
                <i class="fas fa-arrow-right"></i>
              </button>
              <button @click="handleDeleteNotification(notification.id)" class="btn-delete" title="刪除">
                <i class="fas fa-trash"></i>
              </button>
            </div>
          </div>
        </div>

        <div v-if="notifications.length < total" class="load-more">
          <button @click="loadMore" class="btn-load-more">加載更多</button>
        </div>
      </div>
    </transition>

    <!-- Click outside to close -->
    <div v-if="showPanel" class="notification-overlay" @click="togglePanel"></div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue';
import { useRouter } from 'vue-router';
//import { useAuthStore } from '@/store/auth';
import { useAuthStore } from '@/store/authStore';

import {
  getNotifications,
  markAllNotificationsRead,
  deleteNotification,
  markNotificationRead
} from '@/api/message';

const router = useRouter();
const authStore = useAuthStore();

const notifications = ref([]);
const unreadCount = ref(0);
const total = ref(0);
const showPanel = ref(false);
const skip = ref(0);
const limit = ref(20);
const pollInterval = ref(null);

onMounted(() => {
  // Load initial notifications
  loadNotifications();

  // Poll for new notifications every 30 seconds
  pollInterval.value = setInterval(loadNotifications, 30000);

  // Close panel when clicking outside
  document.addEventListener('click', handleClickOutside);
});

onUnmounted(() => {
  if (pollInterval.value) {
    clearInterval(pollInterval.value);
  }
  document.removeEventListener('click', handleClickOutside);
});

const loadNotifications = async () => {
  try {
    const response = await getNotifications(skip.value, limit.value, false);
    if (skip.value === 0) {
      notifications.value = response.data.notifications;
    }
    total.value = response.data.total;
    unreadCount.value = response.data.unread_count;
  } catch (error) {
    console.error('Error loading notifications:', error);
  }
};

const loadMore = async () => {
  try {
    skip.value += limit.value;
    const response = await getNotifications(skip.value, limit.value, false);
    notifications.value.push(...response.data.notifications);
    total.value = response.data.total;
  } catch (error) {
    console.error('Error loading more notifications:', error);
  }
};

const togglePanel = () => {
  showPanel.value = !showPanel.value;
  if (showPanel.value) {
    skip.value = 0;
    loadNotifications();
  }
};

const handleClickOutside = (event) => {
  const container = document.querySelector('.notification-bell-container');
  if (container && !container.contains(event.target)) {
    showPanel.value = false;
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

const handleDeleteNotification = async (notificationId) => {
  try {
    await deleteNotification(notificationId);
    const index = notifications.value.findIndex(n => n.id === notificationId);
    if (index > -1) {
      notifications.value.splice(index, 1);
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
      showPanel.value = false;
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
    'proposal_accepted': 'fas fa-check-circle',
    'proposal_rejected': 'fas fa-times-circle',
    'contract_created': 'fas fa-file-contract',
    'contract_status_changed': 'fas fa-exchange-alt',
    'deliverable_submitted': 'fas fa-box',
    'deliverable_accepted': 'fas fa-check',
    'deliverable_rejected': 'fas fa-exclamation'
  };
  return icons[type] || 'fas fa-bell';
};

const getIconClass = (type) => {
  const classes = {
    'new_message': 'icon-message',
    'proposal_accepted': 'icon-success',
    'proposal_rejected': 'icon-error',
    'contract_created': 'icon-info',
    'contract_status_changed': 'icon-info',
    'deliverable_submitted': 'icon-info',
    'deliverable_accepted': 'icon-success',
    'deliverable_rejected': 'icon-warning'
  };
  return classes[type] || 'icon-default';
};
</script>

<style scoped>
.notification-bell-container {
  position: relative;
  display: inline-block;
}

.notification-bell {
  position: relative;
  cursor: pointer;
  font-size: 1.5rem;
  color: #333;
  transition: color 0.3s ease;
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.notification-bell:hover {
  color: #007bff;
}

.notification-bell.has-unread {
  color: #ff6b6b;
}

.notification-badge {
  position: absolute;
  top: -5px;
  right: -5px;
  background: #ff6b6b;
  color: white;
  border-radius: 50%;
  width: 24px;
  height: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.75rem;
  font-weight: bold;
}

.notification-panel {
  position: absolute;
  top: 100%;
  right: 0;
  margin-top: 0.5rem;
  width: 400px;
  max-height: 600px;
  background: white;
  border-radius: 0.5rem;
  box-shadow: 0 4px 20px rgba(0,0,0,0.15);
  display: flex;
  flex-direction: column;
  z-index: 1000;
}

.notification-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1rem;
  border-bottom: 1px solid #eee;
}

.notification-header h3 {
  margin: 0;
  font-size: 1.1rem;
}

.notification-actions {
  display: flex;
  gap: 0.5rem;
}

.btn-small {
  background: none;
  border: none;
  color: #666;
  cursor: pointer;
  font-size: 0.9rem;
  padding: 0.25rem;
  transition: color 0.3s ease;
}

.btn-small:hover {
  color: #007bff;
}

.btn-close {
  background: none;
  border: none;
  color: #999;
  cursor: pointer;
  font-size: 1.2rem;
  padding: 0;
}

.btn-close:hover {
  color: #333;
}

.notification-list {
  flex: 1;
  overflow-y: auto;
  max-height: 450px;
}

.no-notifications {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 200px;
  color: #999;
}

.no-notifications i {
  font-size: 2rem;
  margin-bottom: 0.5rem;
}

.notification-item {
  display: flex;
  gap: 0.75rem;
  padding: 1rem;
  border-bottom: 1px solid #f5f5f5;
  transition: background 0.3s ease;
  cursor: pointer;
}

.notification-item:hover {
  background: #f9f9f9;
}

.notification-item.unread {
  background: #f0f7ff;
  border-left: 3px solid #007bff;
}

.notification-icon {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  font-size: 1rem;
}

.icon-message {
  background: #e3f2fd;
  color: #1976d2;
}

.icon-success {
  background: #e8f5e9;
  color: #388e3c;
}

.icon-error {
  background: #ffebee;
  color: #c62828;
}

.icon-warning {
  background: #fff3e0;
  color: #f57c00;
}

.icon-info {
  background: #e0f2f1;
  color: #00796b;
}

.icon-default {
  background: #f5f5f5;
  color: #666;
}

.notification-content {
  flex: 1;
  min-width: 0;
}

.notification-title {
  margin: 0 0 0.25rem 0;
  font-size: 0.95rem;
  font-weight: 600;
  color: #333;
}

.notification-message {
  margin: 0 0 0.25rem 0;
  font-size: 0.85rem;
  color: #666;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.notification-time {
  color: #999;
  font-size: 0.75rem;
}

.notification-menu {
  display: flex;
  gap: 0.5rem;
  margin-left: auto;
}

.btn-action,
.btn-delete {
  background: none;
  border: none;
  cursor: pointer;
  color: #999;
  padding: 0.25rem;
  transition: color 0.3s ease;
}

.btn-action:hover {
  color: #007bff;
}

.btn-delete:hover {
  color: #dc3545;
}

.load-more {
  padding: 1rem;
  text-align: center;
  border-top: 1px solid #eee;
}

.btn-load-more {
  background: #f5f5f5;
  border: none;
  color: #007bff;
  padding: 0.75rem 1.5rem;
  border-radius: 0.25rem;
  cursor: pointer;
  font-weight: 600;
  transition: background 0.3s ease;
}

.btn-load-more:hover {
  background: #e0e0e0;
}

.notification-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 999;
}

.slide-enter-active,
.slide-leave-active {
  transition: all 0.3s ease;
}

.slide-enter-from {
  opacity: 0;
  transform: translateY(-10px);
}

.slide-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}
</style>
