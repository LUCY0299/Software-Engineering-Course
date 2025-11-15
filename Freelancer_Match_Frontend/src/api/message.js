/**
 * API layer for messages and chat rooms
 */

import { httpClient } from './http';


/**
 * Chat Room APIs
 */

export const createChatRoom = (data) => {
  return httpClient.post('/messages/rooms', data).then(r => r.data);
};

export const getMyChatRooms = (skip = 0, limit = 50) => {
  return httpClient.get('/messages/rooms', {
    params: { skip, limit }
  }).then(r => r.data);
};

export const getOrCreateProjectChatRoom = (projectId) => {
  return httpClient.get(`/messages/rooms/project/${projectId}`).then(r => r.data);
};

export const getOrCreateContractChatRoom = (contractId) => {
  return httpClient.get(`/messages/rooms/contract/${contractId}`).then(r => r.data);
};

/**
 * Message APIs
 */

export const getMessages = (roomId, skip = 0, limit = 50) => {
  return httpClient.get(`/messages/${roomId}/messages`, {
    params: { skip, limit }
  }).then(r => r.data);
};

/**
 * Notification APIs
 */

export const getNotifications = (skip = 0, limit = 50, unreadsOnly = false) => {
  return httpClient.get('/messages/notifications', {
    params: { skip, limit, unread_only: unreadsOnly }
  }).then(r => r.data);
};

export const markNotificationRead = (notificationId) => {
  return httpClient.patch(`/messages/notifications/${notificationId}/read`).then(r => r.data);
};

export const markAllNotificationsRead = () => {
  return httpClient.patch('/messages/notifications/read-all').then(r => r.data);
};

export const deleteNotification = (notificationId) => {
  return httpClient.delete(`/messages/notifications/${notificationId}`).then(r => r.data);
};
