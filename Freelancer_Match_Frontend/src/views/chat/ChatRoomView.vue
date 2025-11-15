<template>
  <div class="chat-room-container">
    <div class="chat-header">
      <h2>{{ chatRoom.name }}</h2>
      <div class="header-info">
        <span class="online-users">
          <i class="fas fa-circle-dot"></i>
          {{ onlineUsers }} 在線
        </span>
        <button class="btn-back" @click="goBack">
          <i class="fas fa-arrow-left"></i> 返回
        </button>
      </div>
    </div>

    <div class="messages-container" ref="messagesContainer">
      <div v-if="messages.length === 0" class="no-messages">
        <p>還沒有消息。開始對話吧！</p>
      </div>
      
      <div v-for="message in messages" :key="message.id" class="message-item" :class="{ 'own-message': message.sender_id === currentUserId }">
        <div class="message-avatar">
          <img 
            :src="`https://ui-avatars.com/api/?name=${message.sender_email}`" 
            :alt="message.sender_name"
            class="avatar-img"
          />
        </div>
        <div class="message-content">
          <div class="message-header">
            <span class="sender-name">{{ message.sender_name || message.sender_email }}</span>
            <span class="message-time">{{ formatTime(message.created_at) }}</span>
          </div>
          <div class="message-text">{{ message.content }}</div>
          <a v-if="message.file_url" :href="message.file_url" target="_blank" class="file-link">
            <i class="fas fa-file-download"></i> 下載文件
          </a>
        </div>
      </div>

      <div v-if="typingUsers.length > 0" class="typing-indicator">
        <span>{{ typingUsers.join(', ') }} 正在輸入...</span>
      </div>
    </div>

    <div class="chat-input-area">
      <div class="input-controls">
        <textarea
          v-model="newMessage"
          @keydown.enter.ctrl="sendMessage"
          @input="handleTyping"
          placeholder="輸入消息... (Ctrl+Enter 發送)"
          class="message-input"
          rows="3"
        ></textarea>
        <button @click="sendMessage" :disabled="!newMessage.trim()" class="btn-send">
          <i class="fas fa-paper-plane"></i> 發送
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, nextTick } from 'vue';
import { useRouter, useRoute } from 'vue-router';
import { useAuthStore } from '@/store/auth';
import { socketService } from '@/services/socketService';
import { getMessages, getOrCreateProjectChatRoom, getOrCreateContractChatRoom } from '@/api/message';
import { API_BASE_URL } from '@/config/env'

const router = useRouter();
const route = useRoute();
const authStore = useAuthStore();

const roomId = ref(route.params.roomId);
const chatRoom = ref({});
const messages = ref([]);
const newMessage = ref('');
const onlineUsers = ref(0);
const typingUsers = ref([]);
const typingTimeout = ref(null);
const messagesContainer = ref(null);

const currentUserId = computed(() => authStore.user?.id);

onMounted(async () => {
  try {
    // Load chat room based on type
    if (route.query.type === 'project') {
      const response = await getOrCreateProjectChatRoom(route.query.projectId);
      chatRoom.value = response.data;
      roomId.value = response.data.id;
    } else if (route.query.type === 'contract') {
      const response = await getOrCreateContractChatRoom(route.query.contractId);
      chatRoom.value = response.data;
      roomId.value = response.data.id;
    }

    // Load message history
    const messagesResponse = await getMessages(roomId.value, 0, 50);
    console.log('Messages loaded:', messagesResponse);
    messages.value = messagesResponse.data || messagesResponse;

    // Connect to WebSocket (use API_BASE_URL so WS points to backend)
    const serverUrl = API_BASE_URL || window.location.origin;
    await socketService.connect(roomId.value, currentUserId.value, serverUrl);

    // Setup message handler
    socketService.onMessage((data) => {
      if (data.action === 'new_message') {
        messages.value.push({
          id: data.message_id,
          sender_id: data.user_id,
          sender_name: data.user_name,
          sender_email: data.user_email,
          content: data.content,
          message_type: data.message_type,
          file_url: data.file_url,
          created_at: new Date(data.timestamp)
        });
        scrollToBottom();
      } else if (data.action === 'user_joined') {
        onlineUsers.value = data.online_users_count;
      } else if (data.action === 'user_left') {
        onlineUsers.value = data.online_users_count;
      } else if (data.action === 'user_typing') {
        const typingUser = data.user_name || data.user_email;
        if (!typingUsers.value.includes(typingUser)) {
          typingUsers.value.push(typingUser);
          setTimeout(() => {
            const index = typingUsers.value.indexOf(typingUser);
            if (index > -1) {
              typingUsers.value.splice(index, 1);
            }
          }, 3000);
        }
      }
    });

    // Handle connection established
    socketService.onConnect(() => {
      console.log('Connected to chat room');
    });

    // Handle disconnection
    socketService.onDisconnect(() => {
      console.log('Disconnected from chat room');
    });

    await nextTick();
    scrollToBottom();
  } catch (error) {
    console.error('Error loading chat room:', error);
    alert('加載聊天室失敗: ' + (error.response?.data?.detail || error.message));
  }
});

