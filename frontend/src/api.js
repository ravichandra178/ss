import axios from 'axios';

const API_BASE_URL = '/api/v1';

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Helper to handle API errors
export const handleApiError = (error) => {
  if (axios.isAxiosError(error)) {
    return error.response?.data?.detail || error.message || 'An error occurred';
  }
  return error.message || 'An error occurred';
}

// Auth endpoints
export const authApi = {
  sendOtp: (contact) => api.post('/auth/send-otp', { contact }),
  verifyOtp: (contact, code) => api.post('/auth/verify-otp', { contact, code }),
  googleLogin: () => api.get('/auth/google', { responseType: 'blob' }),
  googleCallback: (code) => api.get('/auth/google/callback', { params: { code } }),
};
// Brand endpoints
export const brandApi = {
  getBrand: () => api.get('/brand'),
  updateBrand: (data) => api.patch('/brand', data),
}
// Catalog endpoints
export const catalogApi = {
  getVideos: (params = {}) => api.get('/catalog', { params }),
  getVideo: (id) => api.get(`/catalog/${id}`),
  createVideo: (payload) => api.post('/catalog', payload),
}
// Billing endpoints
export const billingApi = {
  getPlans: () => api.get('/billing/plans'),
  createSubscription: (data) => api.post('/billing/subscriptions', data),
  checkEntitlement: (data) => api.post('/billing/entitlement/check', data),
  getEntitlement: (userId) => api.get(`/billing/subscriptions/${userId}`),
  cancelSubscription: (subscriptionId) => api.post(`/billing/subscriptions/${subscriptionId}/cancel`),
  resumeSubscription: (subscriptionId) => api.post(`/billing/subscriptions/${subscriptionId}/resume`),
  getPlans: () => api.get('/billing/plans'),
  createPlan: (data) => api.post('/billing/plans', data),
  getCoupons: () => api.get('/billing/coupons'),
  createCoupon: (data) => api.post('/billing/coupons', data),
  validateCoupon: (code) => api.get(`/billing/coupons/validate?code=${code}`),
};
// Profile endpoints
export const profileApi = {
  getProfiles: () => api.get('/profiles'),
  getProfile: (id) => api.get(`/profiles/${id}`),
  createProfile: (data) => api.post('/profiles', data),
  updateProfile: (id, data) => api.patch(`/profiles/${id}`, data),
  updateWatchProgress: (id, data) => api.post(`/profiles/${id}/watch-progress`, data),
  toggleFavorite: (id, videoId) => api.post(`/profiles/${id}/toggle-favorite/${videoId}`),
  getRecommendations: (id) => api.get(`/profiles/${id}/recommendations`),
};

// Billing entitlement check
export const checkEntitlement = (userId, videoId) =>
  api.post('/billing/entitlement/check', { userId, videoId });

export default api;