import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/store/authStore'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: () => import('@/views/HomeView.vue')
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/auth/LoginView.vue')
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/auth/RegisterView.vue')
  },
  {
    path: '/profile',
    name: 'Profile',
    component: () => import('@/views/profile/ProfileView.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/profile/edit',
    name: 'EditProfile',
    component: () => import('@/views/profile/EditProfileView.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/projects/create',
    name: 'CreateProject',
    component: () => import('@/views/project/CreateProjectView.vue'),
    meta: { requiresAuth: true, requiresEmployer: true }
  },
  {
    path: '/my-projects',
    name: 'MyProjects',
    component: () => import('@/views/project/MyProjectsView.vue'),
    meta: { requiresAuth: true, requiresEmployer: true }
  },
  {
    path: '/projects/:projectId',
    name: 'ProjectDetail',
    component: () => import('@/views/project/ProjectDetailView.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/projects',
    name: 'Projects',
    component: () => import('@/views/project/ProjectsView.vue'),
    meta: { requiresAuth: true, requiresFreelancer: true }
  },
  {
    path: '/contracts/create/:projectId',
    name: 'CreateContract',
    component: () => import('@/views/contract/CreateContractView.vue'),
    meta: { requiresAuth: true, requiresEmployer: true }
  },
  {
    path: '/my-contracts',
    name: 'MyContracts',
    component: () => import('@/views/contract/MyContractsView.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/contracts/:contractId',
    name: 'ContractDetail',
    component: () => import('@/views/contract/ContractDetailView.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/messages/rooms',
    name: 'ChatRooms',
    component: () => import('@/views/chat/ChatRoomsView.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/messages/rooms/:roomId',
    name: 'ChatRoom',
    component: () => import('@/views/chat/ChatRoomView.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/notifications',
    name: 'Notifications',
    component: () => import('@/views/notifications/NotificationsView.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/recommendations/jobs',
    name: 'JobRecommendations',
    component: () => import('@/views/recommendations/JobRecommendationsView.vue'),
    meta: { requiresAuth: true, requiresFreelancer: true }
  },
  {
    path: '/recommendations/freelancers',
    name: 'FreelancerRecommendations',
    component: () => import('@/views/recommendations/FreelancerRecommendationsView.vue'),
    meta: { requiresAuth: true, requiresEmployer: true }
  }
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes
})

// 路由守衛
router.beforeEach((to, from, next) => {
  const authStore = useAuthStore()
  
  // 檢查是否需要認證
  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    next('/login')
    return
  }

  // 檢查是否需要僱主身份
  if (to.meta.requiresEmployer && authStore.userRole !== 'Employer') {
    next('/')
    return
  }

  // 檢查是否需要自由工作者身份
  if (to.meta.requiresFreelancer && authStore.userRole !== 'Freelancer') {
    next('/')
    return
  }

  next()
})

export default router
