import {getBackendUrl} from './api';
import {WSMessage} from '../types/api';

type MessageHandler = (message: WSMessage) => void;

export interface WebSocketService {
  connect(sessionId: string, sessionToken: string, playerTag?: string, isReplay?: boolean): void;
  disconnect(): void;
  send(type: string, payload?: Record<string, unknown>): void;
  sendFrame(frameId: string, screenType: string): void;
  sendEvent(event: Record<string, unknown>): void;
  requestAnnotations(frameId: string): void;
  onMessage(handler: MessageHandler): () => void;
  isConnected(): boolean;
}

const RECONNECT_DELAY_MS = 3000;
const MAX_RECONNECT_ATTEMPTS = 5;

class ElixyrWebSocketService implements WebSocketService {
  private ws: WebSocket | null = null;
  private sessionId = '';
  private sessionToken = '';
  private playerTag = '';
  private isReplay = false;
  private handlers: Set<MessageHandler> = new Set();
  private reconnectTimer: ReturnType<typeof setTimeout> | null = null;
  private reconnectAttempts = 0;
  private intentionalClose = false;

  connect(
    sessionId: string,
    sessionToken: string,
    playerTag = '',
    isReplay = false,
  ): void {
    this.sessionId = sessionId;
    this.sessionToken = sessionToken;
    this.playerTag = playerTag;
    this.isReplay = isReplay;
    this.intentionalClose = false;
    this.reconnectAttempts = 0;
    this._openConnection();
  }

  private _openConnection(): void {
    if (this.ws?.readyState === WebSocket.OPEN || this.ws?.readyState === WebSocket.CONNECTING) {
      return;
    }

    const baseUrl = getBackendUrl().replace(/^http/, 'ws');
    const url = `${baseUrl}/ws/${this.sessionId}`;

    try {
      this.ws = new WebSocket(url);
    } catch (err) {
      console.error('[WS] Cannot open WebSocket:', err);
      this._scheduleReconnect();
      return;
    }

    this.ws.onopen = () => {
      console.log('[WS] Connected — authenticating session:', this.sessionId);
      this.reconnectAttempts = 0;

      // Send auth as first message, as required by the backend
      const authMsg = this.isReplay
        ? {type: 'auth', token: this.sessionToken, replay: true, player_tag: this.playerTag}
        : {type: 'auth', token: this.sessionToken};

      this.ws!.send(JSON.stringify(authMsg));
    };

    this.ws.onmessage = event => {
      try {
        const message = JSON.parse(event.data as string) as WSMessage;

        // Auto-respond to server ping with pong
        if (message.type === 'ping') {
          this.send('pong');
          return;
        }

        this.handlers.forEach(h => h(message));
      } catch {
        console.warn('[WS] Non-JSON message received');
      }
    };

    this.ws.onerror = error => {
      console.error('[WS] Error:', error);
    };

    this.ws.onclose = event => {
      console.log('[WS] Disconnected — code:', event.code);
      this.ws = null;
      if (!this.intentionalClose && this.sessionId) {
        this._scheduleReconnect();
      }
    };
  }

  private _scheduleReconnect(): void {
    if (this.reconnectAttempts >= MAX_RECONNECT_ATTEMPTS) {
      console.warn('[WS] Max reconnect attempts reached');
      return;
    }
    this.reconnectAttempts++;
    const delay = RECONNECT_DELAY_MS * this.reconnectAttempts;
    console.log(`[WS] Reconnecting in ${delay}ms (attempt ${this.reconnectAttempts})`);
    this.reconnectTimer = setTimeout(() => this._openConnection(), delay);
  }

  disconnect(): void {
    this.intentionalClose = true;
    this.sessionId = '';
    this.sessionToken = '';
    if (this.reconnectTimer) {
      clearTimeout(this.reconnectTimer);
      this.reconnectTimer = null;
    }
    this.ws?.close(1000, 'Client disconnect');
    this.ws = null;
  }

  send(type: string, payload: Record<string, unknown> = {}): void {
    if (this.ws?.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify({type, ...payload, session_id: this.sessionId}));
    }
  }

  sendFrame(frameId: string, screenType: string): void {
    this.send('frame', {frame_id: frameId, screen_type: screenType});
  }

  sendEvent(event: Record<string, unknown>): void {
    this.send('event', {event});
  }

  requestAnnotations(frameId: string): void {
    this.send('request_annotations', {frame_id: frameId});
  }

  onMessage(handler: MessageHandler): () => void {
    this.handlers.add(handler);
    return () => this.handlers.delete(handler);
  }

  isConnected(): boolean {
    return this.ws?.readyState === WebSocket.OPEN;
  }
}

export const wsService = new ElixyrWebSocketService();
