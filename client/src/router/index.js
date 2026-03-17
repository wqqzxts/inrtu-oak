import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const routes = [
  { path: '/login', component: () => import('../views/LoginView.vue'), meta: { guest: true } },
  { path: '/interpret', component: () => import('../views/InterpretView.vue'), meta: { auth: true } },
  { path: '/history', component: () => import('../views/HistoryView.vue'), meta: { auth: true } },
  { path: '/:pathMatch(.*)*', redirect: '/interpret' }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to) => {
  const auth = useAuthStore()
  if (to.meta.auth && !auth.accessToken) return '/login'
  if (to.meta.guest && auth.accessToken) return '/interpret'
})

export default router
