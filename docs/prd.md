# Freelancer Match Platform Product Requirements Document (PRD)

## Goals and Background Context

### Goals
*   To create a robust and scalable platform connecting freelancers and employers.
*   To provide a seamless user experience for project posting, bidding, and management.
*   To implement a secure and reliable system for authentication, communication, and transactions.
*   To build a recommendation system to match freelancers with suitable projects and vice-versa.

### Background Context
The Freelancer Match Platform is a full-stack application designed to facilitate the connection between freelancers and employers. The system is built with a modern, separated architecture, featuring a Vue 3 frontend and a Python FastAPI backend. This design allows for independent development and deployment, ensuring flexibility and scalability. The platform aims to solve the common challenges in the freelance marketplace by providing clear communication channels, a structured project workflow, and intelligent matching capabilities.

### Change Log
| Date | Version | Description | Author |
| --- | --- | --- | --- |
| 2025-11-11 | 1.0 | Initial draft based on architecture document. | John (PM) |

## Requirements

### Functional
1.  **FR1**: Users must be able to register with an email and password, and be assigned a role of '自由工作者' (Freelancer) or '雇主' (Employer).
2.  **FR2**: Registered users must be able to log in to receive a JWT for session authentication.
3.  **FR3**: Users must be able to create and manage their respective profiles (FreelancerProfile for freelancers, EmployerProfile for employers).
4.  **FR4**: Freelancers must be able to add, update, and remove skills from their profile.
5.  **FR5**: Employers must be able to post new projects, including details like title, description, budget, and required skills.
6.  **FR6**: Employers must be able to view and manage the projects they have posted.
7.  **FR7**: Freelancers must be able to search and browse for available projects.
8.  **FR8**: Freelancers must be able to submit proposals for projects.
9.  **FR9**: Employers must be able to review proposals for their projects and accept or reject them.
10. **FR10**: Upon an employer's acceptance of a proposal, a contract must be created linking the employer, freelancer, and project.
11. **FR11**: Both parties must be able to view their contracts and update the contract status (e.g., '進行中', '已完成').
12. **FR12**: A real-time chat system must be available for users associated with a specific project or contract.
13. **FR13**: The system must generate and display project recommendations for freelancers.
14. **FR14**: The system must generate and display freelancer recommendations for employers.
15. **FR15**: Users must receive notifications for key events (e.g., new message, proposal accepted, contract status change).
16. **FR16**: System administrators must have access to an audit log of important actions.
17. **FR17**: Users must be able to report inappropriate content or user behavior.

### Non Functional
1.  **NFR1**: The backend API must be highly performant, utilizing asynchronous processing for I/O-bound tasks.
2.  **NFR2**: The backend code must follow a strict layered architecture (Routers, Services, Repositories, Models) to ensure separation of concerns.
3.  **NFR3**: The backend must automatically generate interactive API documentation (Swagger/Redoc) from the code.
4.  **NFR4**: All user authentication must be stateless and handled via JWT.
5.  **NFR5**: User passwords must be securely hashed using bcrypt before being stored in the database.
6.  **NFR6**: The frontend application must be built with reusable, component-based architecture.
7.  **NFR7**: The frontend must use a centralized state management library (Pinia) for predictable global state.
8.  **NFR8**: The frontend's API communication logic must be abstracted into a dedicated service layer, decoupled from UI components.
9.  **NFR9**: The frontend must handle authentication state automatically, including attaching JWTs to requests and handling 401/403 errors gracefully.

## User Interface Design Goals

### Overall UX Vision
A clean, professional, and intuitive interface that simplifies the process for employers to find talent and for freelancers to find work. The user journey should be efficient and require minimal clicks to complete core tasks like posting a project or submitting a proposal.

### Key Interaction Paradigms
The system will be a Single-Page Application (SPA) providing a fluid and responsive user experience. Real-time updates will be used for notifications and chat messages to ensure users have the most current information without needing to refresh the page.

