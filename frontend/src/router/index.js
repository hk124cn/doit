import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const routes = [
  {
    path: '/',
    redirect: '/login'
  },
  {
    path: '/login',
    name: 'login',
    component: () => import('@/views/Login.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/register',
    name: 'register',
    component: () => import('@/views/Register.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/problems',
    name: 'problems',
    component: () => import('@/views/Problems.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/problem/:id',
    name: 'problemDetail',
    component: () => import('@/views/ProblemDetail.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/challenge',
    name: 'challenge',
    component: () => import('@/views/Challenge.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/ai-config',
    name: 'aiConfig',
    component: () => import('@/views/AIConfig.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/analytics',
    name: 'analytics',
    component: () => import('@/views/Analytics.vue'),
    meta: { requiresAuth: true }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const authStore = useAuthStore()
  const token = localStorage.getItem('token')
  
  if (to.meta.requiresAuth) {
    if (token && authStore.isAuthenticated) {
      next()
    } else {
      next('/login')
    }
  } else {
    if (to.path !== '/login' && to.path !== '/register' && !token) {
      next('/login')
    } else {
      next()
    }
  }
})

export default router
