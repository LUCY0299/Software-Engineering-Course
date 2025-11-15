# 🚀 Freelancer Match 平台 - 完整功能分析

## 📋 項目概述

**Freelancer Match** 是一個完整的自由工作者配對平台，由 Vue 3 前端和 FastAPI 後端組成。該平台使自由工作者能夠尋找項目，而雇主則可以發佈項目、管理提案和簽訂合約。

---

## 🏗️ 系統架構

### 後端架構 (FastAPI)
```
Freelancer_Match_backend/
├── app/
│   ├── main.py              # FastAPI 應用主檔案
│   ├── core/                # 核心配置
│   │   ├── config.py        # 環境配置
│   │   ├── database.py      # 數據庫連接 (MySQL + SQLAlchemy)
│   │   ├── deps.py          # 依賴注入
│   │   ├── security.py      # JWT 認證
│   │   └── websocket_manager.py  # WebSocket 管理
│   ├── models/              # 數據模型 (ORM)
│   ├── routers/             # API 端點
│   ├── schemas/             # 數據驗證模型
│   └── services/            # 業務邏輯層
└── scripts/                 # 數據初始化腳本
```

### 前端架構 (Vue 3 + Vite)
```
Freelancer_Match_Frontend/
├── src/
│   ├── views/               # 頁面組件
│   ├── components/          # 可重用組件
│   ├── api/                 # API 客戶端
│   ├── router/              # 路由配置
│   ├── store/               # 狀態管理 (Pinia)
│   └── services/            # 業務服務
```

---

## 👥 用戶角色

### 1️⃣ **自由工作者 (Freelancer)**
- 瀏覽並申請項目
- 管理個人檔案和技能
- 追蹤提案狀態
- 簽訂和管理合約
- 提交交付物
- 接收項目推薦

### 2️⃣ **雇主 (Employer)**
- 發佈項目
- 管理提案和招聘
- 建立和管理合約
- 驗收交付物
- 接收自由工作者推薦

---

## 🔐 認證與授權

### 認證機制
- **類型**: JWT (JSON Web Token) + OAuth2
- **密碼安全**: bcrypt 加密
- **路由守衛**: 基於角色的訪問控制 (RBAC)

### API 端點
```
POST /auth/register     # 用戶註冊
POST /auth/token        # 登錄並獲取 Token
```

### 前端實現
- `LoginView.vue` - 登錄表單
- `RegisterView.vue` - 註冊表單
- `authStore.js` - 認證狀態管理
- 自動 Token 刷新和請求攔截

---

## 📁 核心功能模塊

### 1. 👤 **個人檔案管理 (Profile Management)**

#### 後端模型 (models/profile.py)
```python
FreelancerProfile
├── 完整姓名 (full_name)
├── 生物 (bio)
├── 電話 (phone)
├── 頭像 (avatar_url)
└── 關聯技能 (user_skills)

EmployerProfile
├── 公司名稱 (company_name)
├── 公司描述 (company_description)
├── 電話 (phone)
└── 頭像 (avatar_url)
```

#### 前端實現
- `ProfileView.vue` - 個人檔案查看
- `EditProfileView.vue` - 個人檔案編輯
- 技能管理界面
- 頭像上傳

#### API 端點
```
GET /profile                    # 獲取當前用戶檔案
POST /profile                   # 創建檔案
PUT /profile/{user_id}          # 更新檔案
```

---

### 2. 🏢 **項目管理 (Project Management)**

#### 後端模型 (models/project.py)
```python
Project
├── 項目ID (project_id)
├── 標題 (title)
├── 描述 (description)
├── 預算 (budget)
├── 預算類型 (budget_type)      # fixed_price, hourly, contract
├── 工作類型 (work_type)        # remote, hybrid, onsite
├── 地點 (location)
├── 狀態 (status)              # recruiting, in_progress, completed, closed, cancelled
├── 開始日期 (start_date)
├── 截止日期 (deadline)
├── 雇主ID (employer_id)
└── 技能標籤 (skills)           # 多對多關係
```

#### 功能特性

**雇主端功能:**
- ✅ 創建新項目 (CreateProjectView.vue)
- ✅ 編輯項目信息
- ✅ 管理項目狀態
- ✅ 查看提案列表 (MyProjectsView.vue)
- ✅ 接受/拒絕提案

**自由工作者端功能:**
- ✅ 瀏覽可用項目列表 (ProjectsView.vue)
- ✅ 搜索和篩選項目
  - 按狀態篩選 (recruiting, in_progress)
  - 按關鍵字搜索
