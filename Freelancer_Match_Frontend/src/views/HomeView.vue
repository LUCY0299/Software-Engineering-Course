<template>
  <div class="home">
    <div class="container">
      <h1>Welcome to Freelancer Match</h1>
      <p v-if="!authStore.isAuthenticated" class="subtitle">
        Connect with talented freelancers or find exciting projects
      </p>
      <p v-else class="subtitle">
        Welcome back, {{ authStore.user?.email }}!
      </p>
      
      <div v-if="!authStore.isAuthenticated" class="action-buttons">
        <router-link to="/login" class="btn btn-primary">Login</router-link>
        <router-link to="/register" class="btn btn-secondary">Register</router-link>
      </div>
      <div v-else class="action-buttons">
        <router-link to="/profile" class="btn btn-primary">View Profile</router-link>
        <router-link to="/profile/edit" class="btn btn-secondary">Edit Profile</router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useAuthStore } from '@/store/authStore'

const authStore = useAuthStore()
</script>

<style scoped>
.home {
  text-align: center;
  padding: 4rem 2rem;
}

.container {
  max-width: 600px;
  margin: 0 auto;
}

h1 {
  font-size: 3rem;
  color: #333;
  margin-bottom: 1rem;
}

.subtitle {
  font-size: 1.2rem;
  color: #666;
  margin-bottom: 2rem;
}

.action-buttons {
  display: flex;
  gap: 1rem;
  justify-content: center;
  margin-top: 2rem;
}

.btn {
  padding: 0.75rem 1.5rem;
  border-radius: 4px;
  text-decoration: none;
  font-weight: 600;
  border: none;
  cursor: pointer;
  font-size: 1rem;
}

.btn-primary {
  background: #007bff;
  color: white;
}

.btn-primary:hover {
  background: #0056b3;
}

.btn-secondary {
  background: #6c757d;
  color: white;
}

.btn-secondary:hover {
  background: #545b62;
}
</style>
