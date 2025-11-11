import http from './http'

export const createProject = (projectData) => {
  return http.post('/projects', projectData)
}

export const getMyProjects = (skip = 0, limit = 20) => {
  return http.get('/projects/my', { params: { skip, limit } })
}

export const getProjects = (skip = 0, limit = 20, statusFilter = null) => {
  return http.get('/projects', { 
    params: { skip, limit, status_filter: statusFilter } 
  })
}

export const getProject = (projectId) => {
  return http.get(`/projects/${projectId}`)
}

export const updateProject = (projectId, projectData) => {
  return http.put(`/projects/${projectId}`, projectData)
}

export const submitProposal = (projectId, proposalData) => {
  return http.post(`/projects/${projectId}/proposals`, proposalData)
}

export const getProjectProposals = (projectId) => {
  return http.get(`/projects/${projectId}/proposals`)
}

export const updateProposalStatus = (proposalId, status) => {
  return http.patch(`/proposals/${proposalId}/status`, { status })
}

export const withdrawProposal = (proposalId) => {
  return http.delete(`/proposals/${proposalId}`)
}
