'use client';

import { create } from 'zustand';
import { chatApi } from '@/lib/api';

interface Message {
  id: string;
  content: string;
  role: 'user' | 'assistant';
  timestamp: Date;
  sender?: string;
  citations?: Array<{ path: string; anchor: string }>;
  confidence?: string;
  project?: string;
  projectOptions?: Array<{ id: string; name: string }>;
  requiresAction?: boolean;
  isError?: boolean;
  isStreaming?: boolean;
}

interface ChatState {
  messages: Message[];
  selectedProject: string | null;
  projects: Array<{ id: string; name: string; description?: string }>;
  addMessage: (message: Message) => void;
  setSelectedProject: (projectId: string | null) => void;
  loadProjects: () => Promise<void>;
  clearMessages: () => void;
}

export const useChatStore = create<ChatState>((set) => ({
  messages: [],
  selectedProject: null,
  projects: [],
  
  addMessage: (message) => {
    set((state) => ({
      messages: [...state.messages, message]
    }));
  },
  
  setSelectedProject: (projectId) => {
    set({ selectedProject: projectId });
  },
  
  loadProjects: async () => {
    try {
      const response = await chatApi.getProjects();
      set({ projects: response.projects || [] });
    } catch (error) {
      console.error('Failed to load projects:', error);
    }
  },
  
  clearMessages: () => {
    set({ messages: [] });
  }
}));
