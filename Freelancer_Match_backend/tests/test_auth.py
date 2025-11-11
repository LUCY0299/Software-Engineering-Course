import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_register(client, test_db):
    """測試用戶註冊"""
    response = await client.post("/auth/register", json={
        "email": "test@example.com",
        "password": "password123",
        "role": "Freelancer"
    })
    assert response.status_code == 201
    assert response.json()["email"] == "test@example.com"
    assert response.json()["role"] == "Freelancer"

@pytest.mark.asyncio
async def test_register_duplicate_email(client, test_db):
    """測試重複註冊相同 email"""
    # 第一次註冊
    await client.post("/auth/register", json={
        "email": "test@example.com",
        "password": "password123",
        "role": "Freelancer"
    })
    
    # 第二次嘗試註冊相同 email
    response = await client.post("/auth/register", json={
        "email": "test@example.com",
        "password": "password456",
        "role": "Employer"
    })
    assert response.status_code == 400

@pytest.mark.asyncio
async def test_login(client, test_db):
    """測試用戶登入"""
    # 先註冊
    await client.post("/auth/register", json={
        "email": "test@example.com",
        "password": "password123",
        "role": "Freelancer"
    })
    
    # 登入
    response = await client.post("/auth/token", data={
        "username": "test@example.com",
        "password": "password123"
    })
    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"

@pytest.mark.asyncio
async def test_login_invalid_credentials(client, test_db):
    """測試無效憑證登入"""
    response = await client.post("/auth/token", data={
        "username": "nonexistent@example.com",
        "password": "wrongpassword"
    })
    assert response.status_code == 401
