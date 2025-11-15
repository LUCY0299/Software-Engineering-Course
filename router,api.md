專案路由與 API 對照清單

本文件彙整前端頁面路由、前端 API 呼叫，以及後端對應的 HTTP / WebSocket 端點，供測試與驗證使用。

一、前端頁面 ↔ 所呼叫的 API （摘要）

- Home
  - 路徑: `/`
  - 元件: `src/views/HomeView.vue`
  - API: 無

- Login
  - 路徑: `/login`
  - 元件: `src/views/auth/LoginView.vue`
  - 前端 API: `login(email, password)` → `POST /auth/token`

- Register
  - 路徑: `/register`
  - 元件: `src/views/auth/RegisterView.vue`
  - 前端 API: `register(email, password, role)` → `POST /auth/register`

- Profile (顯示)
  - 路徑: `/profile`
  - 元件: `src/views/profile/ProfileView.vue`
  - 前端 API: `getProfile()` → `GET /profiles/me`

- Profile (編輯)
  - 路徑: `/profile/edit`
  - 元件: `src/views/profile/EditProfileView.vue`
  - 前端 API: `getProfile()`, `createProfile()`, `updateProfile()`, `updateSkills()`、`getAllSkillTags()`
  - 後端端點: `GET/POST/PUT /profiles/me`, `PUT /profiles/freelancer/skills`, `GET /skill-tags`

- 建立專案
  - 路徑: `/projects/create`
  - 元件: `src/views/project/CreateProjectView.vue`
  - 前端 API: `createProject(projectData)` → `POST /projects`

- 我的專案
  - 路徑: `/my-projects`
  - 元件: `src/views/project/MyProjectsView.vue`
  - 前端 API: `getMyProjects()`, `getProjectProposals()`, `updateProposalStatus()`
  - 後端端點: `GET /projects/my`, `GET /projects/{project_id}/proposals`, `PATCH /proposals/{proposal_id}/status`

- 專案列表
  - 路徑: `/projects`
  - 元件: `src/views/project/ProjectsView.vue`
  - 前端 API: `getProjects()` → `GET /projects`

- 專案詳情
  - 路徑: `/projects/:projectId`
  - 元件: `src/views/project/ProjectDetailView.vue`
  - 前端 API: `getProject()`, `submitProposal()` → `GET /projects/{project_id}`, `POST /projects/{project_id}/proposals`

- 推薦（工作）
  - 路徑: `/recommendations/jobs`
  - 元件: `src/views/recommendations/JobRecommendationsView.vue`
  - 前端 API: `getRecommendedJobs()` → `GET /recommendations/jobs`

- 推薦（自由工作者）
  - 路徑: `/recommendations/freelancers`
  - 元件: `src/views/recommendations/FreelancerRecommendationsView.vue`
  - 前端 API: `getRecommendedFreelancers()` → `GET /recommendations/freelancers`

- 建立合約（由雇主）
  - 路徑: `/contracts/create/:projectId`
  - 元件: `src/views/contract/CreateContractView.vue`
  - 前端 API: `createContract()`，會用 `POST /contracts`

- 我的合約
  - 路徑: `/my-contracts`
  - 元件: `src/views/contract/MyContractsView.vue`
  - 前端 API: `getMyContracts()`, `updateContractStatus()` → `GET /contracts/my`, `PATCH /contracts/{contract_id}/status`

- 合約詳情
  - 路徑: `/contracts/:contractId`
  - 元件: `src/views/contract/ContractDetailView.vue`
  - 前端 API: `getContract()`, `updateContract()`, `submitDeliverable()`, `getContractDeliverables()`, `updateDeliverableStatus()`
  - 後端端點: `GET/PUT /contracts/{contract_id}`, `POST /deliverables`, `GET /deliverables/contract/{contract_id}`, `PATCH /deliverables/{deliverable_id}/status`

- 聊天室列表
  - 路徑: `/messages/rooms`
  - 元件: `src/views/chat/ChatRoomsView.vue`
  - 前端 API: `getMyChatRooms()` → `GET /messages/rooms`

- 聊天室 (聊天室視窗)
  - 路徑: `/messages/rooms/:roomId`
  - 元件: `src/views/chat/ChatRoomView.vue`
  - 前端 API & WS:
    - `getMessages(roomId)` → `GET /messages/{room_id}/messages`
    - `getOrCreateProjectChatRoom(projectId)` → `GET /messages/rooms/project/{project_id}`
    - `getOrCreateContractChatRoom(contractId)` → `GET /messages/rooms/contract/{contract_id}`
    - WebSocket endpoint: `ws://{host}/messages/ws/{room_id}/{user_id}` (用於即時訊息)

