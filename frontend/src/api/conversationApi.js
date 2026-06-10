import api from './axiosInstance'

export const startConversation = (participantId) =>
  api.post('/api/conversations/', { participant_id: participantId })

export const getConversations = () =>
  api.get('/api/conversations/')

export const getConversationById = (id) =>
  api.get(`/api/conversations/${id}`)
