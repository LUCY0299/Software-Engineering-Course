# Sprint 3: Contract Management

This sprint focuses on enabling employers and freelancers to formalize their agreements through contracts, providing a structured and transparent framework for project execution.

---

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
