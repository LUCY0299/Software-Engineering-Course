<template>
  <div class="app">
    <nav class="navbar">
      <div class="nav-container">
        <router-link to="/" class="logo">Freelancer Match</router-link>
        <ul class="nav-menu">
          <li v-if="!authStore.isAuthenticated">
            <router-link to="/login">Login</router-link>
          </li>
          <li v-if="!authStore.isAuthenticated">
            <router-link to="/register">Register</router-link>
          </li>
          <li v-if="authStore.isAuthenticated && authStore.userRole === 'Freelancer'">
            <router-link to="/projects">Browse Projects</router-link>
          </li>
          <li v-if="authStore.isAuthenticated && authStore.userRole === 'Freelancer'">
            <router-link to="/recommendations/jobs">Job Recommendations</router-link>
          </li>
          <li v-if="authStore.isAuthenticated && authStore.userRole === 'Employer'">
            <router-link to="/my-projects">My Projects</router-link>
          </li>
          <li v-if="authStore.isAuthenticated && authStore.userRole === 'Employer'">
            <router-link to="/recommendations/freelancers">Freelancer Recommendations</router-link>
          </li>
          <li v-if="authStore.isAuthenticated && authStore.userRole === 'Employer'">
            <router-link to="/projects/create" class="btn-create-nav">+ Create Project</router-link>
          </li>
          <li v-if="authStore.isAuthenticated">
            <router-link to="/my-contracts">Contracts</router-link>
          </li>
          <li v-if="authStore.isAuthenticated">
            <router-link to="/messages/rooms">Messages</router-link>
          </li>
          <li v-if="authStore.isAuthenticated">
            <router-link to="/messages/rooms">Messages</router-link>
          </li>
          <li v-if="authStore.isAuthenticated">
            <router-link to="/notifications">Notifications</router-link>
          </li>
          <li v-if="authStore.isAuthenticated" class="notification-icon-wrapper">
            <NotificationBell />
          </li>
          <li v-if="authStore.isAuthenticated">
            <button @click="logout" class="logout-btn">Logout</button>
          </li>
        </ul>
      </div>
    </nav>
    <main class="main-content">
      <router-view />
    </main>
  </div>
</template>

<script setup>
import { useAuthStore } from '@/store/authStore'
import { useRouter } from 'vue-router'
import NotificationBell from '@/components/NotificationBell.vue'

const authStore = useAuthStore()
const router = useRouter()

const logout = () => {
  authStore.logout()
  router.push('/login')
}
</script>

<style scoped>
.app {
  min-height: 100vh;
  background: #f5f5f5;
}

.navbar {
  background: white;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  position: sticky;
  top: 0;
  z-index: 100;
}

.nav-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 1rem 2rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.logo {
  font-size: 1.5rem;
  font-weight: bold;
  color: #333;
  text-decoration: none;
}

.nav-menu {
  list-style: none;
  display: flex;
  gap: 2rem;
  align-items: center;
  margin: 0;
  padding: 0;
}

.nav-menu a {
  color: #333;
  text-decoration: none;
  font-weight: 500;
}

.nav-menu a:hover {
  color: #007bff;
}

.btn-create-nav {
  background: #28a745 !important;
  color: white !important;
  padding: 0.5rem 1rem;
  border-radius: 4px;
  display: inline-block;
}

.btn-create-nav:hover {
  background: #218838 !important;
}

.notification-icon-wrapper {
  display: flex;
  align-items: center;
}

.logout-btn {
  background: #ff6b6b;
  color: white;
  border: none;
  padding: 0.5rem 1rem;
  border-radius: 4px;
  cursor: pointer;
  font-weight: 500;
}

.logout-btn:hover {
  background: #ff5252;
}

.main-content {
  max-width: 1200px;
  margin: 2rem auto;
  padding: 0 2rem;
}
</style>