- 通知列表
  - 路徑: `/notifications`
  - 元件: `src/views/notifications/NotificationsView.vue`
  - 前端 API: `getNotifications()`, `markNotificationRead()`, `markAllNotificationsRead()`, `deleteNotification()`
  - 後端端點: `GET /messages/notifications`, `PATCH /messages/notifications/{id}/read`, `PATCH /messages/notifications/read-all`, `DELETE /messages/notifications/{id}`


二、後端主要路由檔（概要）

- `auth_router.py` (prefix `/auth`)：
  - `POST /auth/register`
  - `POST /auth/token`

- `profile_router.py` (prefix `/profiles`)：
  - `GET /profiles/me`, `POST /profiles/me`, `PUT /profiles/me`, `PUT /profiles/freelancer/skills`

- `skill_tag_router.py` (prefix `/skill-tags`)：
  - `GET /skill-tags`, `POST /skill-tags`

- `project_router.py` (prefix `/projects`)：
  - `POST /projects`, `GET /projects/my`, `GET /projects`, `GET /projects/{id}`, `PUT /projects/{id}`
  - proposals sub-router: `POST /projects/{id}/proposals`, `GET /projects/{id}/proposals`, `PATCH /proposals/{id}/status`, `DELETE /proposals/{id}`

- `contract_router.py` (prefix `/contracts`)：
  - `POST /contracts`, `GET /contracts/my`, `GET /contracts/{id}`, `PUT /contracts/{id}`, `PATCH /contracts/{id}/status`
  - deliverables (prefix `/deliverables`): `POST /deliverables`, `GET /deliverables/contract/{contract_id}`, `PATCH /deliverables/{deliverable_id}/status`

- `message_router.py` (prefix `/messages`)：
  - Chat rooms: `POST /messages/rooms`, `GET /messages/rooms`, `GET /messages/rooms/project/{project_id}`, `GET /messages/rooms/contract/{contract_id}`
  - Messages: `GET /messages/{room_id}/messages`
  - WebSocket: `ws://.../messages/ws/{room_id}/{user_id}`
  - Notifications: `GET /messages/notifications`, `PATCH /messages/notifications/{id}/read`, `PATCH /messages/notifications/read-all`, `DELETE /messages/notifications/{id}`

- `recommendation_router.py` (prefix `/recommendations`)：
  - `GET /recommendations/jobs`, `GET /recommendations/freelancers`


三、重要注意事項（需修正或驗證）

1. WebSocket 環境變數不一致（高優先）
   - `ChatRoomView.vue` 使用 `process.env.VUE_APP_API_URL || window.location.origin` 作為 `serverUrl`。
   - 專案其他部分與 Vite 慣例使用 `import.meta.env.VITE_API_URL`，且 `src/config/env.js` 提供 `API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'`。
   - 建議：統一使用 `API_BASE_URL`（由 `src/config/env.js` 匯出），並在 `socketService.connect()` 或 `ChatRoomView.vue` 使用它，確保 WS 連線指向後端 (例如 `ws://localhost:8000/messages/ws/...`)。

2. HTTP client (axios) 匯出/匯入一致性
   - 已建議並套用：在 `src/api/http.js` 同時 `export default http` 與 `export const httpClient = http`，以容忍兩種 import 方式。

3. 種子資料
   - 已新增/修正 `scripts/seed_all_users.py`，目前可一次建立完整測試資料（users/projects/proposals/contracts/...），可用來驗證前端功能。


四、建議的驗證步驟（手動）

1. 啟動後端：
```bash
cd Freelancer_Match_backend
python -m uvicorn app.main:app --reload --port 8000
```

2. 啟動前端：
```bash
cd Freelancer_Match_Frontend
pnpm install
pnpm dev
```

3. 開啟瀏覽器（例如 http://localhost:5175 或 Vite 顯示的 Local URL），使用測試帳號登入（例如 `alice.dev@example.com` / `password123`）。

4. 驗證頁面：
- `/my-contracts`：應顯示合約清單
- `/messages/rooms` 與 `/messages/rooms/:roomId`：應能取得聊天室清單與訊息；若即時訊息無法連線，打開 DevTools → Network → 檢查 WS 連線 URL 是否指向 `localhost:8000`（若不是，請修正 env 設定）
- `/notifications`：應顯示通知並支援標記為已讀/刪除
- `/profile`、`/projects`：檢查 CRUD 流程


五、檔案已建立
- 文件已儲存為： `router,api.md`（位於工作目錄根目錄）


如需我直接：
- 1) 自動修改 `ChatRoomView.vue` 或 `socketService.js`（推薦將預設改為 `API_BASE_URL`），或
- 2) 啟動前後端並逐頁自動驗證（我可以在 workspace 中執行），
請回覆要我執行哪一項（修改 A 或 B，或讓我直接跑驗證）。
