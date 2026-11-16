<script setup>
import { computed, reactive, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ArrowRight, ArrowUpRight, ShieldCheck } from 'lucide-vue-next'
import { api } from '../lib/api'
import { useAuthStore } from '../stores/auth'

const props = defineProps({ mode: { type: String, required: true } })
const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const form = reactive({ name: '', email: '', password: '' })
const busy = ref(false)
const error = ref('')
const register = computed(() => props.mode === 'register')
const redirect = computed(() => typeof route.query.redirect === 'string' && route.query.redirect.startsWith('/') && !route.query.redirect.startsWith('//') ? route.query.redirect : '/dashboard')
watch(() => props.mode, () => { error.value = ''; form.password = '' })
async function submit() {
  busy.value = true
  error.value = ''
  try {
    const body = register.value ? { name: form.name, email: form.email, password: form.password } : { email: form.email, password: form.password }
    const data = await api(register.value ? '/auth/register' : '/auth/login', { method: 'POST', body })
    auth.setSession(data)
    router.replace(redirect.value)
  } catch (e) { error.value = e.message }
  finally { busy.value = false }
}
</script>
<template>
  <div class="auth-wrap">
    <div class="auth-art">
      <div><span class="upper-label">A little space for good ideas</span><h2 class="h2 mt-10 max-w-xl">Good things start with a <span style="color:var(--accent-deep)">conversation.</span></h2><p class="lead max-w-sm">Sign in to connect, share an idea, and keep your messages organized in your own space.</p></div>
      <div class="flex items-center gap-3 text-sm"><ShieldCheck :size="20" style="color:var(--accent-deep)" /> Private, thoughtful, and simple.</div>
    </div>
    <div class="auth-panel">
      <div class="auth-panel-inner">
        <span class="upper-label">{{ register ? 'Join the conversation' : 'Welcome back' }}</span>
        <h1 class="h2 mt-6 mb-3">{{ register ? 'Create your space.' : 'Good to see you.' }}</h1>
        <p class="muted text-sm leading-7 mb-9">{{ register ? 'A simple account is all you need to get in touch.' : 'Sign in to your dashboard and pick up where you left off.' }}</p>
        <div v-if="route.query.from === 'contact'" class="notice mb-6" role="status">Sign in first, then open Contact from your dashboard to send a message.</div>
        <p v-if="error" class="notice error mb-6" role="alert">{{ error }}</p>
        <form @submit.prevent="submit">
          <div v-if="register" class="form-field"><label for="auth-name" class="form-label">Your name</label><input id="auth-name" v-model.trim="form.name" class="field" placeholder="Alex Morgan" autocomplete="name" required minlength="2" maxlength="100" /></div>
          <div class="form-field"><label for="auth-email" class="form-label">Email address</label><input id="auth-email" v-model.trim="form.email" class="field" placeholder="you@example.com" autocomplete="email" type="email" required maxlength="255" /></div>
          <div class="form-field"><label for="auth-password" class="form-label">Password</label><input id="auth-password" v-model="form.password" class="field" type="password" :autocomplete="register ? 'new-password' : 'current-password'" :minlength="register ? 8 : 1" maxlength="128" placeholder="Enter your password" required /></div>
          <button type="submit" class="btn btn-primary w-full mt-3" :disabled="busy">{{ busy ? 'Please wait…' : register ? 'Create account' : 'Sign in' }} <ArrowRight :size="16" /></button>
        </form>
        <p class="muted text-sm mt-7">{{ register ? 'Already have an account?' : 'New to Project Nest?' }} <RouterLink :to="{ path: register ? '/login' : '/register', query: route.query }" class="font-bold" style="color:var(--accent-deep)">{{ register ? 'Sign in' : 'Create an account' }} <ArrowUpRight :size="13" class="inline" /></RouterLink></p>
      </div>
    </div>
  </div>
</template>