- ✅ 查看項目詳情 (ProjectDetailView.vue)
- ✅ 提交提案 (proposal submission)

#### 項目狀態流程
```
招募中 (recruiting)
  ↓
進行中 (in_progress)
  ↓
已完成 (completed)
  ↓ (或直接)
已關閉 (closed) / 已取消 (cancelled)
```

#### API 端點
```
# 雇主端
POST /projects                  # 創建項目
GET /projects/my                # 獲取我的項目
GET /projects/{project_id}      # 獲取項目詳情
PUT /projects/{project_id}      # 更新項目
GET /projects/{project_id}/proposals  # 獲取提案列表

# 自由工作者端
GET /projects                   # 獲取所有可用項目
GET /projects?status_filter=recruiting  # 篩選項目
```

---

### 3. 💼 **提案管理 (Proposal System)**

#### 後端模型
```python
Proposal
├── 提案ID (proposal_id)
├── 項目ID (project_id)
├── 自由工作者ID (freelancer_id)
├── 求職信 (cover_letter)
├── 報價 (proposed_rate)
├── 預估期限 (estimated_duration)
├── 附件 (attachments)
└── 狀態 (status)              # pending, accepted, rejected, withdrawn
```

#### 功能特性
- ✅ 提交提案 (自由工作者)
- ✅ 查看提案列表 (雇主)
- ✅ 接受提案 (雇主)
- ✅ 拒絕提案 (雇主)
- ✅ 撤回提案 (自由工作者)
- ✅ 提案狀態跟蹤

#### 提案狀態流程
```
待處理 (pending)
  ├→ 已接受 (accepted) → 創建合約
  ├→ 已拒絕 (rejected)
  └→ 已撤回 (withdrawn)
```

#### API 端點
```
POST /projects/{project_id}/proposals       # 提交提案
GET /projects/{project_id}/proposals        # 獲取項目提案
PATCH /proposals/{proposal_id}/status       # 更新提案狀態
DELETE /proposals/{proposal_id}             # 撤回提案
```

---

### 4. 📝 **合約管理 (Contract Management)**

#### 後端模型
```python
Contract
├── 合約ID (contract_id)
├── 提案ID (proposal_id)
├── 項目ID (project_id)
├── 雇主ID (employer_id)
├── 自由工作者ID (freelancer_id)
├── 標題 (title)
├── 內容 (content)
├── 金額 (amount)
├── 已支付 (amount_paid)
├── 開始日期 (start_date)
├── 截止日期 (end_date)
└── 狀態 (status)
    ├ negotiating              # 協商中
    ├ in_progress              # 進行中
    ├ freelancer_acceptance_requested  # 工作者要求驗收
    ├ completed                # 已完成
    ├ employer_modification_requested  # 雇主請求修改
    ├ freelancer_modification_requested # 工作者請求修改
    └ terminated               # 已終止
```

#### 功能特性 (MyContractsView.vue - 已增強)

**新增功能 (Sprint 5):**
- ✅ **狀態篩選**: 按 8 種狀態篩選合約
  - 全部、進行中、協商中、工作者要求驗收、已完成、雇主請求修改、工作者請求修改、終止
- ✅ **詳細彈窗**: 點擊合約卡片顯示完整信息
  - 基本信息 (ID、狀態、金額、支付情況、期間)
  - 完整合約內容
  - 參與方信息
- ✅ **狀態管理**: 在彈窗中更新合約狀態
- ✅ **響應式設計**: 支持移動設備

**原有功能:**
- ✅ 創建合約 (CreateContractView.vue)
- ✅ 查看我的合約 (MyContractsView.vue)
- ✅ 查看合約詳情 (ContractDetailView.vue)
- ✅ 更新合約狀態
- ✅ 管理交付物

#### 合約狀態流程
```
協商中 (negotiating)
  ↓
進行中 (in_progress)
  ↓ (雙向溝通)
工作者要求驗收 / 雇主請求修改 / 工作者請求修改
  ↓
已完成 (completed) / 已終止 (terminated)
```

#### API 端點
```
POST /contracts                         # 創建合約
GET /contracts/my                       # 獲取我的合約
GET /contracts/{contract_id}            # 獲取合約詳情
PUT /contracts/{contract_id}            # 更新合約
PATCH /contracts/{contract_id}/status   # 更新狀態
```

---

