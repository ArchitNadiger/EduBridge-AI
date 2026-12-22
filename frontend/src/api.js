const API_BASE = '/api';

export function getToken() {
  return localStorage.getItem('edubridge_token');
}

export function setToken(token) {
  if (token) localStorage.setItem('edubridge_token', token);
  else localStorage.removeItem('edubridge_token');
}

export function getAdminToken() {
  return localStorage.getItem('edubridge_admin_token');
}

export function setAdminToken(token) {
  if (token) localStorage.setItem('edubridge_admin_token', token);
  else localStorage.removeItem('edubridge_admin_token');
}

async function requestWithToken(path, token, options = {}) {
  const headers = { ...(options.headers || {}) };
  if (!(options.body instanceof FormData)) {
    headers['Content-Type'] = 'application/json';
  }
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }

  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const err = new Error(data.detail || `Request failed (${res.status})`);
    err.status = res.status;
    throw err;
  }
  return data;
}

async function request(path, options = {}) {
  return requestWithToken(path, getToken(), options);
}

async function adminRequest(path, options = {}) {
  return requestWithToken(path, getAdminToken(), options);
}

async function adminDownload(path, filename) {
  const token = getAdminToken();
  const headers = token ? { Authorization: `Bearer ${token}` } : {};
  const res = await fetch(`${API_BASE}${path}`, { headers });
  if (!res.ok) {
    const data = await res.json().catch(() => ({}));
    throw new Error(data.detail || `Export failed (${res.status})`);
  }
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}

function buildQuery(params = {}) {
  const usp = new URLSearchParams();
  Object.entries(params).forEach(([k, v]) => {
    if (v !== undefined && v !== null && v !== '') usp.set(k, String(v));
  });
  const qs = usp.toString();
  return qs ? `?${qs}` : '';
}

