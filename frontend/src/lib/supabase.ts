/**
 * API Client for Multi-Agent Chat Backend
 * Replaces Supabase with FastAPI backend
 */

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
const WS_URL = import.meta.env.VITE_WS_URL || 'ws://localhost:8000';

// Type definitions
export interface ChatRoom {
  id: string;
  name: string;
  description: string;
  created_at: string;
  updated_at: string;
}

export interface Message {
  id: string;
  room_id: string;
  sender: string;
  content: string;
  is_human: boolean;
  agent_id?: string;
  created_at: string;
}

export interface AIAgent {
  id: string;
  room_id: string;
  name: string;
  role: string;
  personality_traits: string;
  speaking_style: string;
  background: string;
  language: string;
  created_at: string;
}

export interface UserProfile {
  id: string;
  username: string;
  avatar_url: string;
  created_at: string;
}

export interface RoomAgent {
  agent: AIAgent;
}

// API Client class
class APIClient {
  private baseURL: string;
  private wsURL: string;

  constructor() {
    this.baseURL = API_URL;
    this.wsURL = WS_URL;
  }

  // Generic fetch wrapper
  private async fetch<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
    const url = `${this.baseURL}${endpoint}`;
    const response = await fetch(url, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
      throw new Error(error.detail || `HTTP ${response.status}`);
    }

    return response.json();
  }

  // Room operations
  async createRoom(name: string, description: string = ''): Promise<ChatRoom> {
    return this.fetch<ChatRoom>(`/api/rooms?name=${encodeURIComponent(name)}&description=${encodeURIComponent(description)}`, {
      method: 'POST',
    });
  }

  async getRooms(): Promise<{ rooms: ChatRoom[]; total: number }> {
    return this.fetch<{ rooms: ChatRoom[]; total: number }>('/api/rooms');
  }

  async getRoom(roomId: string): Promise<ChatRoom> {
    return this.fetch<ChatRoom>(`/api/rooms/${roomId}`);
  }

  // User profile operations
  async createProfile(username: string, avatarUrl: string = ''): Promise<UserProfile> {
    return this.fetch<UserProfile>(`/api/profiles?username=${encodeURIComponent(username)}&avatar_url=${encodeURIComponent(avatarUrl)}`, {
      method: 'POST',
    });
  }

  async getProfile(profileId: string): Promise<UserProfile> {
    return this.fetch<UserProfile>(`/api/profiles/${profileId}`);
  }

  // Agent operations
  async createPresetAgent(roomId: string, presetName: string, language: string = 'zh'): Promise<AIAgent> {
    return this.fetch<AIAgent>(`/api/rooms/${roomId}/agents/preset?preset_name=${presetName}&language=${language}`, {
      method: 'POST',
    });
  }

  async createCustomAgent(
    roomId: string,
    name: string,
    role: string,
    personalityTraits: string,
    speakingStyle: string,
    background: string = '',
    language: string = 'zh'
  ): Promise<AIAgent> {
    const params = new URLSearchParams({
      name,
      role,
      personality_traits: personalityTraits,
      speaking_style: speakingStyle,
      background,
      language,
    });
    return this.fetch<AIAgent>(`/api/rooms/${roomId}/agents/custom?${params}`, {
      method: 'POST',
    });
  }

  async getRoomAgents(roomId: string): Promise<{ agents: AIAgent[]; total: number }> {
    return this.fetch<{ agents: AIAgent[]; total: number }>(`/api/rooms/${roomId}/agents`);
  }

  async deleteAgent(roomId: string, agentId: string): Promise<{ message: string }> {
    return this.fetch<{ message: string }>(`/api/rooms/${roomId}/agents/${agentId}`, {
      method: 'DELETE',
    });
  }

  async getAgentPresets(): Promise<{ presets: Record<string, any> }> {
    return this.fetch<{ presets: Record<string, any> }>('/api/agents/presets');
  }

  // Message operations
  async createMessage(roomId: string, sender: string, content: string, isHuman: boolean = true): Promise<Message> {
    return this.fetch<Message>(`/api/rooms/${roomId}/messages?sender=${encodeURIComponent(sender)}&content=${encodeURIComponent(content)}&is_human=${isHuman}`, {
      method: 'POST',
    });
  }

  async getRoomMessages(roomId: string, limit: number = 50): Promise<{ messages: Message[]; total: number }> {
    return this.fetch<{ messages: Message[]; total: number }>(`/api/rooms/${roomId}/messages?limit=${limit}`);
  }

  async getAgentResponse(roomId: string, agentName: string): Promise<{ agent_name: string; response: string; timestamp: string }> {
    return this.fetch<{ agent_name: string; response: string; timestamp: string }>(`/api/rooms/${roomId}/agents/${encodeURIComponent(agentName)}/respond`, {
      method: 'POST',
    });
  }

  // WebSocket connection
  connectWebSocket(roomId: string, onMessage: (message: any) => void): WebSocket {
    const ws = new WebSocket(`${this.wsURL}/ws/${roomId}`);
    
    ws.onopen = () => {
      console.log('WebSocket connected');
    };

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      onMessage(data);
    };

    ws.onerror = (error) => {
      console.error('WebSocket error:', error);
    };

    ws.onclose = () => {
      console.log('WebSocket disconnected');
    };

    return ws;
  }

  // Send message via WebSocket
  sendWebSocketMessage(ws: WebSocket, sender: string, content: string, mentionedAgents: string[] = []) {
    ws.send(JSON.stringify({
      type: 'message',
      sender,
      content,
      mentioned_agents: mentionedAgents,
    }));
  }
}

