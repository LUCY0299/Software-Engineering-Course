import { httpClient } from './http'

// Contract endpoints
export const createContract = (data) => {
  return httpClient.post('/contracts', data)
}

export const getMyContracts = (skip = 0, limit = 20) => {
  return httpClient.get('/contracts/my', {
    params: { skip, limit }
  })
}

export const getContract = (contractId) => {
  return httpClient.get(`/contracts/${contractId}`)
}

export const updateContract = (contractId, data) => {
  return httpClient.put(`/contracts/${contractId}`, data)
}

export const updateContractStatus = (contractId, status) => {
  return httpClient.patch(`/contracts/${contractId}/status`, { status })
}

// Deliverable endpoints
export const submitDeliverable = (data) => {
  return httpClient.post('/deliverables', data)
}

export const getContractDeliverables = (contractId) => {
  return httpClient.get(`/deliverables/contract/${contractId}`)
}

export const updateDeliverableStatus = (deliverableId, status, rejectionReason = null) => {
  const data = { status }
  if (rejectionReason) {
    data.rejection_reason = rejectionReason
  }
  return httpClient.patch(`/deliverables/${deliverableId}/status`, data)
}
