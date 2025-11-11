<template>
  <div class="edit-profile-container">
    <div class="edit-profile-box">
      <h2>{{ profile ? 'Edit Profile' : 'Create Profile' }}</h2>
      
      <div v-if="error" class="error">{{ error }}</div>
      
      <form @submit.prevent="handleSubmit">
        <div class="form-group">
          <label for="fullName">Full Name</label>
          <input
            v-model="form.full_name"
            type="text"
            id="fullName"
            placeholder="Enter your full name"
          />
        </div>

        <div class="form-group">
          <label for="bio">Bio</label>
          <textarea
            v-model="form.bio"
            id="bio"
            placeholder="Tell us about yourself"
            rows="4"
          ></textarea>
        </div>

        <div class="form-group">
          <label for="phone">Phone</label>
          <input
            v-model="form.phone"
            type="tel"
            id="phone"
            placeholder="Enter your phone number"
          />
        </div>

        <div v-if="authStore.userRole === 'Freelancer'" class="form-group">
          <label>Skills</label>
          <div class="skills-input">
            <input
              v-model="skillInput"
              type="text"
              placeholder="Search or add a skill"
              @keyup="filterSkills"
              @keyup.enter="addSkill"
            />
            <button type="button" @click="addSkill" class="btn-add">Add Skill</button>
          </div>
          <div v-if="filteredSkillTags.length > 0 && skillInput" class="skill-suggestions">
            <div
              v-for="tag in filteredSkillTags"
              :key="tag.tag_id"
              @click="addSkillFromSuggestion(tag)"
              class="suggestion-item"
            >
              {{ tag.name }}
            </div>
          </div>
          <div v-if="form.skills && form.skills.length > 0" class="skill-list">
            <span v-for="(skill, index) in form.skills" :key="index" class="skill-tag">
              {{ skill }}
              <button type="button" @click="removeSkill(index)" class="remove-btn">×</button>
            </span>
          </div>
        </div>

        <button type="submit" :disabled="loading" class="btn-submit">
          {{ loading ? 'Saving...' : profile ? 'Update Profile' : 'Create Profile' }}
        </button>

        <router-link to="/profile" class="btn-back">Back to Profile</router-link>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useAuthStore } from '@/store/authStore'
import { getProfile, createProfile, updateProfile, updateSkills } from '@/api/profile'
import { getAllSkillTags } from '@/api/tags'
import { useRouter } from 'vue-router'

const authStore = useAuthStore()
const router = useRouter()

const profile = ref(null)
const loading = ref(false)
const error = ref('')
const skillInput = ref('')
const skillTags = ref([])

const form = ref({
  full_name: '',
  bio: '',
  phone: '',
  skills: []
})

const filteredSkillTags = computed(() => {
  if (!skillInput.value) return []
  return skillTags.value.filter(tag =>
    tag.name.toLowerCase().includes(skillInput.value.toLowerCase()) &&
    !form.value.skills.includes(tag.name)
  )
})

onMounted(async () => {
  try {
    // 取得可用技能標籤
    const tagsResponse = await getAllSkillTags()
    skillTags.value = tagsResponse.data
  } catch (err) {
    console.error('Failed to load skill tags:', err)
  }

  try {
    const response = await getProfile()
    if (response.data) {
      profile.value = response.data
      form.value.full_name = response.data.full_name || ''
      form.value.bio = response.data.bio || ''
      form.value.phone = response.data.phone || ''
      
      if (response.data.skills) {
        form.value.skills = response.data.skills.map(s => s.tag.name)
      }
    }
  } catch (err) {
    console.log('No profile found yet')
  }
})

const filterSkills = () => {
  // Already computed by computed property
}

const addSkill = () => {
  if (skillInput.value && !form.value.skills.includes(skillInput.value)) {
    form.value.skills.push(skillInput.value)
    skillInput.value = ''
  }
}

