# Sprint 1 Setup & Run Guide

## Prerequisites
- Python 3.11+
- Node.js 18+
- MySQL 8.0+
- pnpm (or npm)

## Backend Setup

### 1. Create Virtual Environment
```bash
cd Freelancer_Match_backend
python -m venv venv

# Activate (Windows)
.\venv\Scripts\activate

# Activate (Mac/Linux)
source venv/bin/activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Database
Create `.env` file:
```
DATABASE_URL=mysql+aiomysql://root:password@localhost:3306/freelancer_match
JWT_SECRET_KEY=your-secret-key-here
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
ENVIRONMENT=development
```

Create MySQL database:
```sql
CREATE DATABASE freelancer_match CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 4. Run Backend
```bash
uvicorn app.main:app --reload
```

Backend will be available at: `http://localhost:8000`

API Documentation: `http://localhost:8000/docs`

### 5. Seed Default Skills (Optional)
```bash
python -m scripts.seed_skills
```

## Frontend Setup

### 1. Install Dependencies
```bash
cd Freelancer_Match_Frontend
pnpm install
# or: npm install
```

### 2. Configure Environment
Create `.env.local`:
```
VITE_API_URL=http://localhost:8000
```

### 3. Run Frontend
```bash
pnpm dev
# or: npm run dev
```

Frontend will open at: `http://localhost:5173`

## Testing the Application

### Quick Test Flow
1. Go to `http://localhost:5173`
2. Click "Register" and create account (email: test@example.com, password: Test123)
3. Choose role (Freelancer or Employer)
4. Login with credentials
5. Click "View Profile" then "Create Profile"
6. Fill in profile information
7. For Freelancers: Add skills from autocomplete list
8. Submit and view profile

### API Testing
Use Postman or curl to test endpoints:

**Register:**
```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"Test123","role":"Freelancer"}'
```

**Login:**
```bash
curl -X POST http://localhost:8000/auth/token \
  -d "username=test@example.com&password=Test123"
```

**Get Profile:**
```bash
curl -X GET http://localhost:8000/profiles/me \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## Acceptance Criteria Status

### Story 1.1: Project Scaffolding
- ✅ Vue.js Frontend created with Vite
- ✅ FastAPI Backend created
- ✅ Hello World endpoints working
- ✅ ESLint configured (frontend)
- ✅ Pytest structure in place (backend)

### Story 1.2: User Registration & Authentication
- ✅ POST /auth/register endpoint
- ✅ Passwords hashed with bcrypt
- ✅ POST /auth/token endpoint returns JWT
- ✅ Registration form on frontend
- ✅ Login form on frontend
- ✅ JWT stored in Pinia authStore
- ✅ Axios interceptor sends JWT in Authorization header

### Story 1.3: User Profile Creation & Viewing
- ✅ POST /profiles/me endpoint for profile creation
- ✅ GET /profiles/me endpoint for profile retrieval
- ✅ Frontend profile creation page
- ✅ Frontend profile viewing page
- ✅ Profile form includes all fields (full_name, bio, company_name, etc.)

### Story 1.4: Freelancer Skill Management
- ✅ PUT /profiles/freelancer/skills endpoint
- ✅ Backend handles skill tag creation/linking
- ✅ Frontend skill management UI with autocomplete
- ✅ Skills visible on profile page

## Troubleshooting

### Database Connection Error
- Check MySQL is running
- Verify DATABASE_URL in .env
- Ensure database exists

### CORS Error
- Backend CORS is configured to allow all origins
- Check API_URL in frontend .env matches backend URL

### JWT Token Invalid
- Regenerate JWT_SECRET_KEY
- Clear browser localStorage (access_token)
- Re-login

## Next Steps
1. Run comprehensive tests
2. Set up CI/CD pipeline
3. Deploy to staging environment
4. Begin Sprint 2 development