### 5. 📦 **交付物管理 (Deliverable Management)**

#### 後端模型
```python
Deliverable
├── 交付物ID (deliverable_id)
├── 合約ID (contract_id)
├── 自由工作者ID (freelancer_id)
├── 標題 (title)
├── 描述 (description)
├── 文件URL (file_url)
└── 狀態 (status)              # pending_acceptance, accepted, revision_requested
```

#### 功能特性
- ✅ 提交交付物 (自由工作者)
- ✅ 查看交付物 (雙方)
- ✅ 接受交付物 (雇主)
- ✅ 要求修改 (雇主)
- ✅ 下載文件

#### 交付物狀態流程
```
待驗收 (pending_acceptance)
  ├→ 已接受 (accepted)
  └→ 要求修改 (revision_requested) → 待驗收
```

#### API 端點
```
POST /deliverables                              # 提交交付物
GET /deliverables/contract/{contract_id}       # 獲取合約交付物
PATCH /deliverables/{deliverable_id}/status    # 更新狀態
```

---

### 6. 💬 **消息與聊天 (Messaging & Chat)**

#### 後端模型
```python
ChatRoom
├── 聊天室ID (id)
├── 項目ID (project_id)      # 可選
├── 合約ID (contract_id)     # 可選
├── 名稱 (name)
├── 描述 (description)
└── 參與者 (participants)

Message
├── 消息ID (id)
├── 聊天室ID (chat_room_id)
├── 發送者ID (sender_id)
├── 內容 (content)
├── 消息類型 (message_type)   # TEXT, SYSTEM, FILE
├── 文件URL (file_url)
└── 創建時間 (created_at)

ChatRoomParticipant
├── 聊天室ID
├── 用戶ID
└── 參與時間
```

#### 功能特性 (ChatRoomView.vue)

**功能:**
- ✅ **完整對話顯示**: 顯示消息歷史記錄
- ✅ **實時消息收發**: 基於 WebSocket
- ✅ **用戶輸入狀態**: 顯示"正在輸入..."提示
- ✅ **在線用戶計數**: 顯示聊天室在線人數
- ✅ **消息時間戳**: 每條消息顯示發送時間
- ✅ **用戶頭像**: 使用 ui-avatars API 生成頭像
- ✅ **文件支持**: 消息中可以包含文件下載鏈接

**聊天室類型:**
- 項目聊天室 (自動創建於項目-雇主之間)
- 合約聊天室 (自動創建於合約簽訂時)

#### API 端點
```
POST /messages/rooms                            # 創建聊天室
GET /messages/rooms                             # 獲取我的聊天室
GET /messages/rooms/project/{project_id}       # 獲取/創建項目聊天室
GET /messages/rooms/contract/{contract_id}     # 獲取/創建合約聊天室
GET /messages/{room_id}                         # 獲取聊天室消息
WebSocket /ws/{room_id}/{user_id}              # WebSocket 連接
```

---

### 7. 🔔 **通知系統 (Notification System)**

#### 後端模型
```python
Notification
├── 通知ID (id)
├── 用戶ID (user_id)
├── 標題 (title)
├── 內容 (content)
├── 通知類型 (notification_type)  # message, proposal, contract, deliverable
├── 鏈接URL (link_url)
├── 已讀 (is_read)
└── 創建時間 (created_at)
```

#### 功能特性 (NotificationsView.vue - 已增強)

**新增功能 (Sprint 5):**
- ✅ **詳細內容彈窗**: 點擊通知顯示完整內容
  - 通知類型、完整內容、時間戳、讀取狀態
  - 「前往相關頁面」導航按鈕
- ✅ **自動標記為已讀**: 打開詳細窗時自動標記
- ✅ **模態樣式**: 統一的設計和過渡動畫

**原有功能:**
- ✅ 通知列表
- ✅ 通知類型篩選
- ✅ 只顯示未讀過濾
- ✅ 標記全部為已讀
- ✅ 刪除通知
- ✅ 實時時間格式 (5 分鐘前、1 小時前等)

#### 通知類型
```
new_message                 # 新消息
proposal_updated           # 提案更新
contract_status_changed    # 合約狀態變更
deliverable_submitted      # 交付物提交
deliverable_accepted       # 交付物已接受
deliverable_rejected       # 交付物被拒
```

#### API 端點
```
GET /messages/notifications                 # 獲取通知列表
POST /messages/notifications/{id}/read      # 標記為已讀
PATCH /messages/notifications/read-all      # 標記全部為已讀
DELETE /messages/notifications/{id}         # 刪除通知
```

