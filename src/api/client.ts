import axios from 'axios';

const BASE = import.meta.env.VITE_API_URL ?? 'http://localhost:8001';

export const api = axios.create({
  baseURL: BASE,
  withCredentials: true,   // sends the httpOnly refresh_token cookie
});

// Attach access token from localStorage on every request
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

// On 401 → try /auth/refresh once, then redirect to /login
let refreshing = false;
api.interceptors.response.use(
  (res) => res,
  async (err) => {
    const original = err.config;
    if (err.response?.status === 401 && !original._retry && !refreshing) {
      original._retry = true;
      refreshing = true;
      try {
        const { data } = await api.post('/auth/refresh');
        localStorage.setItem('access_token', data.access_token);
        original.headers.Authorization = `Bearer ${data.access_token}`;
        refreshing = false;
        return api(original);
      } catch {
        refreshing = false;
        localStorage.removeItem('access_token');
        window.location.href = '/login';
      }
    }
    return Promise.reject(err);
  }
);

// ── Auth ──────────────────────────────────────────────────────────────
export const authApi = {
  register: (payload: { username: string; email: string; password: string }) =>
    api.post('/auth/register', payload),
  login: (payload: { email: string; password: string }) =>
    api.post('/auth/login', payload),
  logout: () => api.post('/auth/logout'),
  logoutAll: () => api.post('/auth/logout-all'),
  me: () => api.get('/users/me'),
};

// ── Activities ────────────────────────────────────────────────────────
export const activitiesApi = {
  log: (payload: unknown) => api.post('/activities', payload),
  list: () => api.get('/activities'),
  summary: () => api.get('/activities/summary'),
};

// ── Predict ───────────────────────────────────────────────────────────
export const predictApi = {
  annualCo2: (payload: unknown) => api.post('/predict/annual-co2', payload),
  segment: (period?: string) =>
    api.get('/predict/segment', { params: period ? { period } : {} }),
};

// ── Simulator ─────────────────────────────────────────────────────────
export const simulateApi = {
  flightSwap: (payload: unknown) => api.post('/simulate/flight-swap', payload),
  dietChange: (payload: unknown) => api.post('/simulate/diet-change', payload),
  energyReduction: (payload: unknown) => api.post('/simulate/energy-reduction', payload),
  transportSwap: (payload: unknown) => api.post('/simulate/transport-swap', payload),
};

// ── Advisor ───────────────────────────────────────────────────────────
export const advisorApi = {
  tips: (question: string) => api.post('/advisor/tips', { question }),
};

// ── Interview ─────────────────────────────────────────────────────────
export const interviewApi = {
  message: (payload: { session_id?: string; message: string }) =>
    api.post('/interview/message', payload),
};
