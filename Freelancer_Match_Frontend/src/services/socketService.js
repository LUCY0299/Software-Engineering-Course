/**
 * WebSocket Service for real-time chat communication
 */

class SocketService {
  constructor() {
    this.socket = null;
    this.url = null;
    this.roomId = null;
    this.userId = null;
    this.messageHandlers = [];
    this.connectionHandlers = [];
    this.disconnectionHandlers = [];
    this.reconnectAttempts = 0;
    this.maxReconnectAttempts = 5;
  }

  /**
   * Connect to WebSocket
   * @param {string} roomId - Chat room ID
   * @param {string} userId - Current user ID
   * @param {string} serverUrl - Server URL (default: window.location.origin)
   */
  connect(roomId, userId, serverUrl = null) {
    if (this.socket && this.socket.readyState === WebSocket.OPEN) {
      console.warn('WebSocket already connected');
      return Promise.resolve();
    }

    this.roomId = roomId;
    this.userId = userId;

    const protocol = window.location.protocol === 'https:' ? 'wss' : 'ws';
    const host = serverUrl ? new URL(serverUrl).host : window.location.host;
    this.url = `${protocol}://${host}/messages/ws/${roomId}/${userId}`;

    return new Promise((resolve, reject) => {
      try {
        this.socket = new WebSocket(this.url);

        this.socket.onopen = () => {
          console.log('WebSocket connected');
          this.reconnectAttempts = 0;
          this.connectionHandlers.forEach(handler => handler());
          resolve();
        };

        this.socket.onmessage = (event) => {
          try {
            const data = JSON.parse(event.data);
            this.messageHandlers.forEach(handler => handler(data));
          } catch (error) {
            console.error('Error parsing WebSocket message:', error);
          }
        };

        this.socket.onerror = (error) => {
          console.error('WebSocket error:', error);
          reject(error);
        };

        this.socket.onclose = () => {
          console.log('WebSocket disconnected');
          this.disconnectionHandlers.forEach(handler => handler());
          this.attemptReconnect();
        };
      } catch (error) {
        reject(error);
      }
    });
  }

  /**
   * Attempt to reconnect after disconnection
   */
  attemptReconnect() {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      this.reconnectAttempts++;
      const delay = Math.min(1000 * Math.pow(2, this.reconnectAttempts), 30000);
      console.log(`Attempting to reconnect in ${delay}ms (attempt ${this.reconnectAttempts})`);
      setTimeout(() => {
        if (!this.socket || this.socket.readyState !== WebSocket.OPEN) {
          this.connect(this.roomId, this.userId);
        }
      }, delay);
    }
  }

  /**
   * Send a message
   * @param {string} content - Message content
   * @param {object} options - Additional options
   */
  sendMessage(content, options = {}) {
    if (!this.socket || this.socket.readyState !== WebSocket.OPEN) {
      console.error('WebSocket is not connected');
      return false;
    }

    const message = {
      action: 'send_message',
      content: content,
      message_type: options.message_type || 'text',
      file_url: options.file_url || null
    };

    try {
      this.socket.send(JSON.stringify(message));
      return true;
    } catch (error) {
      console.error('Error sending message:', error);
      return false;
    }
  }

  /**
   * Send typing indicator
   */
  sendTyping() {
    if (!this.socket || this.socket.readyState !== WebSocket.OPEN) {
      return false;
    }

    try {
      this.socket.send(JSON.stringify({
        action: 'typing'
      }));
      return true;
    } catch (error) {
      console.error('Error sending typing indicator:', error);
      return false;
    }
  }

  /**
   * Register a message handler
   * @param {function} handler - Handler function
   */
  onMessage(handler) {
    this.messageHandlers.push(handler);
  }

  /**
   * Register a connection handler
   * @param {function} handler - Handler function
   */
  onConnect(handler) {
    this.connectionHandlers.push(handler);
  }

  /**
   * Register a disconnection handler
   * @param {function} handler - Handler function
   */
  onDisconnect(handler) {
    this.disconnectionHandlers.push(handler);
  }

  /**
   * Check if connected
   * @returns {boolean}
   */
  isConnected() {
    return this.socket && this.socket.readyState === WebSocket.OPEN;
  }

  /**
   * Disconnect from WebSocket
   */
  disconnect() {
    if (this.socket) {
      this.socket.close();
      this.socket = null;
    }
  }
}

// Export singleton instance
export const socketService = new SocketService();
