import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

/**
 * Request interceptor — runs before every request is sent.
 * Reads the JWT from localStorage and attaches it to the
 * Authorization header automatically.
 * 
 * This means you never manually add the header anywhere else.
 */
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

/**
 * Response interceptor — runs after every response is received.
 * 
 * If the server returns 401 (token expired or invalid),
 * clear storage and redirect to login automatically.
 * This handles token expiry gracefully — the user is never
 * stuck in a broken authenticated state.
 */
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export default api