// Create singleton instance
const apiClient = new APIClient();

// Export the client
export default apiClient;

// Also export a compatible interface with the old supabase code
export const supabase = {
  from: (table: string) => ({
    select: (query: string = '*') => ({
      eq: (column: string, value: any) => ({
        maybeSingle: async () => {
          // Implement based on table and query
          if (table === 'chat_rooms') {
            try {
              const room = await apiClient.getRoom(value);
              return { data: room, error: null };
            } catch (error: any) {
              return { data: null, error };
            }
          }
          if (table === 'user_profiles') {
            try {
              const profile = await apiClient.getProfile(value);
              return { data: profile, error: null };
            } catch (error: any) {
              return { data: null, error };
            }
          }
          return { data: null, error: new Error('Not implemented') };
        },
        order: (column: string, options: any) => ({
          async then(resolve: any) {
            if (table === 'messages') {
              try {
                const result = await apiClient.getRoomMessages(value);
                resolve({ data: result.messages, error: null });
              } catch (error: any) {
                resolve({ data: null, error });
              }
            } else {
              resolve({ data: null, error: new Error('Not implemented') });
            }
          }
        }),
        async then(resolve: any) {
          if (table === 'room_agents') {
            try {
              const result = await apiClient.getRoomAgents(value);
              const roomAgents = result.agents.map(agent => ({ agent }));
              resolve({ data: roomAgents, error: null });
            } catch (error: any) {
              resolve({ data: null, error });
            }
          } else {
            resolve({ data: null, error: new Error('Not implemented') });
          }
        }
      }),
    }),
    insert: (data: any) => ({
      select: () => ({
        single: async () => {
          try {
            if (table === 'chat_rooms') {
              const room = await apiClient.createRoom(data.name, data.description || '');
              return { data: room, error: null };
            }
            if (table === 'user_profiles') {
              const profile = await apiClient.createProfile(data.username, data.avatar_url || '');
              return { data: profile, error: null };
            }
            if (table === 'messages') {
              const message = await apiClient.createMessage(data.room_id, data.sender, data.content, data.is_human);
              return { data: message, error: null };
            }
            return { data: null, error: new Error('Not implemented') };
          } catch (error: any) {
            return { data: null, error };
          }
        }
      })
    }),
  }),
  channel: (name: string) => ({
    on: () => ({ subscribe: () => {} }),
    unsubscribe: () => {},
  }),
};