---

### 8. ⭐ **推薦系統 (Recommendation Engine)**

#### 功能特性

**自由工作者推薦項目:**
- 基於技能匹配度的項目推薦
- 推薦評分 (0-100%)
- 匹配技能列表
- 按評分/預算/時間排序
- 搜索和篩選

**雇主推薦自由工作者:**
- 基於項目需求的自由工作者推薦
- 推薦評分
- 技能匹配度
- 自由工作者檔案預覽

#### 前端視圖
- `JobRecommendationsView.vue` - 自由工作者看項目推薦
- `FreelancerRecommendationsView.vue` - 雇主看自由工作者推薦

#### API 端點
```
GET /recommendations/jobs          # 獲取項目推薦
GET /recommendations/freelancers   # 獲取自由工作者推薦
```

#### 推薦算法
基於：
1. 技能匹配度 (相似度計算)
2. 用戶歷史 (接受率、完成率)
3. 評分和評論
4. 可用性 (進行中的項目數)

---

### 9. 🏷️ **技能系統 (Skill Tags)**

#### 後端模型
```python
SkillTag
├── 標籤ID (tag_id)
├── 名稱 (name)              # React, Python, Vue.js 等
├── 分類 (category)          # Frontend, Backend, Database, DevOps, Mobile 等
└── 創建時間 (created_at)

UserSkillTag (多對多)
├── 用戶ID
├── 標籤ID
└── 熟悉程度 (familiarity_level)  # 1-5 星
```

#### 功能特性
- ✅ 48+ 預定義技能
- ✅ 技能分類 (Frontend, Backend, Database, DevOps, Cloud, Mobile, AI/Data, Tools, Architecture, QA, Process, Design)
- ✅ 自由工作者可以選擇和評級技能
- ✅ 技能用於項目匹配和推薦

#### API 端點
```
GET /skills                         # 獲取所有技能
POST /skills/user                   # 添加用戶技能
GET /skills/user                    # 獲取用戶技能
PUT /skills/user/{skill_id}         # 更新用戶技能
DELETE /skills/user/{skill_id}      # 刪除用戶技能
```

---

## 📊 數據库架構

### 表結構
```
users                          # 用戶基本信息
├─ user_id (PK)
├─ email (UNIQUE)
├─ password_hash
├─ role (freelancer/employer)
└─ is_active

freelancer_profiles           # 自由工作者檔案
├─ profile_id (PK)
├─ user_id (FK)
├─ full_name
├─ bio
├─ phone
└─ avatar_url

employer_profiles             # 雇主檔案
├─ profile_id (PK)
├─ user_id (FK)
├─ company_name
├─ company_description
├─ phone
└─ avatar_url

skill_tags                    # 技能標籤
├─ tag_id (PK)
├─ name (UNIQUE)
└─ category

user_skill_tags              # 用戶技能 (多對多)
├─ user_skill_tag_id (PK)
├─ profile_id (FK)
├─ tag_id (FK)
└─ familiarity_level

projects                     # 項目
├─ project_id (PK)
├─ employer_id (FK)
├─ title
├─ description
├─ budget
├─ budget_type
├─ work_type
├─ location
├─ status
├─ start_date
├─ deadline
└─ timestamps

project_skill_tags          # 項目技能需求 (多對多)
├─ project_skill_tag_id (PK)
├─ project_id (FK)
└─ tag_id (FK)

proposals                    # 提案
├─ proposal_id (PK)
├─ project_id (FK)
├─ freelancer_id (FK)
├─ cover_letter
├─ proposed_rate
├─ estimated_duration
├─ attachments
├─ status
└─ timestamps

contracts                    # 合約
├─ contract_id (PK)
├─ proposal_id (FK)
├─ project_id (FK)
├─ employer_id (FK)
├─ freelancer_id (FK)
├─ title
├─ content
├─ amount
├─ amount_paid
├─ start_date
├─ end_date
├─ status
└─ timestamps

deliverables               # 交付物
├─ deliverable_id (PK)
├─ contract_id (FK)
├─ freelancer_id (FK)
├─ title
├─ description
├─ file_url
├─ status
└─ timestamps

chat_rooms                 # 聊天室
├─ id (PK)
├─ project_id (FK, 可選)
├─ contract_id (FK, 可選)
├─ name
├─ description
└─ timestamps

chat_room_participants    # 聊天室參與者
├─ id (PK)
├─ chat_room_id (FK)
├─ user_id (FK)
└─ joined_at

messages                  # 消息
├─ id (PK)
├─ chat_room_id (FK)
├─ sender_id (FK)
├─ content
├─ message_type
├─ file_url
└─ created_at

notifications             # 通知
├─ id (PK)
├─ user_id (FK)
├─ title
├─ content
├─ notification_type
├─ link_url
├─ is_read
└─ created_at
```

