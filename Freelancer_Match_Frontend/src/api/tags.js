import http from './http'

export const getAllSkillTags = () => {
  return http.get('/skill-tags')
}

export const createSkillTag = (name, category) => {
  return http.post('/skill-tags', {
    name,
    category
  })
}