const addSkillFromSuggestion = (tag) => {
  if (!form.value.skills.includes(tag.name)) {
    form.value.skills.push(tag.name)
    skillInput.value = ''
  }
}

const removeSkill = (index) => {
  form.value.skills.splice(index, 1)
}

const handleSubmit = async () => {
  error.value = ''
  loading.value = true

  try {
    const profileData = {
      full_name: form.value.full_name,
      bio: form.value.bio,
      phone: form.value.phone
    }

    if (profile.value) {
      await updateProfile(profileData)
    } else {
      await createProfile(profileData)
    }

    // Update skills if freelancer
    if (authStore.userRole === 'Freelancer' && form.value.skills.length > 0) {
      const skillTagIds = []
      for (const skillName of form.value.skills) {
        const tag = skillTags.value.find(t => t.name === skillName)
        if (tag) {
          skillTagIds.push(tag.tag_id)
        }
      }
      if (skillTagIds.length > 0) {
        await updateSkills(skillTagIds)
      }
    }

    router.push('/profile')
  } catch (err) {
    error.value = 'Failed to save profile'
    console.error(err)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.edit-profile-container {
  display: flex;
  justify-content: center;
  margin: 2rem 0;
}

.edit-profile-box {
  background: white;
  padding: 2rem;
  border-radius: 8px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
  width: 100%;
  max-width: 600px;
}

h2 {
  margin-bottom: 1.5rem;
  color: #333;
}

.form-group {
  margin-bottom: 1.5rem;
}

label {
  display: block;
  margin-bottom: 0.5rem;
  color: #333;
  font-weight: 500;
}

input,
textarea {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 1rem;
  box-sizing: border-box;
  font-family: inherit;
}

input:focus,
textarea:focus {
  outline: none;
  border-color: #007bff;
  box-shadow: 0 0 5px rgba(0, 123, 255, 0.2);
}

.skills-input {
  display: flex;
  gap: 0.5rem;
  margin-bottom: 1rem;
  position: relative;
}

.skills-input input {
  flex: 1;
}

.btn-add {
  padding: 0.75rem 1rem;
  background: #28a745;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-weight: 600;
}

.btn-add:hover {
  background: #218838;
}

.skill-suggestions {
  background: white;
  border: 1px solid #ddd;
  border-radius: 4px;
  max-height: 200px;
  overflow-y: auto;
  margin-bottom: 1rem;
  position: absolute;
  top: 100%;
  left: 0;
  right: 80px;
  z-index: 10;
}

.suggestion-item {
  padding: 0.75rem;
  cursor: pointer;
  border-bottom: 1px solid #eee;
}

.suggestion-item:hover {
  background: #f5f5f5;
}

.suggestion-item:last-child {
  border-bottom: none;
}

.skill-list {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}

.skill-tag {
  background: #e7f3ff;
  color: #007bff;
  padding: 0.5rem 0.75rem;
  border-radius: 20px;
  font-size: 0.9rem;
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
}

.remove-btn {
  background: none;
  border: none;
  color: #007bff;
  cursor: pointer;
  font-size: 1.2rem;
  padding: 0;
  margin-left: 0.25rem;
}

.remove-btn:hover {
  color: #0056b3;
}

.btn-submit {
  width: 100%;
  padding: 0.75rem;
  background: #007bff;
  color: white;
  border: none;
  border-radius: 4px;
  font-weight: 600;
  cursor: pointer;
  font-size: 1rem;
  margin-bottom: 1rem;
}

.btn-submit:hover:not(:disabled) {
  background: #0056b3;
}

.btn-submit:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.btn-back {
  display: inline-block;
  color: #007bff;
  text-decoration: none;
  font-weight: 500;
}

.btn-back:hover {
  text-decoration: underline;
}

.error {
  background: #ffe7e7;
  color: #ff6b6b;
  padding: 1rem;
  border-radius: 4px;
  margin-bottom: 1.5rem;
}
</style>
