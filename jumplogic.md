# 專案跳轉邏輯

本文檔整理了 `Freelancer_Match_Frontend` 專案中的所有頁面跳轉邏輯。

## App.vue (主導航欄)

- **Logo**:
  - `<router-link to="/">` -> 跳轉至首頁 (`/`)。
- **未登入狀態**:
  - **Login 按鈕**: `<router-link to="/login">` -> 跳轉至登入頁 (`/login`)。
  - **Register 按鈕**: `<router-link to="/register">` -> 跳轉至註冊頁 (`/register`)。
- **已登入 (自由工作者)**:
  - **Browse Projects 按鈕**: `<router-link to="/projects">` -> 跳轉至專案列表頁 (`/projects`)。
  - **Job Recommendations 按鈕**: `<router-link to="/recommendations/jobs">` -> 跳轉至工作推薦頁 (`/recommendations/jobs`)。
- **已登入 (雇主)**:
  - **My Projects 按鈕**: `<router-link to="/my-projects">` -> 跳轉至我的專案頁 (`/my-projects`)。
  - **Freelancer Recommendations 按鈕**: `<router-link to="/recommendations/freelancers">` -> 跳轉至自由工作者推薦頁 (`/recommendations/freelancers`)。
  - **+ Create Project 按鈕**: `<router-link to="/projects/create">` -> 跳轉至建立專案頁 (`/projects/create`)。
- **已登入 (通用)**:
  - **Contracts 按鈕**: `<router-link to="/my-contracts">` -> 跳轉至我的合約頁 (`/my-contracts`)。
  - **Messages 按鈕**: `<router-link to="/messages/rooms">` -> 跳轉至訊息中心 (`/messages/rooms`)。
  - **Notifications 按鈕**: `<router-link to="/notifications">` -> 跳轉至通知中心 (`/notifications`)。
  - **Logout 按鈕**: `@click="logout"` -> 執行登出邏輯後，`router.push('/login')` -> 跳轉至登入頁 (`/login`)。

## components/NotificationBell.vue (通知鈴鐺)

- **點擊通知項目**: `@click="handleNotificationClick(notification)"` -> 如果通知包含 `link_url`，則 `router.push(notification.link_url)` -> 跳轉至通知指定的頁面。

## views/HomeView.vue (首頁)

- **未登入狀態**:
  - **Login 按鈕**: `<router-link to="/login">` -> 跳轉至登入頁 (`/login`)。
  - **Register 按鈕**: `<router-link to="/register">` -> 跳轉至註冊頁 (`/register`)。
- **已登入狀態**:
  - **View Profile 按鈕**: `<router-link to="/profile">` -> 跳轉至個人資料頁 (`/profile`)。
  - **Edit Profile 按鈕**: `<router-link to="/profile/edit">` -> 跳轉至編輯個人資料頁 (`/profile/edit`)。

## views/auth/LoginView.vue (登入頁)

- **連結**: `Don't have an account? <router-link to="/register">` -> 跳轉至註冊頁 (`/register`)。
- **表單提交**: `handleLogin` 成功後 `router.push('/')` -> 跳轉至首頁 (`/`)。

## views/auth/RegisterView.vue (註冊頁)

- **連結**: `Already have an account? <router-link to="/login">` -> 跳轉至登入頁 (`/login`)。
- **表單提交**: `handleRegister` 成功後 `router.push('/login')` -> 跳轉至登入頁 (`/login`)。

## views/chat/ChatRoomView.vue (聊天室)

- **返回按鈕**: `@click="goBack"` -> `router.back()` -> 返回上一頁。

## views/chat/ChatRoomsView.vue (聊天室列表)

- **點擊對話卡片**: `@click="openRoom(room)"` -> `router.push({ name: 'ChatRoom', ... })` -> 根據房間類型（專案或合約）跳轉至對應的聊天室頁面 (`/messages/rooms/:roomId`)。

## views/contract/ContractDetailView.vue (合約詳情)

- **返回按鈕**: `<router-link to="/my-contracts">` -> 跳轉至我的合約列表 (`/my-contracts`)。

## views/contract/CreateContractView.vue (建立合約)

- **表單提交**: `handleSubmit` 成功後 `router.push('/my-contracts')` -> 跳轉至我的合約列表 (`/my-contracts`)。
- **返回按鈕**: `<router-link to="/my-projects">` -> 跳轉至我的專案列表 (`/my-projects`)。

## views/contract/MyContractsView.vue (我的合約)

- **查看詳情按鈕**: `@click.stop="viewDetails(contract)"` -> `router.push('/contracts/:contractId')` -> 跳轉至合約詳情頁。
- **查看交付物按鈕 (Modal內)**: `@click="viewDeliverables"` -> `router.push('/contracts/:contractId/deliverables')` -> 跳轉至交付物頁面。

## views/notifications/NotificationsView.vue (通知中心)

- **點擊通知**: `@click="openDetailsModal(notification)"` -> `router.push(notification.link_url)` -> 在 Modal 中點擊「前往相關頁面」時，跳轉至通知指定的頁面。

## views/profile/EditProfileView.vue (編輯個人資料)

- **表單提交**: `handleSubmit` 成功後 `router.push('/profile')` -> 跳轉至個人資料頁 (`/profile`)。
- **返回按鈕**: `<router-link to="/profile">` -> 跳轉至個人資料頁 (`/profile`)。

## views/profile/ProfileView.vue (個人資料)

- **編輯按鈕**: `<router-link to="/profile/edit">` -> 跳轉至編輯個人資料頁 (`/profile/edit`)。

## views/project/CreateProjectView.vue (建立專案)

- **表單提交**: `handleSubmit` 成功後 `router.push('/my-projects')` -> 跳轉至我的專案列表 (`/my-projects`)。
- **返回按鈕**: `<router-link to="/my-projects">` -> 跳轉至我的專案列表 (`/my-projects`)。

## views/project/MyProjectsView.vue (我的專案)

- **建立新專案按鈕**: `<router-link to="/projects/create">` -> 跳轉至建立專案頁 (`/projects/create`)。
- **查看專案按鈕**: `<router-link :to="/projects/:projectId">` -> 跳轉至專案詳情頁。
- **建立合約按鈕 (Modal內)**: `<router-link :to="/contracts/create/:projectId?proposalId=...">` -> 跳轉至建立合約頁面，並帶上專案ID和提案ID。

## views/project/ProjectsView.vue (專案列表)

- **點擊專案卡片**: `@click="goToProject(project.project_id)"` -> `router.push('/projects/:projectId')` -> 跳轉至專案詳情頁。

## views/recommendations/FreelancerRecommendationsView.vue (推薦自由工作者)

- **查看檔案按鈕**: `@click="viewProfile(freelancer)"` -> `router.push('/profile/:freelancerId')` -> 跳轉至該自由工作者的個人資料頁。

## views/recommendations/JobRecommendationsView.vue (推薦工作)

- **點擊推薦卡片**: `@click="viewProjectDetails(rec.project)"` -> `router.push('/projects/:projectId')` -> 跳轉至專案詳情頁。
- **查看詳情按鈕**: `@click.stop="viewProject(rec.project)"` -> `router.push('/projects/:projectId')` -> 跳轉至專案詳情頁。
