import http from './http'

export const getAllSkillTags = () => {
  return http.get('/skill-tags').then(r => r.data)
}

export const createSkillTag = (name, category) => {
  return http.post('/skill-tags', {
    name,
    category
  }).then(r => r.data)
}
