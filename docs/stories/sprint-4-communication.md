# Sprint 4: Real-time Communication & Notifications

This sprint focuses on implementing robust real-time communication channels and a comprehensive notification system to facilitate seamless interaction and keep users informed.

---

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
