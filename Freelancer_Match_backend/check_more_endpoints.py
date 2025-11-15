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
    return token


def get(path, token):
    url = f"{API}{path}"
    headers = {"Authorization": f"Bearer {token}"}
    with httpx.Client(timeout=15.0) as client:
        r = client.get(url, headers=headers)
    print(f"GET {path} -> {r.status_code}")
    try:
        j = r.json()
    except Exception:
        j = r.text
    if isinstance(j, list):
        print(f"  items: {len(j)}")
        if j:
            print(f"  sample[0]: {j[0]}")
    elif isinstance(j, dict):
        print(f"  keys: {list(j.keys())}")
        # print small keys
    else:
        print(str(j)[:200])
    print()
    return r


def main():
    token = login()
    if not token:
        sys.exit(1)
    # profile
    get('/profiles/me', token)
    # projects
    get('/projects', token)
    get('/projects/my', token)
    # recommendations
    get('/recommendations/jobs', token)
    get('/recommendations/freelancers', token)

if __name__ == '__main__':
    main()
