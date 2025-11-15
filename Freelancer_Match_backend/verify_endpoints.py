"""
Simple verification script to:
- login (POST /auth/token)
- GET /contracts/my
- GET /messages/rooms
- GET messages for the first room
- GET /messages/notifications

Run: python verify_endpoints.py
"""
import sys
import httpx

API = "http://localhost:8000"
USERNAME = "alice.dev@example.com"
PASSWORD = "password123"

def login():
    url = f"{API}/auth/token"
    data = {"username": USERNAME, "password": PASSWORD}
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    with httpx.Client(timeout=10.0) as client:
        r = client.post(url, data=data, headers=headers)
    if r.status_code != 200:
        print(f"LOGIN FAILED: {r.status_code} - {r.text}")
        return None
    token = r.json().get("access_token")
    print("Login OK, got token length:", len(token) if token else 0)
    return token


def call_get(path, token):
    url = f"{API}{path}"
    headers = {"Authorization": f"Bearer {token}"}
    with httpx.Client(timeout=15.0) as client:
        r = client.get(url, headers=headers)
    return r


def main():
    token = login()
    if not token:
        sys.exit(1)

    endpoints = [
        ("/contracts/my", "My Contracts"),
        ("/messages/rooms", "Chat Rooms"),
        ("/messages/notifications", "Notifications"),
    ]

    results = {}
    for path, name in endpoints:
        r = call_get(path, token)
        print(f"GET {path} -> {r.status_code}")
        try:
            j = r.json()
        except Exception:
            j = r.text
        results[name] = (r.status_code, j)

    # If we have rooms, fetch messages of first
    rooms = results.get("Chat Rooms", (None, []))[1]
    first_room_id = None
    if isinstance(rooms, list) and rooms:
        first_room = rooms[0]
        first_room_id = first_room.get("id") or first_room.get("room_id") or first_room.get("id")
        print("First room id candidate:", first_room_id)
    else:
        print("No rooms found or unexpected format:", type(rooms))

    if first_room_id:
        r = call_get(f"/messages/{first_room_id}/messages", token)
        print(f"GET /messages/{first_room_id}/messages -> {r.status_code}")
        try:
            m = r.json()
        except Exception:
            m = r.text
        results[f"Messages for {first_room_id}"] = (r.status_code, m)

    print("\n--- Summary ---")
    for k, v in results.items():
        status, body = v
        print(f"{k}: status={status} | body-type={type(body)}")
        # Print small preview
        if isinstance(body, list):
            print(f"  items: {len(body)}")
            if len(body) > 0:
                print("  sample:", body[0])
        elif isinstance(body, dict):
            print("  keys:", list(body.keys())[:10])
        else:
            print("  body:", str(body)[:200])

if __name__ == '__main__':
    main()
