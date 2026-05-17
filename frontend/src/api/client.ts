// Tamas Lippenyi
// 2026-05-17
// lippi@lippi.hu
//
// Axios HTTP client configuration.
// All API calls include credentials (session cookie) automatically.
// 401 responses redirect to the login page.

import axios from 'axios'

export const apiClient = axios.create({
  baseURL: '/api/v1',
  withCredentials: true,
  headers: { 'Content-Type': 'application/json' },
})

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Redirect to login if session expired
      if (window.location.pathname !== '/login') {
        window.location.href = '/login'
      }
    }
    return Promise.reject(error)
  }
)