### Core Screens and Views
*   Homepage / Landing Page
*   User Registration & Login
*   Dashboard (differentiated for Freelancer and Employer)
*   Project Search/Listing Page
*   Project Detail Page
*   Proposal Submission Form
*   User Profile Page (Public View)
*   Profile Edit Page (Private View)
*   My Projects / My Proposals Page
*   Contract Management Page
*   Real-time Chat Interface
*   Notifications Panel

### Accessibility
**Accessibility: WCAG AA**
The application should be navigable and usable for people with disabilities, including keyboard-only users and those using screen readers, aiming for WCAG 2.1 Level AA compliance.

### Branding
*(Assumption)* The branding will be modern, professional, and trustworthy, using a clean color palette. Specific branding guidelines have not yet been defined and will be required for detailed design.

### Target Device and Platforms
**Target Device and Platforms: Web Responsive**
The application must provide a seamless and consistent experience across desktop, tablet, and mobile browsers.

## Technical Assumptions

### Repository Structure: Polyrepo
The project will use separate repositories for the frontend and backend codebases to allow for independent development, deployment, and scaling. This is based on the provided architecture document.

### Service Architecture: Layered Monolith
The backend will be developed as a single, monolithic service using a layered architecture (API Routers, Business Services, Data Repositories). This provides a clear separation of concerns within a single deployable unit.

### Testing Requirements: Unit & Integration Testing
The project will require both unit tests for individual components/functions and integration tests for API endpoints and service interactions. The backend will use `pytest` and `httpx`. The frontend testing framework is assumed to be `Vitest` or a similar tool compatible with the Vue 3 ecosystem.

### Additional Technical Assumptions and Requests
*   **Backend Technology**: The backend will be built using Python 3.11+ and the FastAPI framework.
*   **Frontend Technology**: The frontend will be built using Vue 3 (Composition API) and the Vite build tool.
*   **Database**: The primary database will be MySQL 8.x, accessed via SQLAlchemy 2.0 on the backend.
*   **Authentication**: User authentication will be handled via stateless JWTs, managed by `python-jose` on the backend.
*   **Frontend State Management**: Global state on the frontend will be managed by Pinia.
*   **UI Component Library**: The frontend will utilize the Element Plus component library to ensure a consistent and professional UI.

## Epic List

*   **Epic 1: Foundation & User Core**: Establish the basic project structure, user authentication, and profile management for both freelancers and employers.
*   **Epic 2: Project & Proposal Workflow**: Enable employers to post projects and freelancers to find projects and submit proposals.
*   **Epic 3: Contract Management**: Implement the workflow for creating, managing, and completing contracts based on accepted proposals.
*   **Epic 4: Real-time Communication & Notifications**: Build the WebSocket-based chat system and a user notification service for key events.
*   **Epic 5: Recommendation System**: Develop the recommendation engine to intelligently match freelancers with projects and vice-versa.

## Epic 1: Foundation & User Core
This epic focuses on establishing the foundational elements of the platform. It includes setting up the project structure for both the frontend and backend, implementing a secure user registration and authentication system, and allowing users to create and manage their core profiles, which are essential for any further interaction with the platform.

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

## Epic 2: Project & Proposal Workflow
This epic focuses on enabling employers to effectively post and manage projects, and for freelancers to discover these projects and submit proposals, forming the core interaction loop of the platform.

### Story 2.1: Employer Project Posting and Management
As an employer, I want to post new projects with detailed descriptions, required skills, and budget information, so that I can attract suitable freelancers. As an employer, I want to view and manage all projects I have posted, so that I can track their status.

**Acceptance Criteria:**
1. An API endpoint `POST /projects` allows an authenticated employer to create a new project.
2. The project creation form on the frontend allows employers to input all necessary project details (title, description, budget, work type, location, deadlines, required skills).
3. An API endpoint `GET /projects/my` retrieves a list of projects posted by the authenticated employer.
4. A frontend page displays the employer's posted projects, showing their status and basic details.
5. Employers can update project details and change project status (e.g., '招募中' to '已關閉').

