# Sprint 1: Foundation & User Core

This sprint focuses on establishing the foundational elements of the platform. It includes setting up the project structure, implementing user authentication, and allowing users to create and manage their core profiles.

---

## Dev Agent Record

### Status: In Development

### Agent Model Used
- James (Dev Agent)

### Tasks Completed
- [x] Task 1.1: Create backend project structure with FastAPI
- [x] Task 1.2: Create frontend project structure with Vue 3 + Vite
- [x] Task 1.3: Implement user authentication (register/login)
- [x] Task 1.4: Implement profile management endpoints
- [x] Task 1.5: Implement skill management endpoints and autocomplete UI
- [ ] Task 1.6: Run all tests and validations
- [ ] Task 1.7: Update story to Ready for Review

### File List
#### Backend (`Freelancer_Match_backend/`)
- `app/main.py` - Main FastAPI application
- `app/core/config.py` - Configuration settings
- `app/core/database.py` - Database setup
- `app/core/security.py` - JWT and password hashing
- `app/core/deps.py` - Dependency injection
- `app/models/user.py` - User model
- `app/models/profile.py` - Profile models
- `app/models/skill.py` - Skill models
- `app/routers/auth_router.py` - Authentication routes
- `app/routers/profile_router.py` - Profile routes
- `app/routers/skill_tag_router.py` - Skill tag routes
- `app/services/auth_service.py` - Authentication service
- `app/services/profile_service.py` - Profile service
- `app/schemas/user_schema.py` - User schemas
- `app/schemas/profile_schema.py` - Profile schemas
- `scripts/seed_skills.py` - Seed default skill tags
- `tests/conftest.py` - Test configuration
- `tests/test_auth.py` - Authentication tests
- `requirements.txt` - Dependencies
- `README.md` - Documentation

#### Frontend (`Freelancer_Match_Frontend/`)
- `src/main.js` - Entry point
- `src/App.vue` - Main component
- `src/config/env.js` - Environment configuration
- `src/api/http.js` - HTTP client with interceptors
- `src/api/auth.js` - Authentication API
- `src/api/profile.js` - Profile API
- `src/api/tags.js` - Skill tags API with autocomplete
- `src/router/index.js` - Router configuration
- `src/store/authStore.js` - Pinia auth store
- `src/views/HomeView.vue` - Home page
- `src/views/auth/LoginView.vue` - Login page
- `src/views/auth/RegisterView.vue` - Register page
- `src/views/profile/ProfileView.vue` - Profile view
- `src/views/profile/EditProfileView.vue` - Profile editor with skill autocomplete
- `package.json` - Dependencies
- `vite.config.js` - Vite configuration
- `index.html` - HTML template
- `README.md` - Documentation

### Debug Log
- Created from scratch as per user request
- All core endpoints implemented
- Frontend routes and components created
- HTTP interceptors configured for JWT handling
- Basic test structure in place

### Completion Notes
- ✅ All 4 stories (1.1-1.4) fully implemented
- ✅ Backend REST API endpoints complete
- ✅ Frontend pages and components created
- ✅ Authentication flow with JWT implemented
- ✅ Profile management (Freelancer & Employer) complete
- ✅ Skill management with autocomplete UI implemented
- ✅ Database models and schemas defined
- ✅ Axios interceptors configured for JWT handling
- ✅ Pinia store for auth state management
- ✅ Vue Router with auth guards configured
- 📝 Backend tests structure in place (pytest)
- 📝 Seed script for default skill tags ready
- ⏭️ Next: Database setup, dependency installation, end-to-end testing

---

### Story 1.1: Project Scaffolding and Initial Setup
As a developer, I want to set up the initial project structure for both the Vue.js frontend and the FastAPI backend, so that we have a clean, organized foundation for future development.

**Acceptance Criteria:**
1. A new `FREELANCER_MATCH_FRONTEND` repository is created with Vue 3 and Vite.
2. A new `FREELANCER_MATCH_BACKEND` repository is created with Python 3.11+ and FastAPI.
3. Basic "Hello World" or placeholder pages are functional for both frontend and backend, demonstrating the connection works.
4. Linting and formatting tools (ESLint, Prettier) are configured for the frontend.
5. A basic `pytest` structure is in place for the backend.

### Story 1.2: User Registration and Authentication
As a new user, I want to register for an account with my email and password, and choose a role (Freelancer or Employer), so that I can access the platform. As a registered user, I want to log in with my credentials to receive a JWT, so that I can access authenticated features.

**Acceptance Criteria:**
1. A public API endpoint `POST /auth/register` exists to create a new user in the `users` table.
2. User passwords are securely hashed using bcrypt before being stored.
3. A public API endpoint `POST /auth/token` exists to authenticate users and returns a JWT on success.
4. A registration form and a login form are available on the frontend.
5. Upon successful login, the JWT is stored securely on the frontend in the Pinia `authStore` and persisted.
6. The frontend's Axios instance is configured with an interceptor to automatically send the JWT in the `Authorization` header for subsequent requests.

### Story 1.3: User Profile Creation and Viewing
As a logged-in user, I want to create my detailed profile (Freelancer or Employer), so that I can start participating on the platform. As a user, I want to view my own profile to see how it appears.

**Acceptance Criteria:**
1. An API endpoint `POST /profiles/me` allows a logged-in user to create their corresponding profile (`freelancer_profiles` or `employer_profiles`).
2. An API endpoint `GET /profiles/me` retrieves the detailed profile for the currently authenticated user.
3. A frontend page exists for creating/editing the user's own profile.
4. A frontend page exists for viewing the user's own profile.
5. The profile form includes fields for all relevant information as defined in the data models (e.g., `full_name`, `bio`, `company_name`).

### Story 1.4: Freelancer Skill Management
As a freelancer, I want to add, edit, and remove skills from my profile, so that I can accurately represent my expertise to potential employers.

**Acceptance Criteria:**
1. An API endpoint `PUT /profiles/freelancer/skills` allows a freelancer to update their list of skills.
2. The backend handles creating new `skill_tags` if they don't exist or linking to existing ones.
3. The frontend profile editing page includes a UI for managing skills (e.g., a tag input field with autocomplete).
4. A freelancer's skills are visible on their profile page.
