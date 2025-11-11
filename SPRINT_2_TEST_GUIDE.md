# Sprint 2 Quick Test Guide

## 環境設置

### 1. 後端啟動
```bash
cd Freelancer_Match_backend
python -m pip install -r requirements.txt
# 配置 .env 文件
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 2. 前端啟動
```bash
cd Freelancer_Match_Frontend
pnpm install
pnpm dev
```

---

## 完整工作流測試

### 用戶 A: 僱主

#### 1. 註冊
- 訪問: `http://localhost:5173/register`
- 郵箱: `employer1@example.com`
- 密碼: `password123`
- 角色: **Employer** ✅
- 點擊「Register」
- **預期**: 重定向到首頁，頂部導航顯示「My Projects」和「+ Create Project」

#### 2. 完成個人檔案
- 點擊導航欄「Profile」
- 填寫公司名稱、描述
- 點擊「Save」
- **預期**: 成功提示

#### 3. 建立專案 1
- 點擊「+ Create Project」
- **填寫以下內容**:
  - 標題: `Build a React Dashboard`
  - 描述: `需要開發一個現代化的 React 儀表板，包含圖表和實時數據`
  - 預算: `2500`
  - 預算類型: `Fixed Price`
  - 工作類型: `Remote`
  - 位置: `Taipei, Taiwan`
  - 截止日期: `2025-12-31`
  - 必需技能: 
    - 輸入 `React` + Enter
    - 輸入 `TypeScript` + Enter
    - 輸入 `REST API` + Enter
- 點擊「Post Project」
- **預期**: 重定向到「My Projects」頁面，新專案顯示在列表中

#### 4. 建立專案 2
- 重複上述過程，建立不同的專案
- 例如: `Mobile App Development`, `Python Backend Service` 等

#### 5. 查看我的專案
- 點擊「My Projects」
- **驗證**:
  - [ ] 顯示所有已發布的專案
  - [ ] 顯示每個專案的狀態 (招募中)
  - [ ] 顯示提案計數 (初始應為 0)
  - [ ] 能點擊「View Proposals」按鈕

#### 6. 查看提案 (稍後會有)
- 目前應沒有提案
- **預期**: 模態窗口顯示空列表

---

### 用戶 B: 自由工作者

#### 1. 註冊
- 訪問: `http://localhost:5173/register`
- 郵箱: `freelancer1@example.com`
- 密碼: `password123`
- 角色: **Freelancer** ✅
- 點擊「Register」
- **預期**: 重定向到首頁，頂部導航顯示「Browse Projects」

#### 2. 完成個人檔案
- 點擊導航欄「Profile」
- 填寫個人描述、經驗年數、時薪率
- 添加技能:
  - 搜尋並選擇 `React`
  - 搜尋並選擇 `TypeScript`
  - 搜尋並選擇 `REST API`
- 點擊「Save」
- **預期**: 成功提示

#### 3. 瀏覽專案
- 點擊「Browse Projects」
- **驗證**:
  - [ ] 看到僱主 A 建立的所有專案
  - [ ] 專案卡片顯示標題、預算、截止日期
  - [ ] 可以搜尋專案
  - [ ] 可以篩選專案狀態
  - [ ] 分頁按鈕正常工作

#### 4. 查看專案詳情 - 專案 1
- 點擊第一個專案 `Build a React Dashboard`
- **驗證**:
  - [ ] 顯示完整的專案描述
  - [ ] 顯示預算和工作類型
  - [ ] 顯示截止日期
  - [ ] 顯示必需技能 (React, TypeScript, REST API)
  - [ ] 右側邊欄有「Submit Proposal」表單

#### 5. 提交提案 1
- 在專案詳情頁面側邊欄，填寫提案表單:
  - 求職信: `我是一位有 5 年 React 開發經驗的開發者。我很感興趣這個專案，能在 2 週內完成。`
  - 建議費率: `50` (每小時或固定價格)
  - 預估工作時間: `2 weeks`
- 點擊「Submit Proposal」
- **預期**: 成功提示，表單清空

#### 6. 提交同一專案的第二個提案
- 在相同的專案詳情頁面，嘗試再次提交提案
- **預期**: 錯誤提示 `"You have already submitted a proposal for this project"`

#### 7. 提交不同專案的提案
- 點擊「Browse Projects」
- 選擇另一個專案
- 提交提案
- **預期**: 成功

#### 8. 撤回提案 (如果需要)
- 在提案表單旁邊應有「Withdraw」按鈕 (可選)
- 點擊撤回
- **預期**: 提案被刪除，可以重新提交

---

### 用戶 A: 僱主 - 查看提案

#### 1. 登出自由工作者，重新登入僱主帳戶
- 點擊「Logout」
- 登入: `employer1@example.com` / `password123`

#### 2. 查看我的專案
- 點擊「My Projects」

#### 3. 查看收到的提案
- 點擊某個專案的「View Proposals」按鈕
- **驗證**:
  - [ ] 模態窗口打開
  - [ ] 顯示自由工作者郵箱
  - [ ] 顯示提案計數已更新
  - [ ] 顯示求職信
  - [ ] 顯示建議費率
  - [ ] 顯示預估工作時間
  - [ ] 顯示提案建立時間

