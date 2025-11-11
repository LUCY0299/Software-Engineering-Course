# Sprint 2: Project & Proposal Workflow

This sprint focuses on enabling employers to post projects and for freelancers to discover those projects and submit proposals, forming the core interaction loop of the platform.

---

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
