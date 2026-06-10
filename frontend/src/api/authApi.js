import api from './axiosInstance'

export const signup = (data) =>
  api.post('/api/auth/signup', data)

export const login = (data) =>
  api.post('/api/auth/login', data)

export const getMe = () =>
  api.get('/api/auth/me')
