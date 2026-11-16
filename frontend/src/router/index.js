import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const routes = [
  { path: '/', component: () => import('../views/HomeView.vue'), meta: { title: 'Home' } },
  { path: '/projects', component: () => import('../views/ProjectsView.vue'), meta: { title: 'Projects' } },
  { path: '/about', component: () => import('../views/AboutView.vue'), meta: { title: 'About' } },
  { path: '/login', component: () => import('../views/AuthView.vue'), props: { mode: 'login' }, meta: { title: 'Sign in', guest: true } },
  { path: '/register', component: () => import('../views/AuthView.vue'), props: { mode: 'register' }, meta: { title: 'Create account', guest: true } },
  { path: '/dashboard', component: () => import('../views/DashboardView.vue'), meta: { title: 'Dashboard', requiresAuth: true } },
  { path: '/contact', component: () => import('../views/ContactView.vue'), meta: { title: 'Contact', requiresAuth: true } },
  { path: '/admin', component: () => import('../views/AdminView.vue'), meta: { title: 'Admin studio', requiresAuth: true, admin: true } },
  { path: '/:pathMatch(.*)*', component: () => import('../views/NotFoundView.vue'), meta: { title: 'Not found' } }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior(to, from, saved) { return saved || (to.path === from.path ? undefined : { top: 0, behavior: 'smooth' }) }
})

router.beforeEach((to) => {
  const auth = useAuthStore()
  if (to.meta.requiresAuth && !auth.loggedIn) {
    return { path: '/login', query: { redirect: to.path === '/contact' ? '/dashboard' : to.fullPath, from: to.path === '/contact' ? 'contact' : undefined } }
  }
  if (to.meta.admin && !auth.isAdmin) return '/dashboard'
  if (to.meta.guest && auth.loggedIn) return '/dashboard'
  document.title = (to.meta.title === 'Home' ? 'Project Nest — Ideas made real.' : to.meta.title + ' · Project Nest')
})

export default router