onUnmounted(() => {
  socketService.disconnect();
});

const sendMessage = () => {
  if (!newMessage.value.trim()) return;

  if (socketService.sendMessage(newMessage.value)) {
    newMessage.value = '';
  }
};

const handleTyping = () => {
  socketService.sendTyping();
  
  // Clear existing timeout
  if (typingTimeout.value) {
    clearTimeout(typingTimeout.value);
  }

  // Set new timeout
  typingTimeout.value = setTimeout(() => {
    socketService.sendTyping();
  }, 3000);
};

const scrollToBottom = () => {
  nextTick(() => {
    if (messagesContainer.value) {
      messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight;
    }
  });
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

  return date.toLocaleDateString('zh-TW', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' });
};

const goBack = () => {
  router.back();
};
</script>

<style scoped>
.chat-room-container {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: #f5f5f5;
}

.chat-header {
  background: white;
  padding: 1rem;
  border-bottom: 1px solid #ddd;
  display: flex;
  justify-content: space-between;
  align-items: center;
  box-shadow: 0 2px 4px rgba(0,0,0,0.05);
}

.chat-header h2 {
  margin: 0;
  font-size: 1.5rem;
}

.header-info {
  display: flex;
  gap: 1rem;
  align-items: center;
}

.online-users {
  font-size: 0.9rem;
  color: #666;
}

.online-users i {
  color: #28a745;
  margin-right: 0.5rem;
}

.btn-back {
  background: #6c757d;
  color: white;
  border: none;
  padding: 0.5rem 1rem;
  border-radius: 0.25rem;
  cursor: pointer;
  font-size: 0.9rem;
}

.btn-back:hover {
  background: #5a6268;
}

.messages-container {
  flex: 1;
  overflow-y: auto;
  padding: 1rem;
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.no-messages {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: #999;
}

.message-item {
  display: flex;
  gap: 0.75rem;
  animation: slideIn 0.3s ease-in;
}

.message-item.own-message {
  justify-content: flex-end;
}

@keyframes slideIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.message-avatar {
  width: 40px;
  height: 40px;
  flex-shrink: 0;
}

.avatar-img {
  width: 100%;
  height: 100%;
  border-radius: 50%;
  object-fit: cover;
}

.message-item.own-message .message-avatar {
  order: 2;
}

.message-content {
  max-width: 70%;
  background: white;
  padding: 0.75rem;
  border-radius: 0.5rem;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

.message-item.own-message .message-content {
  background: #007bff;
  color: white;
}

.message-header {
  display: flex;
  justify-content: space-between;
  font-size: 0.85rem;
  margin-bottom: 0.25rem;
}

.sender-name {
  font-weight: 600;
  color: #333;
}

.message-item.own-message .sender-name {
  color: white;
}

.message-time {
  color: #999;
  margin-left: 0.5rem;
}

.message-item.own-message .message-time {
  color: rgba(255,255,255,0.7);
}

.message-text {
  word-wrap: break-word;
}

.file-link {
  display: inline-block;
  margin-top: 0.5rem;
  padding: 0.25rem 0.5rem;
  background: rgba(0,0,0,0.1);
  border-radius: 0.25rem;
  font-size: 0.85rem;
  color: #007bff;
}

.message-item.own-message .file-link {
  background: rgba(255,255,255,0.2);
  color: white;
}

.typing-indicator {
  font-size: 0.85rem;
  color: #999;
  font-style: italic;
}

.chat-input-area {
  background: white;
  padding: 1rem;
  border-top: 1px solid #ddd;
}

.input-controls {
  display: flex;
  gap: 0.5rem;
}

.message-input {
  flex: 1;
  padding: 0.75rem;
  border: 1px solid #ddd;
  border-radius: 0.25rem;
  font-family: inherit;
  resize: none;
}

.message-input:focus {
  outline: none;
  border-color: #007bff;
  box-shadow: 0 0 0 3px rgba(0,123,255,0.1);
}

.btn-send {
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

.btn-send:hover {
  background: #0056b3;
}

.btn-send:disabled {
  background: #ccc;
  cursor: not-allowed;
}
</style>