### Story 2.2: Freelancer Project Search and Browsing
As a freelancer, I want to search and browse available projects based on criteria like skills, budget, and work type, so that I can find projects that match my expertise and interests.

**Acceptance Criteria:**
1. An API endpoint `GET /projects` allows authenticated freelancers to retrieve a list of available projects, with filtering and pagination options.
2. A frontend page displays a list of projects, allowing freelancers to search and filter.
3. Clicking on a project in the list navigates to a detailed project view page.
4. The project detail page displays all relevant information about the project.

### Story 2.3: Freelancer Proposal Submission
As a freelancer, I want to submit a proposal for a project, including a brief description and optional attachments, so that I can bid for the work.

**Acceptance Criteria:**
1. An API endpoint `POST /projects/{project_id}/proposals` allows an authenticated freelancer to submit a proposal for a specific project.
2. A proposal submission form is available on the project detail page on the frontend.
3. Freelancers can attach files (e.g., portfolio, resume) to their proposals, which are stored in `static/uploads/`.
4. An API endpoint `DELETE /proposals/{proposal_id}` allows a freelancer to withdraw their proposal.

### Story 2.4: Employer Proposal Review and Status Management
As an employer, I want to view all proposals submitted for my projects and change their status (accept/reject), so that I can select the best candidate.

**Acceptance Criteria:**
1. An API endpoint `GET /projects/{project_id}/proposals` retrieves all proposals for a given project.
2. A frontend page displays a list of proposals for a specific project, showing freelancer details and proposal content.
3. An API endpoint `PATCH /proposals/{proposal_id}/status` allows an employer to accept or reject a proposal.
4. The frontend UI allows employers to change the status of a proposal.

## Epic 3: Contract Management
This epic focuses on enabling employers and freelancers to formalize their agreements through contracts, providing a structured and transparent framework for project execution and payment.

### Story 3.1: Contract Creation
As an employer, I want to create a formal contract with a freelancer based on an accepted proposal, so that the terms of the project are clearly defined.

**Acceptance Criteria:**
1. An API endpoint `POST /contracts` allows an employer to create a new contract, referencing an accepted proposal.
2. The contract creation form on the frontend pre-fills details from the accepted proposal (project, freelancer, amount).
3. The contract includes fields for title, content, amount, start date, and end date.
4. The initial status of a newly created contract is '協商中' (Negotiating).

### Story 3.2: Contract Viewing and Status Updates
As an employer or freelancer, I want to view a list of my contracts and update their status (e.g., '進行中', '已完成', '請求修改'), so that I can manage my ongoing and completed work.

**Acceptance Criteria:**
1. An API endpoint `GET /contracts/my` retrieves a list of contracts for the authenticated user (both employer and freelancer roles).
2. A frontend page displays the user's contracts, showing their status and key details.
3. An API endpoint `PATCH /contracts/{contract_id}/status` allows authorized users to change the status of a contract.
4. The frontend UI provides options for users to update contract status (e.g., '進行中' (In Progress), '工作者要求驗收' (Freelancer requests acceptance), '已完成' (Completed), '雇主請求修改' (Employer requests modification), '工作者請求修改' (Freelancer requests modification), '終止' (Terminated)).

### Story 3.3: Deliverable Submission and Acceptance
As a freelancer, I want to submit deliverables for a contract, so that the employer can review and accept my work. As an employer, I want to review submitted deliverables and mark them as accepted or request revisions, so that I can ensure the work meets my expectations.

