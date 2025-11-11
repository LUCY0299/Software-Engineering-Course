<template>
  <div class="profile-container">
    <div class="profile-box">
      <h2>My Profile</h2>
      
      <div v-if="loading" class="loading">Loading profile...</div>
      <div v-else-if="!profile" class="no-profile">
        <p>You haven't created a profile yet.</p>
        <router-link to="/profile/edit" class="btn btn-primary">Create Profile</router-link>
      </div>
      <div v-else class="profile-content">
        <div class="profile-info">
          <p><strong>User ID:</strong> {{ profile.user_id }}</p>
          <p><strong>Full Name:</strong> {{ profile.full_name || 'N/A' }}</p>
          <p><strong>Bio:</strong> {{ profile.bio || 'N/A' }}</p>
          <p><strong>Phone:</strong> {{ profile.phone || 'N/A' }}</p>
          
          <div v-if="profile.skills && profile.skills.length > 0" class="skills">
            <h3>Skills</h3>
            <div class="skill-list">
              <span v-for="skill in profile.skills" :key="skill.user_skill_tag_id" class="skill-tag">
                {{ skill.tag.name }}
              </span>
            </div>
          </div>
        </div>
        
        <router-link to="/profile/edit" class="btn btn-primary">Edit Profile</router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getProfile } from '@/api/profile'

const profile = ref(null)
const loading = ref(true)
const error = ref('')

onMounted(async () => {
  try {
    const response = await getProfile()
    profile.value = response.data
  } catch (err) {
    error.value = 'Failed to load profile'
    console.error(err)
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.profile-container {
  display: flex;
  justify-content: center;
  margin: 2rem 0;
}

.profile-box {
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

.loading,
.no-profile {
  text-align: center;
  padding: 2rem;
  color: #666;
}

.profile-info {
  margin-bottom: 2rem;
}

.profile-info p {
  margin-bottom: 1rem;
  color: #333;
}

.skills {
  margin-top: 1.5rem;
}

.skills h3 {
  color: #333;
  margin-bottom: 1rem;
}

.skill-list {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}

.skill-tag {
  background: #e7f3ff;
  color: #007bff;
  padding: 0.5rem 1rem;
  border-radius: 20px;
  font-size: 0.9rem;
}

.btn {
  display: inline-block;
  padding: 0.75rem 1.5rem;
  background: #007bff;
  color: white;
  text-decoration: none;
  border-radius: 4px;
  font-weight: 600;
  cursor: pointer;
  border: none;
}

.btn:hover {
  background: #0056b3;
}
</style>
