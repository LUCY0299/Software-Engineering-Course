# Freelancer Match Backend

FastAPI 後端應用程式，提供用戶認證、profile 管理和技能管理的 API。

## 安裝

```bash
pip install -r requirements.txt
```

## 運行

```bash
uvicorn app.main:app --reload
```

## API 端點

### 認證
- `POST /auth/register` - 用戶註冊
- `POST /auth/token` - 用戶登入

### Profile
- `GET /profiles/me` - 取得當前用戶 profile
- `POST /profiles/me` - 建立當前用戶 profile
- `PUT /profiles/me` - 更新當前用戶 profile
- `PUT /profiles/freelancer/skills` - 更新自由工作者技能

## 測試

```bash
pytest tests/
```

每個用戶現在都有：

Alice.dev@example.com: 3 個合約
Bob.design@example.com: 3 個合約
Charlie.mobile@example.com: 3 個合約
所有雇主: 3 個合約
所有自由工作者: 3 個合約
🧪 測試步驟
登入: 使用以下帳戶

或任意 Freelancer/Employer 帳號

查看我的合約: 現在應該顯示 3 個合約清單 ✓

點擊合約: 應該顯示合約詳情和狀態篩選

📝 測試帳號
自由工作者:

alice.dev@example.com
bob.design@example.com
charlie.mobile@example.com

雇主:

startup1@company.com
startup2@company.com
techcorp@company.com
密碼: password123