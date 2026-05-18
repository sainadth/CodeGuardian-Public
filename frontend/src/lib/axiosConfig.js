/**
 * Axios interceptor — silently refreshes the access token on 401 responses
 * and retries the original request once.
 */
import axios from 'axios'

const apiBaseUrl = import.meta.env.VITE_API_BASE_URL || ''

axios.defaults.baseURL = apiBaseUrl
axios.defaults.withCredentials = true

let _isRefreshing = false
let _pendingQueue = []

function processQueue(error) {
  _pendingQueue.forEach(p => (error ? p.reject(error) : p.resolve()))
  _pendingQueue = []
}

axios.interceptors.response.use(
  response => response,
  async error => {
    const original = error.config

    // Only intercept 401s; don't retry the refresh endpoint itself (infinite loop)
    // Other auth endpoints (/me, /logout, etc.) should still trigger a refresh attempt.
    if (
      error.response?.status !== 401 ||
      original._retry ||
      original.url?.includes('/api/auth/refresh')
    ) {
      return Promise.reject(error)
    }

    if (_isRefreshing) {
      return new Promise((resolve, reject) => {
        _pendingQueue.push({ resolve, reject })
      })
        .then(() => axios(original))
        .catch(err => Promise.reject(err))
    }

    original._retry = true
    _isRefreshing = true

    try {
      await axios.post('/api/auth/refresh')
      processQueue(null)
      return axios(original)
    } catch (refreshError) {
      processQueue(refreshError)
      // Refresh failed — user is logged out; let the app handle redirect
      return Promise.reject(refreshError)
    } finally {
      _isRefreshing = false
    }
  }
)
