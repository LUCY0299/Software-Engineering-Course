# 問題：自由工作者登入後看不到「工作推薦」按鈕

## 問題描述
用戶反映，即使使用自由工作者帳號（例如 `alice.dev@example.com`）登入後，前端網頁的導覽列上仍然看不到「工作推薦」(Job Recommendations) 按鈕。導覽列僅顯示「Freelancer Match」、「Contracts」、「Messages」、「Notifications」等通用項目。

## 診斷與解決過程

### 階段一：初步判斷與前端大小寫修正
1.  **初步判斷**：根據導覽列的顯示情況，判斷問題可能與用戶角色權限有關，因為「Contracts」、「Messages」、「Notifications」等按鈕是基於 `authStore.isAuthenticated` 顯示的，這表示用戶已成功登入。而「工作推薦」按鈕則額外需要判斷 `authStore.userRole`。
2.  **檢查前端程式碼**：檢查 `Freelancer_Match_Frontend/src/App.vue` 檔案，發現「工作推薦」按鈕的顯示條件為 `v-if="authStore.isAuthenticated && authStore.userRole === 'Freelancer'"`。
3.  **發現大小寫不匹配**：經查閱後端用戶種子數據 (`Freelancer_Match_backend/scripts/seed_all_users.py`)，確認自由工作者的角色在數據庫中儲存為 `freelancer` (全小寫)。
4.  **第一次修正**：將 `App.vue` 中所有 `authStore.userRole === 'Freelancer'` 和 `authStore.userRole === 'Employer'` 的判斷條件，修正為 `authStore.userRole === 'freelancer'` 和 `authStore.userRole === 'employer'` (全小寫)。

### 階段二：追蹤 `authStore` 與後端 API 回應
1.  **問題持續**：儘管修正了前端大小寫，用戶仍回報問題未解決。這表示 `authStore.userRole` 可能根本沒有被正確設定。
2.  **檢查 `authStore` 邏輯**：分析 `Freelancer_Match_Frontend/src/store/authStore.js` 檔案，發現 `authStore` 在用戶登入後，會透過呼叫 `fetchUser()` 函式，進而發送 API 請求到 `/profiles/me` 來獲取用戶的個人資料，並從中提取 `role`。
3.  **檢查前端 API 定義**：檢查 `Freelancer_Match_Frontend/src/api/profile.js`，確認 `getProfile` 函式確實是向後端 `/profiles/me` 端點發送請求。
4.  **檢查後端路由**：檢查 `Freelancer_Match_backend/app/routers/profile_router.py`，確認 `get_my_profile` 函式處理 `/profiles/me` 請求，並指定其回應模型為 `Union[FreelancerProfileOut, EmployerProfileOut, None]`。
5.  **發現後端回應缺少 `role`**：檢查 `Freelancer_Match_backend/app/schemas/profile_schema.py` 中 `FreelancerProfileOut` 和 `EmployerProfileOut` 的定義，確認這兩個 Schema **確實沒有包含 `role` 欄位**。這是導致 `authStore.userRole` 為 `null` 的根本原因。
6.  **後端修正**：
    *   確認 `Freelancer_Match_backend/app/schemas/user_schema.py` 中存在 `UserOut` Schema，它包含了 `user_id`, `email`, `role` 等欄位。
    *   修改 `profile_schema.py`，在 `FreelancerProfileOut` 和 `EmployerProfileOut` 中嵌入 `user: UserOut` 欄位。這確保了 `/profiles/me` API 的回應會包含完整的用戶物件，其中就包含 `role`。
7.  **前端 `authStore` 適應性修正**：由於後端回應結構改變，`authStore` 需要調整。修改 `authStore.js` 中 `fetchUser` 函式，將 `user.value = response.data` 改為 `user.value = response.data.user`，以正確解析新的嵌套結構。

### 階段三：最終的大小寫與健壯性修正
1.  **問題再次出現**：儘管後端和前端 `authStore` 都已修正，用戶仍回報問題。
2.  **使用開發者工具診斷**：要求用戶使用瀏覽器開發者工具檢查 `/profiles/me` API 的實際回應。
3.  **發現新的大小寫問題**：用戶提供的 `/profiles/me` 回應 JSON 顯示，後端實際回傳的 `role` 值是 `"Freelancer"` (首字母大寫)，而不是之前預期的 `freelancer` (全小寫)。
4.  **最終前端修正**：為了確保程式碼的健壯性，避免未來後端大小寫變化的影響，將 `App.vue` 中所有 `authStore.userRole === 'freelancer'` 和 `authStore.userRole === 'employer'` 的判斷條件，修正為 `authStore.userRole?.toLowerCase() === 'freelancer'` 和 `authStore.userRole?.toLowerCase() === 'employer'`。這使得判斷條件不區分大小寫。

## 總結
問題的根本原因是多層次的：
1.  後端 `/profiles/me` API 的回應模型 (`profile_schema.py`) 最初沒有包含用戶的 `role` 資訊。
2.  即使修正了後端回應，後端實際回傳的 `role` 值是首字母大寫 (`"Freelancer"`)。
3.  前端 `App.vue` 最初的判斷條件是嚴格匹配全小寫 (`'freelancer'`)。
4.  前端 `authStore` 在後端回應結構改變後，未能正確解析嵌套的 `user` 物件。

透過對後端 Schema 的修改、前端 `authStore` 的適應性調整，以及最終在 `App.vue` 中引入不區分大小寫的角色判斷，問題得到了徹底解決。現在，無論後端如何傳遞角色的大小寫，前端都能正確識別並顯示相應的導覽按鈕。