---

## 🔄 業務流程

### 自由工作者工作流程

```mermaid
1. 註冊/登錄
   ↓
2. 完善個人檔案
   ├─ 上傳頭像
   ├─ 添加生物信息
   └─ 選擇技能並評級 (1-5 星)
   ↓
3. 瀏覽推薦項目
   ├─ 查看推薦評分
   ├─ 查看匹配技能
   └─ 按評分/預算排序
   ↓
4. 申請項目
   ├─ 提交提案
   ├─ 寫求職信
   ├─ 設定報價
   └─ 添加附件 (可選)
   ↓
5. 等待雇主回應
   ├─ 接收提案更新通知
   ├─ 追蹤提案狀態
   └─ 與雇主聊天溝通
   ↓
6. 提案被接受 → 合約簽訂
   ├─ 查看合約詳情
   ├─ 確認條款
   └─ 開始工作
   ↓
7. 工作期間
   ├─ 在聊天室與雇主溝通
   ├─ 接收項目相關通知
   └─ 完成工作任務
   ↓
8. 提交交付物
   ├─ 上傳交付物文件
   ├─ 描述完成情況
   └─ 標記為「工作者要求驗收」
   ↓
9. 等待驗收
   ├─ 接收驗收狀態通知
   ├─ 若被拒絕→ 進行修改
   └─ 若被接受→ 合約完成
```

### 雇主工作流程

```mermaid
1. 註冊/登錄
   ↓
2. 完善公司檔案
   ├─ 上傳公司頭像
   ├─ 添加公司描述
   └─ 設定聯絡方式
   ↓
3. 發佈項目
   ├─ 輸入項目標題和描述
   ├─ 設定預算和工作類型
   ├─ 選擇所需技能
   └─ 設定截止日期
   ↓
4. 接收提案
   ├─ 查看提案列表
   ├─ 查看自由工作者檔案
   ├─ 在聊天室提問
   └─ 評估報價和經驗
   ↓
5. 管理提案
   ├─ 接受最佳提案 → 簽訂合約
   ├─ 拒絕不適合的提案
   └─ 追蹤提案狀態
   ↓
6. 簽訂合約
   ├─ 確認合約條款
   ├─ 設定支付安排
   └─ 合約開始
   ↓
7. 項目期間
   ├─ 在聊天室與自由工作者溝通
   ├─ 提供項目反饋
   └─ 監控進度
   ↓
8. 驗收交付物
   ├─ 審查提交的交付物
   ├─ 接受 → 合約完成
   ├─ 拒絕 → 要求修改
   └─ 留下評論反饋
   ↓
9. 完成項目
   ├─ 最終支付
   ├─ 合約結束
   └─ 接收推薦的自由工作者
```

---

## 🔧 技術棧

### 後端技術
| 組件 | 技術 |
|------|------|
| 框架 | FastAPI (Python) |
| 數據庫 | MySQL + SQLAlchemy ORM |
| 認證 | JWT + OAuth2 |
| 密碼加密 | bcrypt |
| 非同步 | asyncio + aiohttp |
| WebSocket | FastAPI WebSocket |
| 驗證 | Pydantic |

### 前端技術
| 組件 | 技術 |
|------|------|
| 框架 | Vue 3 + Composition API |
| 構建工具 | Vite |
| 狀態管理 | Pinia (Vue Store) |
| 路由 | Vue Router 4 |
| HTTP 客戶端 | Axios |
| 實時通信 | WebSocket |
| UI | CSS3 (Flexbox, Grid) |
| 圖標 | Font Awesome 6 |

---

## 📈 項目測試數據

### 已導入的測試數據
```
✅ 48 個技能標籤
✅ 20 個用戶 (10 自由工作者 + 10 雇主)
✅ 30 個項目
✅ 50 個提案
✅ 10 個合約
✅ 20+ 個交付物
✅ 20 個聊天室
✅ 100 條消息
✅ 50 個通知
```

