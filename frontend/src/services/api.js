import axios from 'axios';

const api = axios.create({ baseURL: import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api' });
export const listDocuments = async () => (await api.get('/documents')).data;
export const uploadDocument = async (file, onUploadProgress) => {
  const form = new FormData(); form.append('file', file);
  return (await api.post('/documents/upload', form, { onUploadProgress })).data;
};
export const deleteDocument = async id => (await api.delete(`/documents/${id}`)).data;
export const sendChat = async payload => (await api.post('/chat', payload)).data;
export const errorMessage = error => error.response?.data?.detail || error.message || 'Something went wrong.';
