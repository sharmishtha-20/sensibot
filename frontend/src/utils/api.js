/**
 * utils/api.js — Axios instance and API call helpers.
 * 
 * All API calls go through this file.
 * The axios instance automatically attaches the JWT token to every request.
 */
import axios from 'axios';

// Create axios instance with base URL from environment
const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  timeout: 30000, // 30 second timeout (NLP model can be slow)
  headers: { 'Content-Type': 'application/json' }
});

// ── Request interceptor: attach JWT token ────────────────────────────────────
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// ── Response interceptor: handle 401 (token expired) ────────────────────────
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// ── Auth API ──────────────────────────────────────────────────────────────────
export const authAPI = {
  signup: (data) => api.post('/auth/signup', data),
  login:  (data) => api.post('/auth/login', data),
  getMe:  ()     => api.get('/auth/me'),
};

// ── Chat API ──────────────────────────────────────────────────────────────────
export const chatAPI = {
  startChat:  ()           => api.get('/chat/start'),
  sendMessage: (data)      => api.post('/chat/message', data),
  getSession:  (sessionId) => api.get(`/chat/session/${sessionId}`),
};

// ── Assessment API ────────────────────────────────────────────────────────────
export const assessmentAPI = {
  analyze:    (sessionId) => api.post(`/assessment/analyze/${sessionId}`),
  getResult:  (id)        => api.get(`/assessment/result/${id}`),
  getHistory: ()          => api.get('/assessment/history'),
};

// ── Admin API ─────────────────────────────────────────────────────────────────
export const adminAPI = {
  getStats:       ()      => api.get('/admin/stats'),
  getUsers:       (skip)  => api.get(`/admin/users?skip=${skip || 0}`),
  getAssessments: (risk)  => api.get(`/admin/assessments${risk ? `?risk_level=${risk}` : ''}`),
};

export default api;