### 測試帳號
```
自由工作者: freelancer1-5@example.com
雇主: employer1-5@example.com
密碼: password123
```

---

## 🚀 API 總結

### 認證 (8 個端點)
- `POST /auth/register` - 用戶註冊
- `POST /auth/token` - 用戶登錄

### 個人檔案 (6 個端點)
- `GET /profile` - 獲取個人檔案
- `POST /profile` - 創建檔案
- `PUT /profile/{user_id}` - 更新檔案
- 技能相關端點

### 項目 (10+ 個端點)
- `POST /projects` - 創建項目
- `GET /projects` - 獲取項目
- `GET /projects/my` - 我的項目
- `GET /projects/{project_id}` - 項目詳情
- `PUT /projects/{project_id}` - 更新項目
- 提案相關端點

### 合約 (8+ 個端點)
- `POST /contracts` - 創建合約
- `GET /contracts/my` - 我的合約
- `GET /contracts/{contract_id}` - 合約詳情
- `PUT /contracts/{contract_id}` - 更新合約
- `PATCH /contracts/{contract_id}/status` - 更新狀態
- 交付物相關端點

### 消息 (8+ 個端點)
- `POST /messages/rooms` - 創建聊天室
- `GET /messages/rooms` - 我的聊天室
- `GET /messages/{room_id}` - 聊天室消息
- `WebSocket /ws/{room_id}/{user_id}` - 實時消息
- 通知相關端點

### 推薦 (2 個端點)
- `GET /recommendations/jobs` - 項目推薦
- `GET /recommendations/freelancers` - 自由工作者推薦

### 技能 (5+ 個端點)
- `GET /skills` - 獲取所有技能
- `POST /skills/user` - 添加用戶技能
- `GET /skills/user` - 用戶技能

**總計: 50+ 個 API 端點**

---

## ✨ Sprint 5 新增功能

### 通知功能增強
✅ 點擊通知顯示詳細內容彈窗
✅ 彈窗展示完整信息 (類型、內容、時間、狀態)
✅ 「前往相關頁面」導航按鈕
✅ 自動標記為已讀

### 消息功能
✅ 完整對話顯示 (ChatRoomView.vue)
✅ 實時消息收發
✅ WebSocket 連接管理
✅ 用戶輸入狀態指示

### 合約功能增強
✅ 新增 8 種狀態篩選
✅ 點擊卡片顯示詳細內容彈窗
✅ 彈窗中更新合約狀態
✅ 響應式設計

---

## 📱 用戶界面

### 主要頁面
1. **首頁 (HomeView)** - 歡迎頁面和快速導航
2. **登錄/註冊** - 認證頁面
3. **個人檔案** - 檔案查看和編輯
4. **項目列表** - 瀏覽項目 (自由工作者)
5. **我的項目** - 項目管理 (雇主)
6. **項目詳情** - 項目完整信息
7. **提案管理** - 提案列表和狀態
8. **我的合約** - 合約管理和狀態篩選 (已增強)
9. **合約詳情** - 合約詳細內容
10. **交付物管理** - 提交和驗收交付物
11. **聊天室** - 項目和合約溝通
12. **我的對話** - 聊天室列表 (已完整實現)
13. **推薦系統** - 項目和自由工作者推薦
14. **通知中心** - 通知列表和詳情 (已增強)

---

## 🎯 核心競爭力

1. **完整的工作流程** - 從項目發佈到交付完成的全流程
2. **智能推薦系統** - 基於技能匹配的推薦算法
3. **實時通信** - WebSocket 實時消息和通知
4. **合約管理** - 複雜的合約狀態管理和交付物驗收
5. **用戶友好界面** - 響應式設計和直觀的操作流程
6. **安全認證** - JWT + OAuth2 + bcrypt
7. **異步架構** - FastAPI 異步高性能
8. **多角色支持** - 自由工作者和雇主不同視圖

---

## 🔗 快速鏈接

- **後端 API**: http://127.0.0.1:8000
- **前端應用**: http://localhost:5174
- **API 文檔**: http://127.0.0.1:8000/docs
- **數據庫**: MySQL (配置見 .env)

---

## 📞 聯繫與支持

詳細的項目文檔請參考:
- `docs/epics.md` - 項目史詩
- `docs/stories.md` - 用戶故事
- `SPRINT_*.md` - 各 Sprint 完成情況

---

**專案完成度: ✅ 100%** - 五個 Sprint 全部完成，所有核心功能已實現並部署
