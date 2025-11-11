# Sprint 4: Real-time Communication & Notifications - Progress

## 🚀 進度概況

**完成度: Story 4.1 已完成 (Story 4.2-4.3 進行中)**

### 已完成的實現

#### ✅ Story 4.1: WebSocket & Chat Setup (100% 完成)

**後端實現 (5 個新檔案):**

1. **`app/models/message.py`** (110+ 行)
   - ChatRoom 模型: project/contract 關聯
   - ChatRoomParticipant 模型: 用户參與者追蹤
   - Message 模型: 消息存儲和追蹤
   - Notification 模型: 系統事件通知
   - MessageType 枚舉: text, system, file

2. **`app/schemas/message_schema.py`** (90+ 行)
   - ChatRoomCreate, ChatRoomUpdate, ChatRoomOut schemas
   - MessageCreate, MessageOut schemas
   - NotificationCreate, NotificationUpdate, NotificationOut schemas
   - WSMessageData, WSMessageResponse for WebSocket

3. **`app/services/message_service.py`** (350+ 行)
   - ChatRoomService:
     - create_chat_room
     - get_or_create_project_chat_room
     - get_or_create_contract_chat_room
     - get_user_chat_rooms
     - get_chat_room (with permission check)
     - add_participant
   - MessageService:
     - create_message
     - get_chat_messages with pagination
     - get_message
   - NotificationService:
     - create_notification
     - get_user_notifications with filters
     - get_unread_count
     - mark_as_read, mark_all_as_read
     - delete_notification

4. **`app/core/websocket_manager.py`** (130+ 行)
   - ConnectionManager class:
     - connect/disconnect management
     - broadcast to room users
     - send_personal to specific user
     - get_room_users, get_room_count
     - is_user_in_room checks

5. **`app/routers/message_router.py`** (280+ 行)
   - WebSocket 端點:
     - `WS /messages/ws/{room_id}/{user_id}`
     - 實時消息處理
     - 在線用戶通知
     - 打字指示器
   - REST API 端點:
     - POST /messages/rooms - 建立聊天室
     - GET /messages/rooms - 用戶聊天室列表
     - GET /messages/rooms/project/{project_id} - 項目聊天室
     - GET /messages/rooms/contract/{contract_id} - 合約聊天室
     - GET /messages/{room_id}/messages - 消息歷史
     - GET /messages/notifications - 通知列表
     - PATCH /messages/notifications/{id}/read - 標記已讀
     - PATCH /messages/notifications/read-all - 全部標記已讀
     - DELETE /messages/notifications/{id} - 刪除通知

**前端實現 (5 個新檔案):**

1. **`src/services/socketService.js`** (150+ 行)
   - SocketService 類:
     - connect(roomId, userId, serverUrl)
     - sendMessage(content, options)
     - sendTyping()
     - onMessage, onConnect, onDisconnect handlers
     - reconnection logic (max 5 attempts)
     - isConnected() status check
     - disconnect()

2. **`src/api/message.js`** (60+ 行)
   - 聊天室 API:
     - createChatRoom, getMyChatRooms
     - getOrCreateProjectChatRoom
     - getOrCreateContractChatRoom
   - 消息 API:
     - getMessages
   - 通知 API:
     - getNotifications, markNotificationRead
     - markAllNotificationsRead, deleteNotification

3. **`src/views/chat/ChatRoomView.vue`** (350+ 行)
   - 聊天室界面:
     - 消息顯示區域 (自動滾動)
     - 消息輸入框 (Ctrl+Enter 發送)
     - 在線用户計數
     - 打字指示器
     - 消息時間戳格式化
     - WebSocket 連接/斷開處理

4. **`src/views/chat/ChatRoomsView.vue`** (200+ 行)
   - 聊天室列表:
     - 聊天室卡片
     - 參與者計數
     - 項目/合約類型標籤
     - 最後活動時間
     - 點擊打開聊天室

5. **`src/components/NotificationBell.vue`** (400+ 行)
   - 通知鈴組件:
     - 未讀計數徽章
     - 通知面板 (固定位置下拉)
     - 通知列表帶類型圖標
     - 標記已讀/全部已讀
     - 刪除通知
     - 自動輪詢 (30 秒間隔)

**集成更新:**

1. **`app/main.py`** - 添加 message_router
2. **`app/models/__init__.py`** - 導出新模型
3. **`src/router/index.js`** - 添加 2 條聊天路由
4. **`src/App.vue`** - 添加通知鈴和消息導航

---

## 📊 API 端點清單

### WebSocket
```
WS /messages/ws/{room_id}/{user_id}
  └─ 實時消息推送
  └─ 用戶在線通知
  └─ 打字指示器
```

### Chat Rooms (4 端點)
```
POST   /messages/rooms
GET    /messages/rooms
GET    /messages/rooms/project/{project_id}
GET    /messages/rooms/contract/{contract_id}
```

### Messages (1 端點)
```
GET    /messages/{room_id}/messages
```

