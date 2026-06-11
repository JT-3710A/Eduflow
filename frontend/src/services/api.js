import axios from 'axios';

const apiClient = axios.create({
  baseURL: process.env.REACT_APP_API_URL || 'http://localhost:8000/api',
  headers: { 'Content-Type': 'application/json' },
});

// Intercept errors globally
apiClient.interceptors.response.use(
  res => res,
  err => {
    console.error('API Error:', err.response?.data || err.message);
    return Promise.reject(err);
  }
);

export const api = {
  // ── Notebooks ────────────────────────────────────────────────────────
  getNotebooks: () =>
    apiClient.get('/notebooks').then(r => r.data.notebooks),
  getNotebook: (id) =>
    apiClient.get(`/notebooks/${id}`).then(r => r.data.notebook),
  createNotebook: (name) =>
    apiClient.post('/notebooks', { name }).then(r => r.data.notebook),
  deleteNotebook: (id) =>
    apiClient.delete(`/notebooks/${id}`).then(r => r.data),

  // ── Documents (scoped to notebook) ───────────────────────────────────
  getDocuments: (notebookId) =>
    apiClient
      .get('/documents/status', { params: { notebook_id: notebookId } })
      .then(r => r.data),
  uploadDocuments: (formData) =>
    // notebookId must already be appended to formData before calling this
    apiClient
      .post('/documents/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      .then(r => r.data),
  resetKnowledgeBase: (notebookId) =>
    apiClient.post('/documents/reset', { notebook_id: notebookId }).then(r => r.data),

  // ── Chat ─────────────────────────────────────────────────────────────
  chat: async (message, notebookId) => {
    const response = await apiClient.post('/chat', { message, notebook_id: notebookId });
    const data = response.data;
    if (data.success === false) {
      // Propagate backend error message to caller
      throw new Error(data.message || data.error || 'Chat request failed');
    }
    return data;
  },

  // ── Quiz ─────────────────────────────────────────────────────────────
  generateQuiz: (topic, notebookId, numQuestions = 7) =>
    apiClient.post('/quiz/generate', { topic, notebook_id: notebookId, num_questions: numQuestions }).then(r => r.data),
  evaluateQuiz: (data) =>
    apiClient.post('/quiz/submit', data).then(r => r.data),
  getQuizHistory: (notebookId) =>
    apiClient
      .get('/quiz/history', { params: { notebook_id: notebookId } })
      .then(r => r.data),

  // ── Gap Analysis ─────────────────────────────────────────────────────
  getGapAnalysis: (notebookId) =>
    apiClient
      .get('/gap/analysis', { params: { notebook_id: notebookId } })
      .then(r => r.data),
  getPerformance: (notebookId) =>
    apiClient
      .get('/gap/performance', { params: { notebook_id: notebookId } })
      .then(r => r.data),
};

export default api;
