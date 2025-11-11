<template>
  <div class="register-container">
    <div class="register-box">
      <h2>Register</h2>
      <form @submit.prevent="handleRegister">
        <div class="form-group">
          <label for="email">Email</label>
          <input
            v-model="email"
            type="email"
            id="email"
            placeholder="Enter your email"
            required
          />
        </div>
        <div class="form-group">
          <label for="password">Password</label>
          <input
            v-model="password"
            type="password"
            id="password"
            placeholder="Enter your password (min 8 chars)"
            required
            minlength="8"
          />
        </div>
        <div class="form-group">
          <label for="role">I am a...</label>
          <select v-model="role" id="role" required>
            <option value="">Select a role</option>
            <option value="Freelancer">Freelancer</option>
            <option value="Employer">Employer</option>
          </select>
        </div>
        <button type="submit" :disabled="loading" class="btn-submit">
          {{ loading ? 'Registering...' : 'Register' }}
        </button>
      </form>
      <p class="link-text">
        Already have an account? <router-link to="/login">Login here</router-link>
      </p>
      <p v-if="error" class="error">{{ error }}</p>
      <p v-if="success" class="success">Registration successful! Redirecting...</p>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useAuthStore } from '@/store/authStore'
import { useRouter } from 'vue-router'

const email = ref('')
const password = ref('')
const role = ref('')
const loading = ref(false)
const error = ref('')
const success = ref(false)

const authStore = useAuthStore()
const router = useRouter()

const handleRegister = async () => {
  error.value = ''
  success.value = false
  loading.value = true

  const result = await authStore.register(email.value, password.value, role.value)
  
  if (result) {
    success.value = true
    setTimeout(() => {
      router.push('/login')
    }, 1500)
  } else {
    error.value = 'Registration failed. Please try again.'
  }
  
  loading.value = false
}
</script>

<style scoped>
.register-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 60vh;
}

.register-box {
  background: white;
  padding: 2rem;
  border-radius: 8px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
  width: 100%;
  max-width: 400px;
}

h2 {
  margin-bottom: 1.5rem;
  color: #333;
  text-align: center;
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
select {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 1rem;
  box-sizing: border-box;
}

input:focus,
select:focus {
  outline: none;
  border-color: #007bff;
  box-shadow: 0 0 5px rgba(0, 123, 255, 0.2);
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
}

.btn-submit:hover:not(:disabled) {
  background: #0056b3;
}

.btn-submit:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.link-text {
  text-align: center;
  margin-top: 1rem;
  color: #666;
}

.link-text a {
  color: #007bff;
  text-decoration: none;
}

.link-text a:hover {
  text-decoration: underline;
}

.error {
  color: #ff6b6b;
  margin-top: 1rem;
  text-align: center;
}

.success {
  color: #51cf66;
  margin-top: 1rem;
  text-align: center;
}
</style>
