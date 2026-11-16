<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ArrowUpRight, Menu, X, LayoutDashboard, LogOut } from 'lucide-vue-next'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
const router = useRouter()
const open = ref(false)
const links = [
  { label: 'Home', to: '/' },
  { label: 'Projects', to: '/projects' },
  { label: 'About', to: '/about' },
  { label: 'Contact', to: '/contact' }
]
function go(to) { open.value = false; router.push(to) }
function exit() { auth.logout(); open.value = false; router.push('/') }
</script>

<template>
  <header class="site-header">
    <div class="container-wide nav-inner">
      <RouterLink to="/" class="wordmark" aria-label="Project Nest home">
        Project Nest<span class="wordmark-dot" aria-hidden="true"></span>
      </RouterLink>
      <nav class="nav-links" aria-label="Main navigation">
        <RouterLink v-for="link in links" :key="link.to" :to="link.to" class="nav-link">{{ link.label }}</RouterLink>
      </nav>
      <div class="nav-actions">
        <template v-if="auth.loggedIn">
          <RouterLink :to="auth.isAdmin ? '/admin' : '/dashboard'" class="btn btn-outline btn-small secondary-nav">
            <LayoutDashboard :size="15" /> {{ auth.isAdmin ? 'Studio' : 'Dashboard' }}
          </RouterLink>
          <button type="button" class="btn btn-primary btn-small secondary-nav" @click="exit"><LogOut :size="14" /> Sign out</button>
        </template>
        <template v-else>
          <RouterLink class="nav-link secondary-nav" to="/login">Sign in</RouterLink>
          <RouterLink to="/register" class="btn btn-primary btn-small secondary-nav">Get in touch <ArrowUpRight :size="14" /></RouterLink>
        </template>
        <button class="menu-button" type="button" :aria-label="open ? 'Close menu' : 'Open menu'" :aria-expanded="open" @click="open = !open">
          <X v-if="open" :size="19" /><Menu v-else :size="19" />
        </button>
      </div>
    </div>
    <nav v-if="open" class="mobile-nav container-wide" aria-label="Mobile navigation">
      <a v-for="link in links" :key="link.to" href="#" @click.prevent="go(link.to)">{{ link.label }}</a>
      <a v-if="auth.loggedIn" href="#" @click.prevent="go(auth.isAdmin ? '/admin' : '/dashboard')">My {{ auth.isAdmin ? 'studio' : 'dashboard' }}</a>
      <a v-if="auth.loggedIn" href="#" @click.prevent="exit">Sign out</a>
      <a v-else href="#" @click.prevent="go('/login')">Sign in / Create account</a>
    </nav>
  </header>
</template>