export const api = {
  // Auth & Profile
  demoLogin: () => request('/auth/demo', { method: 'POST' }),
  login: (body) => request('/auth/login', { method: 'POST', body: JSON.stringify(body) }),
  register: (body) => request('/auth/register', { method: 'POST', body: JSON.stringify(body) }),
  getProfile: () => request('/profile'),
  updateProfile: (body) => request('/profile', { method: 'PUT', body: JSON.stringify(body) }),
  completeOnboarding: (body) => request('/onboarding', { method: 'POST', body: JSON.stringify(body) }),

  // Central Student Skill Profile
  getTaxonomy: () => request('/skills/taxonomy'),
  getSkillProfile: () => request('/skills/profile'),
  addSkill: (body) => request('/skills/profile', { method: 'POST', body: JSON.stringify(body) }),
  deleteSkill: (id) => request(`/skills/profile/${id}`, { method: 'DELETE' }),

  // Dashboard, Analytics & Gamification
  getDashboard: () => request('/dashboard'),
  getAnalytics: () => request('/analytics'),
  getAchievements: () => request('/achievements'),
  getAiStatus: () => request('/system/ai-status'),

  // Roadmaps & Learning Resources
  getRoadmaps: () => request('/roadmaps'),
  generateRoadmap: (body) => request('/roadmaps/generate', { method: 'POST', body: JSON.stringify(body) }),
  toggleRoadmapStep: (id, week) => request(`/roadmaps/${id}/step/${week}`, { method: 'PATCH' }),
  updateTopicStatus: (roadmapId, topicId, status) =>
    request(`/roadmaps/${roadmapId}/topics/${topicId}`, { method: 'PATCH', body: JSON.stringify({ status }) }),
  getTopicDetail: (topicId) => request(`/roadmaps/topics/${topicId}`),
  getResources: (params) => request(`/resources${buildQuery(params)}`),
  toggleResource: (id, body) => request(`/resources/${id}/toggle`, { method: 'POST', body: JSON.stringify(body) }),

  // Six Game Modes & Knowledge-Gap Analysis
  getGamesOverview: () => request('/games/overview'),
  getGameChallenges: (gameType, params) => request(`/games/${gameType}/challenges${buildQuery(params)}`),
  generateAiChallenge: (gameType, body) =>
    request(`/games/${gameType}/generate`, { method: 'POST', body: JSON.stringify(body) }),
  submitGame: (body) => request('/games/submit', { method: 'POST', body: JSON.stringify(body) }),
  getGameAttempts: () => request('/games/attempts'),
  getAttemptDetail: (id) => request(`/games/attempts/${id}`),
  getKnowledgeGaps: () => request('/knowledge-gaps'),
  analyzeKnowledgeGaps: () => request('/knowledge-gaps/analyze', { method: 'POST' }),

  // Resume Processing & Skill Review
  uploadResume: (file) => {
    const fd = new FormData();
    fd.append('file', file);
    return request('/resumes/upload', { method: 'POST', body: fd });
  },
  analyzeResumeText: (body) => request('/resumes/analyze-text', { method: 'POST', body: JSON.stringify(body) }),
  getResumes: () => request('/resumes'),
  reprocessResume: (id) => request(`/resumes/${id}/reprocess`, { method: 'POST' }),
  confirmResumeSkills: (id, body) =>
    request(`/resumes/${id}/confirm-skills`, { method: 'POST', body: JSON.stringify(body) }),
  deleteResume: (id) => request(`/resumes/${id}`, { method: 'DELETE' }),

  // Internships, Projects, Events, Guidance
  getInternships: (params) => request(`/internships/recommendations${buildQuery(params)}`),
  saveOpportunity: (body) => request('/opportunities/save', { method: 'POST', body: JSON.stringify(body) }),
  getProjects: (params) => request(`/projects/recommendations${buildQuery(params)}`),
  updateProjectProgress: (slug, body) =>
    request(`/projects/${slug}/progress`, { method: 'POST', body: JSON.stringify(body) }),
  getEvents: (params) => request(`/events/recommendations${buildQuery(params)}`),
  generateGuidance: (body) => request('/guidance/generate', { method: 'POST', body: JSON.stringify(body) }),

  // Career roles + companies
  getRoles: () => request('/roles'),
  getRoleInfo: (name) => request(`/role-info${buildQuery({ name })}`),
  getCompanies: (params) => request(`/companies${buildQuery(params)}`),
  refreshCompany: (slug, force = false) => request(`/companies/${slug}/refresh${buildQuery({ force: force ? 'true' : '' })}`, { method: 'POST' }),

  // Job Board (live openings matched to the skill profile)
  getJobs: (params) => request(`/jobs${buildQuery(params)}`),
  refreshJobs: (force = false, fromResume = false) => request(`/jobs/refresh${buildQuery({ force: force ? 'true' : '', from_resume: fromResume ? 'true' : '' })}`, { method: 'POST' }),
  getJobMarket: () => request('/jobs/market'),
  getJobTracker: () => request('/jobs/tracker'),
  getJob: (slug) => request(`/jobs/${slug}`),
  trackJob: (slug, status) => request(`/jobs/${slug}/track`, { method: 'POST', body: JSON.stringify({ status }) }),
};

