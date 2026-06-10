import api from './axiosInstance'

export const getMessages = (conversationId, params = {}) =>
  api.get(`/api/conversations/${conversationId}/messages`, { params })

export const sendMessageHttp = (conversationId, content) =>
  api.post(`/api/conversations/${conversationId}/messages`, { content })

export const markMessageRead = (messageId) =>
  api.patch(`/api/messages/${messageId}/read`)

