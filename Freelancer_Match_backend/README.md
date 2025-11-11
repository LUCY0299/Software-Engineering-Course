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
