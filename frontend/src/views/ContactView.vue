<script setup>
import { onMounted, reactive, ref } from 'vue'
import { Send, Pencil, Trash2, Plus, X, Check, MessageSquareText, ArrowLeft } from 'lucide-vue-next'
import { useAuthStore } from '../stores/auth'
import DashboardNav from '../components/DashboardNav.vue'
import { api } from '../lib/api'
import { reasonOptions } from '../data/demo'

const auth = useAuthStore()
const messages = ref([])
const loading = ref(true)
const busy = ref(false)
const editor = ref(false)
const editingId = ref(null)
const error = ref('')
const notice = ref('')
const form = reactive({ subject: '', description: '', reasons: [] })
function resetForm(message = null) {
  form.subject = message?.subject || ''
  form.description = message?.description || ''
  form.reasons = [...(message?.reasons || [])]
}
function compose(message = null) {
  editingId.value = message?.id ?? null
  resetForm(message)
  error.value = ''
  editor.value = true
}
function toggleReason(key) {
  const index = form.reasons.indexOf(key)
  if (index < 0) form.reasons.push(key)
  else form.reasons.splice(index, 1)
}
async function refresh() {
  loading.value = true
  error.value = ''
  try { messages.value = (await api('/messages')).messages || [] }
  catch (e) { error.value = e.message }
  finally { loading.value = false }
}
async function save() {
  busy.value = true
  error.value = ''
  try {
    const id = editingId.value
    await api(id ? '/messages/' + id : '/messages', {
      method: id ? 'PUT' : 'POST',
      body: { subject: form.subject.trim(), description: form.description.trim(), reasons: [...form.reasons] }
    })
    editor.value = false
    notice.value = id ? 'Your message was updated.' : 'Your message was sent.'
    await refresh()
  } catch (e) { error.value = e.message }
  finally { busy.value = false }
}
async function remove(message) {
  if (!window.confirm('Remove this message from your dashboard? You will not be able to access it again.')) return
  try {
    error.value = ''
    await api('/messages/' + message.id, { method: 'DELETE' })
    messages.value = messages.value.filter(m => m.id !== message.id)
    notice.value = 'Message removed from your dashboard.'
  } catch (e) { error.value = e.message }
}
onMounted(refresh)
</script>
<template>
  <div class="container-wide dashboard-wrap">
    <div class="dashboard-layout">
      <DashboardNav />
      <div class="min-w-0">
        <span class="upper-label">Your private space</span>
        <div class="flex flex-wrap justify-between items-end gap-5 mt-5 mb-10">
          <div>
            <h1 class="h2 mb-3">Let's talk<span style="color:var(--accent-deep)">.</span></h1>
            <p class="muted text-sm leading-7 max-w-lg">Collaborations, learning, suggestions, or simply keeping in touch. All conversations start here.</p>
          </div>
          <button type="button" class="btn btn-accent" @click="compose()"><Plus :size="16" /> New message</button>
        </div>
        <p v-if="notice" class="notice mb-5" role="status">{{ notice }}</p>
        <p v-if="error && !editor" class="notice error mb-5" role="alert">{{ error }}</p>
        <section class="surface-card p-6 md:p-8" aria-labelledby="your-messages">
          <div class="flex items-center justify-between flex-wrap gap-4 mb-7"><div><span class="upper-label">Contact history</span><h2 id="your-messages" class="h3 mt-3 mb-0">Your messages</h2></div><span class="chip">{{ messages.length }} visible</span></div>
          <div v-if="loading" class="loading-skeleton"></div>
          <div v-else-if="!messages.length" class="empty-state">
            <MessageSquareText :size="32" />
            <h3 class="h3">No messages yet.</h3>
            <p>Start with a short introduction or share what's on your mind. You can edit your message afterward.</p>
            <button type="button" class="btn btn-primary" @click="compose()"><Send :size="15" /> Write a message</button>
          </div>
          <article v-for="message in messages" :key="message.id" class="list-row items-start flex-col">
            <div class="flex justify-between items-center gap-4 w-full flex-wrap">
              <div><span class="status-pill mb-2">{{ message.status }}</span><h3 class="text-lg font-semibold mb-2">{{ message.subject }}</h3><span class="muted text-xs">{{ new Date(message.updated_at || message.created_at).toLocaleDateString() }}</span></div>
              <div class="flex items-center gap-2"><button class="small-icon-button" type="button" title="Edit message" :aria-label="'Edit ' + message.subject" @click="compose(message)"><Pencil :size="16" /></button><button type="button" class="small-icon-button" title="Remove from my dashboard" :aria-label="'Remove ' + message.subject" @click="remove(message)"><Trash2 :size="16" /></button></div>
            </div>
            <p class="muted text-sm whitespace-pre-wrap break-words leading-7">{{ message.description }}</p>
            <div class="flex gap-2 flex-wrap"><span v-for="reason in message.reasons" :key="reason" class="chip capitalize">{{ reasonOptions.find(r => r.value === reason)?.label || reason }}</span></div>
          </article>
        </section>
      </div>
    </div>
    <div v-if="editor" class="dialog-backdrop" @click.self="!busy && (editor = false)">
      <div role="dialog" aria-modal="true" aria-labelledby="contact-editor-heading" class="dialog-panel">
        <div class="flex justify-between items-start gap-5 mb-7">
          <div><span class="upper-label">{{ editingId ? 'Update conversation' : 'Start a conversation' }}</span><h2 id="contact-editor-heading" class="h3 mt-3 mb-0">{{ editingId ? 'Edit your message' : 'Write a message' }}</h2></div>
          <button type="button" class="small-icon-button" aria-label="Close" @click="editor = false"><X :size="16" /></button>
        </div>
        <p v-if="error" class="notice error mb-5" role="alert">{{ error }}</p>
        <form @submit.prevent="save">
          <div class="form-field"><label for="contact-subject" class="form-label">Subject *</label><input id="contact-subject" v-model="form.subject" class="field" placeholder="Let's build something useful" required minlength="3" maxlength="160" /></div>
          <fieldset class="form-field">
            <legend class="form-label mb-3">What brings you here? Select all that apply *</legend>
            <div class="check-grid">
              <button v-for="reason in reasonOptions" :key="reason.value" type="button" class="check-card" :class="{ selected: form.reasons.includes(reason.value) }" :aria-pressed="form.reasons.includes(reason.value)" @click="toggleReason(reason.value)">
                <span class="checkbox-square"><Check v-if="form.reasons.includes(reason.value)" :size="13" /></span>
                <span><strong>{{ reason.label }}</strong><small>{{ reason.detail }}</small></span>
              </button>
            </div>
          </fieldset>
          <div class="form-field"><label for="contact-description" class="form-label">Your message *</label><textarea id="contact-description" v-model="form.description" class="field" placeholder="Tell me a little more about your idea, question, or what you want to discuss..." required minlength="10" maxlength="3000"></textarea><p class="muted text-xs mt-2">{{ form.description.length }} / 3000 characters</p></div>
          <div class="flex justify-end flex-wrap gap-3 mt-7"><button type="button" class="btn btn-outline" @click="editor = false">Cancel</button><button type="submit" class="btn btn-primary" :disabled="busy || !form.reasons.length">{{ busy ? 'Saving…' : editingId ? 'Save updates' : 'Send message' }} <Send :size="15" /></button></div>
        </form>
      </div>
    </div>
  </div>
</template>
