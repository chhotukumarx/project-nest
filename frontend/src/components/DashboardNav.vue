<script setup>
import { LayoutDashboard, Send, FolderKanban, Inbox, ArrowLeft } from 'lucide-vue-next'
import { useAuthStore } from '../stores/auth'
const auth = useAuthStore()
</script>
<template>
  <aside class="dashboard-side" aria-label="Dashboard navigation">
    <RouterLink to="/dashboard" class="side-link"><LayoutDashboard :size="17" /> Overview</RouterLink>
    <RouterLink to="/contact" class="side-link"><Send :size="17" /> Contact</RouterLink>
    <template v-if="auth.isAdmin">
      <RouterLink to="/admin" class="side-link"><FolderKanban :size="17" /> Project studio</RouterLink>
      <RouterLink to="/admin#inbox" class="side-link"><Inbox :size="17" /> Inbox</RouterLink>
    </template>
    <div class="my-3 border-t hairline"></div>
    <RouterLink to="/" class="side-link"><ArrowLeft :size="17" /> Back to site</RouterLink>
  </aside>
</template>
