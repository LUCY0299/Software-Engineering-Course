import http from './http'

export const createProject = (projectData) => {
  return http.post('/projects', projectData).then(r => r.data)
}

export const getMyProjects = (skip = 0, limit = 20) => {
  return http.get('/projects/my', { params: { skip, limit } }).then(r => r.data)
}

export const getProjects = (skip = 0, limit = 20, statusFilter = null) => {
  return http.get('/projects', { 
    params: { skip, limit, status_filter: statusFilter } 
  }).then(r => r.data)
}

export const getProject = (projectId) => {
  return http.get(`/projects/${projectId}`).then(r => r.data)
}

export const updateProject = (projectId, projectData) => {
  return http.put(`/projects/${projectId}`, projectData).then(r => r.data)
}

export const submitProposal = (projectId, proposalData) => {
  return http.post(`/projects/${projectId}/proposals`, proposalData).then(r => r.data)
}

export const getProjectProposals = (projectId) => {
  return http.get(`/projects/${projectId}/proposals`).then(r => r.data)
}

export const updateProposalStatus = (proposalId, status) => {
  return http.patch(`/proposals/${proposalId}/status`, { status }).then(r => r.data)
}

export const withdrawProposal = (proposalId) => {
  return http.delete(`/proposals/${proposalId}`).then(r => r.data)
