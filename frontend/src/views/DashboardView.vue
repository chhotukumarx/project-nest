<script setup>
import { onMounted, ref } from 'vue'
import { Send, ArrowUpRight, MessageSquareText, CheckCircle2, LayoutDashboard } from 'lucide-vue-next'
import { useAuthStore } from '../stores/auth'
import DashboardNav from '../components/DashboardNav.vue'
import { api } from '../lib/api'

const auth = useAuthStore()
const messages = ref([])
const loading = ref(true)
const error = ref('')
onMounted(async () => {
  try { messages.value = (await api('/messages')).messages || [] }
  catch (e) { error.value = e.message }
  finally { loading.value = false }
})
</script>
<template>
  <div class="container-wide dashboard-wrap">
    <div class="dashboard-layout">
      <DashboardNav />
      <div class="min-w-0">
        <span class="upper-label">Your space / Overview</span>
        <h1 class="h2 mt-5 mb-3">Hello, {{ auth.user?.name?.split(' ')[0] }}<span style="color:var(--accent-deep)">.</span></h1>
        <p class="muted text-sm leading-7 max-w-xl">This is your home for staying connected. Send a message, check its status, or update what you previously shared.</p>
        <div class="dash-stat-grid">
          <div class="stat-card"><span class="upper-label">Your messages</span><p class="stat-value">{{ messages.length }}</p></div>
          <div class="stat-card"><span class="upper-label">Replied</span><p class="stat-value">{{ messages.filter(m => m.status === 'replied').length }}</p></div>
          <div class="stat-card"><span class="upper-label">Your role</span><p class="stat-value capitalize" style="font-size:25px">{{ auth.user?.role }}</p></div>
        </div>
        <section class="surface-card p-7 md:p-10 mb-6">
          <div class="flex flex-wrap justify-between gap-5 items-center">
            <div><span class="upper-label">Start here</span><h2 class="h3 mt-5 mb-3">Have something to share?</h2><p class="muted text-sm leading-7 max-w-md mb-0">Reach out with a collaboration idea, a question, a request for guidance, or just a friendly hello.</p></div>
            <RouterLink to="/contact" class="btn btn-accent">Open contact <ArrowUpRight :size="16" /></RouterLink>
          </div>
        </section>
        <section class="surface-card p-7 md:p-9">
          <div class="flex justify-between items-center gap-4 mb-6"><h2 class="h3 mb-0">Recent messages</h2><RouterLink to="/contact" class="text-link">Manage <ArrowUpRight :size="15" /></RouterLink></div>
          <p v-if="error" class="notice error" role="alert">{{ error }}</p>
          <div v-if="loading" class="loading-skeleton"></div>
          <div v-else-if="!messages.length" class="empty-state"><MessageSquareText :size="32" /><h3 class="h3">The conversation starts with you.</h3><p>Your first message will appear here once you send it.</p><RouterLink to="/contact" class="btn btn-primary"><Send :size="15" /> Write a message</RouterLink></div>
          <div v-else v-for="message in messages.slice(0, 4)" :key="message.id" class="list-row"><div><h4>{{ message.subject }}</h4><p>{{ new Date(message.created_at).toLocaleDateString() }} · {{ message.reasons.join(', ') }}</p></div><span class="status-pill">{{ message.status }}</span></div>
        </section>
        <RouterLink v-if="auth.isAdmin" to="/admin" class="btn btn-outline mt-6"><LayoutDashboard :size="17" /> Open admin studio</RouterLink>
      </div>
    </div>
  </div>
</template>
