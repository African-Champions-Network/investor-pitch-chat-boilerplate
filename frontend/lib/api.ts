import axios from 'axios';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Response interceptor
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Handle unauthorized
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Chat API
export const chatApi = {
  sendMessage: async (data: {
    investor_message: string;
    selected_project?: string;
    stream?: boolean;
  }) => {
    const response = await api.post('/api/v1/chat', data);
    return response.data;
  },
  
  getProjects: async () => {
    const response = await api.get('/api/v1/projects');
    return response.data;
  },
  
  uploadDocument: async (project: string, file: File) => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('project', project);
    
    const response = await api.post('/api/v1/documents/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },
};

// Investor API
export const investorApi = {
  getProfile: async () => {
    const response = await api.get('/api/v1/investor/profile');
    return response.data;
  },
  
  updateProfile: async (data: any) => {
    const response = await api.put('/api/v1/investor/profile', data);
    return response.data;
  },
  
  signNDA: async (project: string) => {
    const response = await api.post('/api/v1/investor/nda', { project });
    return response.data;
  },
};
