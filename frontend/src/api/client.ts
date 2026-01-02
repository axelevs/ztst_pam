/**
 * API Client configuration with Axios.
 * Handles authentication, token refresh, and error handling.
 */

import axios, { AxiosInstance, AxiosError, InternalAxiosRequestConfig } from 'axios';
import type { LoginRequest, LoginResponse, HealthResponse } from '@/types';

// Create axios instance
const apiClient: AxiosInstance = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
apiClient.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    const token = localStorage.getItem('access_token');
    if (token && config.headers) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
apiClient.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const originalRequest = error.config as InternalAxiosRequestConfig & { _retry?: boolean };

    // Handle 401 Unauthorized
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      try {
        // Try to refresh token
        const refreshToken = localStorage.getItem('refresh_token');
        if (refreshToken) {
          const response = await axios.post('/api/v1/auth/refresh', {
            refresh_token: refreshToken,
          });

          const { access_token } = response.data;
          localStorage.setItem('access_token', access_token);

          // Retry original request
          if (originalRequest.headers) {
            originalRequest.headers.Authorization = `Bearer ${access_token}`;
          }
          return apiClient(originalRequest);
        }
      } catch (refreshError) {
        // Refresh failed, logout user
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        window.location.href = '/login';
        return Promise.reject(refreshError);
      }
    }

    return Promise.reject(error);
  }
);

// API functions
export const api = {
  // Health check
  health: () => apiClient.get<HealthResponse>('/health'),

  // Authentication
  auth: {
    login: (data: LoginRequest) =>
      apiClient.post<LoginResponse>('/api/v1/auth/login', data),

    logout: () =>
      apiClient.post('/api/v1/auth/logout'),

    me: () =>
      apiClient.get('/api/v1/auth/me'),
  },

  // Users (placeholder for future implementation)
  users: {
    list: () => apiClient.get('/api/v1/users'),
    get: (id: number) => apiClient.get(`/api/v1/users/${id}`),
  },

  // Servers (placeholder)
  servers: {
    list: () => apiClient.get('/api/v1/servers'),
    get: (id: number) => apiClient.get(`/api/v1/servers/${id}`),
  },

  // Sessions (placeholder)
  sessions: {
    list: () => apiClient.get('/api/v1/sessions/active'),
    history: () => apiClient.get('/api/v1/sessions/history'),
  },
};

export default apiClient;