export const adminApi = {
  // Admin Auth
  login: (body) => adminRequest('/admin/auth/login', { method: 'POST', body: JSON.stringify(body) }),
  logout: () => adminRequest('/admin/auth/logout', { method: 'POST' }),
  me: () => adminRequest('/admin/auth/me'),
  changePassword: (body) => adminRequest('/admin/auth/change-password', { method: 'POST', body: JSON.stringify(body) }),
  getDashboard: () => adminRequest('/admin/dashboard'),

  // Student Management
  getStudents: (params) => adminRequest(`/admin/students${buildQuery(params)}`),
  getStudent: (id) => adminRequest(`/admin/students/${id}`),
  updateStudentStatus: (id, body) =>
    adminRequest(`/admin/students/${id}/status`, { method: 'PATCH', body: JSON.stringify(body) }),
  deleteStudent: (id) => adminRequest(`/admin/students/${id}`, { method: 'DELETE' }),

  // Dataset Management
  getChallenges: (params) => adminRequest(`/admin/challenges${buildQuery(params)}`),
  createChallenge: (body) => adminRequest('/admin/challenges', { method: 'POST', body: JSON.stringify(body) }),
  updateChallenge: (id, body) => adminRequest(`/admin/challenges/${id}`, { method: 'PUT', body: JSON.stringify(body) }),
  deleteChallenge: (id) => adminRequest(`/admin/challenges/${id}`, { method: 'DELETE' }),

  getQuizzes: (params) => adminRequest(`/admin/quizzes${buildQuery(params)}`),
  createQuiz: (body) => adminRequest('/admin/quizzes', { method: 'POST', body: JSON.stringify(body) }),
  updateQuiz: (id, body) => adminRequest(`/admin/quizzes/${id}`, { method: 'PUT', body: JSON.stringify(body) }),
  deleteQuiz: (id) => adminRequest(`/admin/quizzes/${id}`, { method: 'DELETE' }),

  getResources: (params) => adminRequest(`/admin/resources${buildQuery(params)}`),
  createResource: (body) => adminRequest('/admin/resources', { method: 'POST', body: JSON.stringify(body) }),
  updateResource: (id, body) => adminRequest(`/admin/resources/${id}`, { method: 'PUT', body: JSON.stringify(body) }),
  deleteResource: (id) => adminRequest(`/admin/resources/${id}`, { method: 'DELETE' }),

  getDatasetStats: () => adminRequest('/admin/datasets/stats'),
  importDataset: (body) => adminRequest('/admin/datasets/import', { method: 'POST', body: JSON.stringify(body) }),
  exportDataset: (datasetType, format = 'json') =>
    adminDownload(`/admin/datasets/export${buildQuery({ dataset_type: datasetType, format })}`, `${datasetType}.${format}`),

  // Internships & Events
  getInternships: (params) => adminRequest(`/admin/internships${buildQuery(params)}`),
  createInternship: (body) => adminRequest('/admin/internships', { method: 'POST', body: JSON.stringify(body) }),
  updateInternship: (id, body) =>
    adminRequest(`/admin/internships/${id}`, { method: 'PUT', body: JSON.stringify(body) }),
  toggleInternshipPublish: (id, is_published) =>
    adminRequest(`/admin/internships/${id}/publish`, { method: 'PATCH', body: JSON.stringify({ is_published }) }),
  deleteInternship: (id) => adminRequest(`/admin/internships/${id}`, { method: 'DELETE' }),

  getEvents: (params) => adminRequest(`/admin/events${buildQuery(params)}`),
  createEvent: (body) => adminRequest('/admin/events', { method: 'POST', body: JSON.stringify(body) }),
  updateEvent: (id, body) => adminRequest(`/admin/events/${id}`, { method: 'PUT', body: JSON.stringify(body) }),
  toggleEventPublish: (id, is_published) =>
    adminRequest(`/admin/events/${id}/publish`, { method: 'PATCH', body: JSON.stringify({ is_published }) }),
  deleteEvent: (id) => adminRequest(`/admin/events/${id}`, { method: 'DELETE' }),

  // Analytics, Settings & Audit Logs
  getAnalytics: (params) => adminRequest(`/admin/analytics${buildQuery(params)}`),
  exportAnalytics: (params, format = 'json') =>
    adminDownload(`/admin/analytics/export${buildQuery({ ...params, format })}`, `edubridge-analytics.${format}`),
  getSettings: () => adminRequest('/admin/settings'),
  updateSettings: (settings) => adminRequest('/admin/settings', { method: 'PUT', body: JSON.stringify({ settings }) }),
  getAuditLogs: (params) => adminRequest(`/admin/audit-logs${buildQuery(params)}`),
};