**Acceptance Criteria:**
1. An API endpoint `POST /deliverables` allows an authenticated freelancer to submit a deliverable for an active contract, including a description and file URL.
2. An API endpoint `PATCH /deliverables/{deliverable_id}/status` allows an employer to change the acceptance status of a deliverable (e.g., '待驗收' (Pending Acceptance), '已接受' (Accepted), '請求修改' (Revision Requested)).
3. The frontend provides an interface for freelancers to upload deliverables and for employers to review and change their status.

## Epic 4: Real-time Communication & Notifications
This epic focuses on implementing robust real-time communication channels and a comprehensive notification system to facilitate seamless interaction and keep users informed about critical events within the platform.

### Story 4.1: Real-time Chat System Setup
As a user, I want to engage in real-time chat with other users within the context of a project or contract, so that I can communicate efficiently and resolve issues quickly.

**Acceptance Criteria:**
1. A WebSocket endpoint `WS /messages/ws/{room_id}` is implemented on the backend to handle real-time bidirectional communication.
2. Backend logic for creating and managing chat rooms (`chat_rooms` table) associated with projects or contracts is implemented.
3. Backend logic for storing and retrieving chat messages (`messages` table) is implemented.
4. The frontend includes a `websocket/socketService.js` to manage WebSocket connections and message handling.
5. A frontend chat interface is integrated into relevant project/contract pages.
6. Users can send and receive text messages in real-time.

### Story 4.2: Chat Room Management and History
As a user, I want to view a list of my chat rooms and access message history, so that I can keep track of my conversations.

**Acceptance Criteria:**
1. An API endpoint `GET /messages/rooms` retrieves a list of chat rooms the authenticated user is a participant in.
2. An API endpoint `GET /messages/{room_id}/messages` retrieves the message history for a specific chat room.
3. A frontend page displays a list of chat rooms.
4. Users can select a chat room to view its message history.
5. New messages are displayed in real-time within an active chat room.

### Story 4.3: Notification System
As a user, I want to receive timely notifications for important events (e.g., new messages, proposal updates, contract status changes), so that I can stay informed and take action.

**Acceptance Criteria:**
1. Backend services are implemented to generate notifications (`notifications` table) for key events (e.g., new message, proposal accepted/rejected, contract status change, deliverable submission).
2. An API endpoint `GET /notifications/my` retrieves a list of notifications for the authenticated user.
3. Notifications can be marked as read/unread.
4. A frontend component displays unread notifications (e.g., a notification bell icon with a count).
5. Clicking a notification navigates to the relevant page (`link_url`).

## Epic 5: Recommendation System
This epic focuses on developing an intelligent recommendation system that enhances user experience by proactively suggesting relevant projects to freelancers and suitable talent to employers, thereby optimizing matching efficiency.

### Story 5.1: Project Recommendation for Freelancers
As a freelancer, I want to receive personalized recommendations for projects based on my skills and profile, so that I can easily discover relevant work opportunities.

**Acceptance Criteria:**
1. An API endpoint `GET /recommendations/jobs` retrieves a list of recommended projects for the authenticated freelancer.
2. The backend recommendation logic considers the freelancer's skills and familiarity levels, matching them with project skill requirements.
3. The recommendation algorithm utilizes `python-Levenshtein` for fuzzy matching of skill tags.
4. A dedicated section on the freelancer's dashboard or a recommendations page on the frontend displays these recommended projects.

### Story 5.2: Freelancer Recommendation for Employers
As an employer, I want to receive personalized recommendations for freelancers suitable for my projects, so that I can efficiently find qualified talent.

**Acceptance Criteria:**
1. An API endpoint `GET /recommendations/freelancers` retrieves a list of recommended freelancers for the authenticated employer (potentially based on their active projects or past hiring patterns).
2. The backend recommendation logic considers project requirements (skills, work type) and matches them with freelancer profiles.
3. The recommendation algorithm utilizes `python-Levenshtein` for fuzzy matching of skill tags.
4. A dedicated section on the employer's dashboard or a recommendations page on the frontend displays these recommended freelancers.