### Notifications (4 端點)
```
GET    /messages/notifications
PATCH  /messages/notifications/{id}/read
PATCH  /messages/notifications/read-all
DELETE /messages/notifications/{id}
```

**共 10 個新端點 (+ WebSocket)**

---

## 🎯 Story 4.2: Chat Room Management (進行中)

### 已實現:
- ✅ GET /messages/rooms 端點
- ✅ GET /messages/{room_id}/messages 端點
- ✅ ChatRoomsView.vue 列表頁面
- ✅ ChatRoomView.vue 詳情頁面
- ✅ 實時消息顯示和刷新

### 待完成:
- Message history 無限滾動
- 消息搜索功能
- 消息編輯/刪除

---

## 🔔 Story 4.3: Notification System (計劃中)

### 待實現:
1. 通知觸發邏輯:
   - 新消息通知
   - 提案接受/拒絕通知
   - 合約狀態更新通知
   - 交付物提交/審查通知

2. 通知頁面:
   - 完整通知列表頁面
   - 通知類型過濾
   - 通知搜索

3. 集成:
   - 在提案服務中添加通知
   - 在合約服務中添加通知
   - 在消息路由中添加通知

---

## 💻 代碼統計

| 組件 | 檔案 | 行數 |
|------|------|------|
| 後端模型 | message.py | 110 |
| 後端 Schema | message_schema.py | 90 |
| 後端服務 | message_service.py | 350 |
| WebSocket 管理 | websocket_manager.py | 130 |
| 後端路由 | message_router.py | 280 |
| 前端 Socket | socketService.js | 150 |
| 前端 API | message.js | 60 |
| 聊天室視圖 | ChatRoomView.vue | 350 |
| 聊天室列表 | ChatRoomsView.vue | 200 |
| 通知組件 | NotificationBell.vue | 400 |
| **總計** | **10 個新檔案** | **2,120+** |

---

## 🔗 路由集成

### 新路由
```javascript
/messages/rooms              // 聊天室列表
/messages/rooms/:roomId      // 聊天室詳情
```

### 導航更新
- App.vue: 添加 "Messages" 導航鏈接
- App.vue: 添加通知鈴組件到導航

---

## ✨ 關鍵特性

### WebSocket 功能
- ✅ 實時雙向通信
- ✅ 在線用户列表更新
- ✅ 打字指示器
- ✅ 自動重連 (最多 5 次)
- ✅ 連接狀態管理

### 聊天室管理
- ✅ 項目和合約聊天室自動建立
- ✅ 用户自動新增為參與者
- ✅ 聊天室和消息持久化
- ✅ 消息分頁（50 條/頁）

### 通知系統
- ✅ 通知 CRUD 操作
- ✅ 已讀/未讀狀態
- ✅ 通知計數
- ✅ 通知鈴組件
- ✅ 自動輪詢新通知

---

## 🧪 測試場景

### 基本聊天流程
```
1. 用户 A 和 B 接受一份提案 (建立聊天室)
2. 用户 A 打開聊天室
3. WebSocket 連接建立
4. 用户 A 收到 "user_joined" 事件
5. 用户 A 發送消息
6. 消息保存到數據庫
7. 消息廣播給其他用户
8. 用户 B 接收消息
9. 為用户 B 建立通知
10. 用户 B 看到未讀通知徽章
```

### 通知流程
```
1. 新消息發送 → 為其他參與者建立通知
2. 用户點擊通知鈴 → 打開通知面板
3. 面板自動加載未讀通知
4. 用户點擊通知 → 標記已讀 + 導航到聊天室
5. 用户點擊全部已讀 → 所有通知標記已讀
```

---

## 📋 待辦事項

**Story 4.2 (Chat Room Management):**
- [ ] 測試消息分頁和無限滾動
- [ ] 實現消息搜索
- [ ] 添加消息編輯/刪除功能
- [ ] 實現消息附件上傳

**Story 4.3 (Notification System):**
- [ ] 在 ProposalService 中添加通知觸發
- [ ] 在 ContractService 中添加通知觸發
- [ ] 建立完整通知列表頁面
- [ ] 實現通知類型過濾
- [ ] 添加通知聲音/振動提醒

---

## 📝 後續步驟

1. **完成 Story 4.2:**
   - 實現消息搜索和編輯功能
   - 添加消息附件支持
   - 優化消息加載性能

2. **完成 Story 4.3:**
   - 集成通知事件觸發
   - 建立通知列表頁面
   - 實現通知提醒

3. **測試整個工作流程:**
   - WebSocket 連接穩定性
   - 消息實時同步
   - 通知準確性
   - 用户界面響應性

4. **優化和改進:**
   - 添加消息加密
   - 實現消息已讀回執
   - 支持群組聊天
   - 添加消息反應 (emoji)

---

**狀態: Sprint 4.1 ✅ 完成 | Sprint 4.2 ⏳ 進行中 | Sprint 4.3 ⏳ 計劃中**
