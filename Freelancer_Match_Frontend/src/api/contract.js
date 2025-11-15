import { httpClient } from './http'

// Contract endpoints
export const createContract = (data) => {
  return httpClient.post('/contracts', data).then(r => r.data)
}

export const getMyContracts = (skip = 0, limit = 20) => {
  return httpClient.get('/contracts/my', {
    params: { skip, limit }
  }).then(r => r.data)
}

export const getContract = (contractId) => {
  return httpClient.get(`/contracts/${contractId}`).then(r => r.data)
}

export const updateContract = (contractId, data) => {
  return httpClient.put(`/contracts/${contractId}`, data).then(r => r.data)
}

export const updateContractStatus = (contractId, status) => {
  return httpClient.patch(`/contracts/${contractId}/status`, { status }).then(r => r.data)
}

// Deliverable endpoints
export const submitDeliverable = (data) => {
  return httpClient.post('/deliverables', data).then(r => r.data)
}

export const getContractDeliverables = (contractId) => {
  return httpClient.get(`/deliverables/contract/${contractId}`).then(r => r.data)
}

export const updateDeliverableStatus = (deliverableId, status, rejectionReason = null) => {
  const data = { status }
  if (rejectionReason) {
    data.rejection_reason = rejectionReason
  }
  return httpClient.patch(`/deliverables/${deliverableId}/status`, data).then(r => r.data)
}