#### 4. 接受提案
- 在提案列表中，點擊「Accept」按鈕
- **預期**: 
  - [ ] 提案狀態變為「已接受」(綠色)
  - [ ] 自動刷新列表

#### 5. 拒絕提案
- 在另一個提案上，點擊「Reject」按鈕
- **預期**: 
  - [ ] 提案狀態變為「已拒絕」(紅色)
  - [ ] 自動刷新列表

---

## API 端點驗證 (使用 Postman/curl)

### 公開端點

```bash
# 獲取所有技能標籤
curl http://localhost:8000/skill-tags

# 根路由
curl http://localhost:8000/
```

### 認證端點

```bash
# 1. 註冊僱主
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "employer2@example.com",
    "password": "password123",
    "role": "Employer"
  }'

# 2. 獲取 token
curl -X POST http://localhost:8000/auth/token \
  -H "Content-Type: application/json" \
  -d '{
    "email": "employer2@example.com",
    "password": "password123"
  }'

# 複製返回的 access_token，用於以下請求的 Authorization 頭
```

### 專案端點 (需要 JWT token)

```bash
TOKEN="your_access_token_here"

# 1. 建立專案
curl -X POST http://localhost:8000/projects \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "title": "API Test Project",
    "description": "This is a test project",
    "budget": 1000.00,
    "budget_type": "固定價格",
    "work_type": "remote",
    "location": "Test City",
    "required_skills": ["React", "Node.js"],
    "deadline": "2025-12-31T23:59:59"
  }'

# 2. 獲取我的專案
curl http://localhost:8000/projects/my \
  -H "Authorization: Bearer $TOKEN"

# 3. 獲取所有可用專案 (自由工作者)
curl http://localhost:8000/projects \
  -H "Authorization: Bearer $TOKEN"

# 4. 獲取專案詳情
curl http://localhost:8000/projects/{project_id} \
  -H "Authorization: Bearer $TOKEN"

# 5. 更新專案
curl -X PUT http://localhost:8000/projects/{project_id} \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "title": "Updated Title",
    "status": "已關閉"
  }'
```

### 提案端點 (需要 JWT token)

```bash
# 1. 提交提案
curl -X POST http://localhost:8000/projects/{project_id}/proposals \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "cover_letter": "I am interested in this project",
    "proposed_rate": 50.00,
    "estimated_duration": "2 weeks"
  }'

# 2. 獲取專案的所有提案
curl http://localhost:8000/projects/{project_id}/proposals \
  -H "Authorization: Bearer $TOKEN"

# 3. 更新提案狀態
curl -X PATCH http://localhost:8000/proposals/{proposal_id}/status \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "status": "已接受"
  }'

# 4. 撤回提案
curl -X DELETE http://localhost:8000/proposals/{proposal_id} \
  -H "Authorization: Bearer $TOKEN"
```

---

## 故障排查

### 問題 1: 「Only freelancers can browse projects」錯誤
**原因**: 使用僱主帳戶嘗試瀏覽專案
**解決**: 登出，使用自由工作者帳戶登入

### 問題 2: 「You have already submitted a proposal」錯誤
**原因**: 嘗試為同一專案提交第二個提案
**解決**: 撤回第一個提案或選擇另一個專案

### 問題 3: 提案不顯示在列表中
**原因**: 可能未刷新頁面，或者提案屬於不同的專案
**解決**: 刷新頁面，或點擊「View Proposals」重新加載

### 問題 4: 登入後收到 401 錯誤
**原因**: JWT token 過期或無效
**解決**: 登出並重新登入

### 問題 5: CORS 錯誤
**原因**: 前端和後端的 URL 不匹配
**解決**: 檢查 `Freelancer_Match_Frontend/src/config/env.js` 中的 `API_BASE_URL`

---

## 預期測試結果

✅ **所有功能應正常工作**:
- 僱主可以建立多個專案
- 自由工作者可以查看所有專案
- 自由工作者可以為每個專案提交一個提案
- 僱主可以查看和管理所有提案
- 所有狀態更新都是實時的
- 錯誤訊息清晰明確

❌ **已知限制**:
- 文件上傳暫不支持
- 沒有即時通知系統
- 沒有消息系統

---

## 成功指標

標記完成下列項目代表 Sprint 2 已成功完成:

- [ ] 用戶 A (僱主) 可以註冊並登入
- [ ] 用戶 A 可以發布至少 3 個不同的專案
- [ ] 用戶 B (自由工作者) 可以註冊並登入
- [ ] 用戶 B 可以看到所有用戶 A 的專案
- [ ] 用戶 B 可以為不同的專案提交提案
- [ ] 用戶 B 無法為同一專案提交第二個提案
- [ ] 用戶 A 可以查看收到的所有提案
- [ ] 用戶 A 可以接受或拒絕提案
- [ ] 所有狀態變更都正確反映在 UI 中
- [ ] 沒有 JavaScript 控制台錯誤

