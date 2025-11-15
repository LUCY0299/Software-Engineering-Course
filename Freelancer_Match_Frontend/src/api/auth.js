import http from './http'

export const login = (email, password) => {
  const formData = new FormData()
  formData.append('username', email)
  formData.append('password', password)
  
  return http.post('/auth/token', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  }).then(r => r.data)
}

export const register = (email, password, role) => {
  return http.post('/auth/register', {
    email,
    password,
    role
  }).then(r => r.data)
}

export const getCurrentUser = () => {
  return http.get('/auth/me').then(r => r.data)
}
