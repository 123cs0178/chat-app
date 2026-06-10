import api from './axiosInstance'

export const searchUsers = (q) =>
  api.get(`/api/users/search`, { params: { q } })

export const getUserById = (userId) =>
  api.get(`/api/users/${userId}`)

export const updateProfile = (data) =>
  api.patch('/api/users/me', data)
