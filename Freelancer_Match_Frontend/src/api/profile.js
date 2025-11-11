import http from './http'

export const getProfile = () => {
  return http.get('/profiles/me')
}

export const createProfile = (profileData) => {
  return http.post('/profiles/me', profileData)
}

export const updateProfile = (profileData) => {
  return http.put('/profiles/me', profileData)
}

export const updateSkills = (tagIds, familiarityLevels = {}) => {
  return http.put('/profiles/freelancer/skills', {
    tag_ids: tagIds,
    familiarity_levels: familiarityLevels
  })
}
