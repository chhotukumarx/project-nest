<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { Plus, Pencil, Trash2, Eye, EyeOff, Search, FolderKanban, CheckCircle2, Inbox, X, RefreshCw, History, ArrowUpRight } from 'lucide-vue-next'
import DashboardNav from '../components/DashboardNav.vue'
import { api } from '../lib/api'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()
const projects = ref([])
const messages = ref([])
const isLoading = ref(true)
const isSaving = ref(false)
const error = ref('')
const notice = ref('')
const inboxError = ref('')
const search = ref('')
const filter = ref('all')
const showEditor = ref(false)
const editingId = ref(null)
const history = ref(null)
const historyLoading = ref(false)
const form = reactive(defaultForm())

function defaultForm() {
  return {
    title: '', summary: '', category: 'Web application', year: String(new Date().getFullYear()),
    stackInput: '', live_url: '', repo_url: '', featured: false, published: true
  }
}
const publishedCount = computed(() => projects.value.filter((p) => p.published).length)
const draftCount = computed(() => projects.value.filter((p) => !p.published).length)
const newMessages = computed(() => messages.value.filter((m) => m.status === 'new').length)
const filteredProjects = computed(() => projects.value.filter((p) =>
  (p.title + ' ' + p.category + ' ' + p.summary).toLowerCase().includes(search.value.toLowerCase().trim()) &&
  (filter.value === 'all' || (filter.value === 'published' ? p.published : !p.published))
))
async function loadProjects() {
  const data = await api('/projects?all=1')
  projects.value = data.projects || []
}
async function loadMessages() {
  try {
    inboxError.value = ''
    const data = await api('/messages')
    messages.value = data.messages || []
  } catch (e) { inboxError.value = e.message }
}
async function loadAll() {
  isLoading.value = true
  error.value = ''
  try { await loadProjects() } catch (e) { error.value = e.message }
  await loadMessages()
  isLoading.value = false
}
function openCreate() {
  editingId.value = null
  Object.assign(form, defaultForm())
  error.value = ''
  showEditor.value = true
}
function openEdit(project) {
  editingId.value = project.id
  Object.assign(form, defaultForm(), project, { stackInput: (project.stack || []).join(', ') })
  error.value = ''
  showEditor.value = true
}
function projectPayload() {
  return {
    title: form.title.trim(), summary: form.summary.trim(), category: form.category.trim(),
    year: form.year.trim(), stack: form.stackInput.split(',').map((v) => v.trim()).filter(Boolean),
    live_url: form.live_url.trim(), repo_url: form.repo_url.trim(),
    featured: Boolean(form.featured), published: Boolean(form.published)
  }
}
async function saveProject() {
  isSaving.value = true
  error.value = ''
  try {
    const id = editingId.value
    await api(id ? '/projects/' + id : '/projects', { method: id ? 'PUT' : 'POST', body: projectPayload() })
    showEditor.value = false
    notice.value = id ? 'Project updated.' : 'Project created.'
    await loadProjects()
  } catch (e) { error.value = e.message }
  finally { isSaving.value = false }
}
async function togglePublished(project) {
  try {
    error.value = ''
    const previous = project.published
    await api('/projects/' + project.id, { method: 'PUT', body: { ...project, published: !previous } })
    await loadProjects()
    notice.value = previous ? 'Project moved to drafts.' : 'Project published.'
  } catch (e) { error.value = e.message }
}
async function deleteProject(project) {
  if (!window.confirm('Permanently delete "' + project.title + '"? This action cannot be undone.')) return
  try {
    error.value = ''
    await api('/projects/' + project.id, { method: 'DELETE' })
    projects.value = projects.value.filter((p) => p.id !== project.id)
    notice.value = 'Project deleted.'
  } catch (e) { error.value = e.message }
}
async function updateMessage(message, status) {
  try {
    inboxError.value = ''
    const data = await api('/messages/' + message.id, { method: 'PATCH', body: { status } })
    messages.value = messages.value.map((m) => m.id === message.id ? data.message : m)
  } catch (e) { inboxError.value = e.message }
}
async function viewHistory(message) {
  history.value = { message, revisions: [] }
  historyLoading.value = true
  inboxError.value = ''
  try {
    const result = await api('/messages/' + message.id + '/history')
    history.value.revisions = result.revisions || []
  } catch (e) { inboxError.value = e.message; history.value = null }
  finally { historyLoading.value = false }
}
onMounted(loadAll)
</script>
<template>
  <div class="container-wide dashboard-wrap">
    <div class="dashboard-layout">
      <DashboardNav />
      <div class="min-w-0">
        <div class="flex flex-wrap items-center justify-between gap-5">
          <div>
            <span class="upper-label">Owner workspace</span>
            <h1 class="h2 mt-5 mb-3">Project studio<span style="color:var(--accent-deep)">.</span></h1>
            <p class="muted text-sm leading-7">Welcome back, {{ auth.user?.name }}. Keep your best work in one place.</p>
          </div>
          <button type="button" class="btn btn-accent" @click="openCreate"><Plus :size="16" /> Add project</button>
        </div>
        <div class="dash-stat-grid">
          <article class="stat-card"><div class="flex justify-between items-center"><span class="upper-label">All projects</span><FolderKanban :size="17" class="muted" /></div><p class="stat-value">{{ projects.length }}</p></article>
          <article class="stat-card"><div class="flex justify-between items-center"><span class="upper-label">Published</span><CheckCircle2 :size="17" style="color:var(--accent-deep)" /></div><p class="stat-value">{{ publishedCount }}</p></article>
          <article class="stat-card"><div class="flex justify-between items-center"><span class="upper-label">New contacts</span><Inbox :size="17" class="muted" /></div><p class="stat-value">{{ newMessages }}</p></article>
        </div>
        <p v-if="notice" class="notice mb-5" role="status">{{ notice }}</p>
        <p v-if="error && !showEditor" class="notice error mb-5" role="alert">{{ error }}</p>

        <section aria-labelledby="admin-projects" class="surface-card p-6 md:p-8">
          <div class="flex items-center justify-between gap-3 flex-wrap mb-6">
            <div><span class="upper-label">Project management</span><h2 id="admin-projects" class="h3 mt-3 mb-0">Your work</h2></div>
            <button type="button" class="small-icon-button" aria-label="Refresh projects" @click="loadAll"><RefreshCw :size="17" /></button>
          </div>
          <div class="flex items-center justify-between gap-3 flex-wrap mb-6">
            <div class="flex gap-2 flex-wrap">
              <button v-for="item in ['all','published','drafts']" :key="item" type="button" class="chip capitalize" :class="{ 'chip-active': filter === item }" @click="filter = item">{{ item }} <span v-if="item === 'drafts'">({{ draftCount }})</span></button>
            </div>
            <label class="flex items-center gap-2 rounded-lg border hairline px-3" style="background:var(--surface)"><Search :size="15" class="muted" /><input v-model="search" class="field" style="border:0;box-shadow:none;width:185px;padding:11px 2px" placeholder="Search projects" aria-label="Search projects" /></label>
          </div>
          <div v-if="isLoading" class="loading-skeleton"></div>
          <div v-else-if="!filteredProjects.length" class="empty-state">
            <FolderKanban :size="32" />
            <h3 class="h3">No projects found.</h3>
            <p>{{ projects.length ? 'Try a different search or filter.' : 'Add your first project to start building your portfolio.' }}</p>
            <button class="btn btn-accent" type="button" @click="openCreate"><Plus :size="15" /> Add project</button>
          </div>
          <div v-else>
            <div v-for="project in filteredProjects" :key="project.id" class="list-row">
              <div class="min-w-0">
                <div class="flex gap-2 flex-wrap items-center mb-2">
                  <span class="status-pill">{{ project.published ? 'Published' : 'Draft' }}</span>
                  <span v-if="project.featured" class="chip" style="padding:5px 8px">Featured</span>
                  <span class="muted text-xs">{{ project.category }}</span>
                </div>
                <h4>{{ project.title }}</h4>
                <p class="line-clamp-2">{{ project.summary }}</p>
                <div class="project-stack"><span v-for="tag in project.stack || []" :key="tag">{{ tag }}</span></div>
              </div>
              <div class="flex gap-2 shrink-0 flex-wrap justify-end">
                <button type="button" class="small-icon-button" :title="project.published ? 'Unpublish' : 'Publish'" :aria-label="(project.published ? 'Unpublish ' : 'Publish ') + project.title" @click="togglePublished(project)"><EyeOff v-if="project.published" :size="16" /><Eye v-else :size="16" /></button>
                <button type="button" class="small-icon-button" :aria-label="'Edit ' + project.title" title="Edit" @click="openEdit(project)"><Pencil :size="16" /></button>
                <button type="button" class="small-icon-button" :aria-label="'Delete ' + project.title" title="Delete" @click="deleteProject(project)"><Trash2 :size="16" /></button>
              </div>
            </div>
          </div>
        </section>

        <section id="inbox" aria-labelledby="admin-inbox" class="surface-card p-6 md:p-8 mt-6 scroll-mt-28">
          <div class="flex items-center justify-between gap-4 mb-7">
            <div><span class="upper-label">Private / Admin only</span><h2 id="admin-inbox" class="h3 mt-3 mb-0">Contact inbox</h2></div>
            <span class="chip">{{ messages.length }} messages</span>
          </div>
          <p v-if="inboxError" class="notice error mb-5" role="alert">{{ inboxError }}</p>
          <div v-if="!messages.length" class="empty-state"><Inbox :size="31" /><h3 class="h3">No messages yet.</h3><p>Messages will appear here when visitors reach out.</p></div>
          <article v-for="message in messages" :key="message.id" class="list-row items-start flex-col">
            <div class="flex justify-between items-center w-full gap-5 flex-wrap">
              <div><div class="flex flex-wrap gap-2 items-center mb-2"><span class="status-pill">{{ message.status }}</span><span v-if="message.hidden_by_user" class="chip" style="padding:5px 8px">Removed by user</span><span class="muted text-xs">{{ message.sender }} · {{ message.email }}</span></div><h4>{{ message.subject }}</h4></div>
              <span class="muted text-xs">{{ new Date(message.created_at).toLocaleDateString() }}</span>
            </div>
            <p class="whitespace-pre-wrap break-words">{{ message.description }}</p>
            <div class="flex gap-2 flex-wrap"><span v-for="r in message.reasons" :key="r" class="chip capitalize">{{ r }}</span></div>
            <div class="flex gap-2 flex-wrap mt-3">
              <button type="button" class="btn btn-outline btn-small" @click="viewHistory(message)"><History :size="14" /> View edit history</button>
              <button v-if="message.status !== 'read'" type="button" class="btn btn-outline btn-small" @click="updateMessage(message, 'read')">Mark read</button>
              <button v-if="message.status !== 'replied'" type="button" class="btn btn-outline btn-small" @click="updateMessage(message, 'replied')">Mark replied</button>
              <a class="btn btn-outline btn-small" :href="'mailto:' + encodeURIComponent(message.email) + '?subject=' + encodeURIComponent('Re: ' + message.subject)">Reply by email <ArrowUpRight :size="14" /></a>
            </div>
          </article>
        </section>
      </div>
    </div>

    <div v-if="showEditor" class="dialog-backdrop" @click.self="!isSaving && (showEditor = false)">
      <div role="dialog" aria-modal="true" aria-labelledby="project-dialog-heading" class="dialog-panel">
        <div class="flex justify-between items-start mb-7 gap-4"><div><span class="upper-label">Project editor</span><h2 id="project-dialog-heading" class="h3 mt-3 mb-0">{{ editingId ? 'Edit project' : 'New project' }}</h2></div><button type="button" class="small-icon-button" aria-label="Close" @click="showEditor = false"><X :size="17" /></button></div>
        <p v-if="error" class="notice error mb-5" role="alert">{{ error }}</p>
        <form @submit.prevent="saveProject">
          <div class="form-field"><label for="p-title" class="form-label">Project title *</label><input id="p-title" v-model="form.title" class="field" maxlength="120" required placeholder="A name worth remembering" /></div>
          <div class="form-field"><label for="p-summary" class="form-label">Short description *</label><textarea id="p-summary" v-model="form.summary" class="field" minlength="1" maxlength="600" style="min-height:94px" required placeholder="What does it do and why does it matter?"></textarea></div>
          <div class="two-fields">
            <div class="form-field"><label for="p-category" class="form-label">Category *</label><input id="p-category" v-model="form.category" class="field" maxlength="80" required placeholder="Web application" /></div>
            <div class="form-field"><label for="p-year" class="form-label">Year</label><input id="p-year" v-model="form.year" class="field" maxlength="8" placeholder="2026" /></div>
          </div>
          <div class="form-field"><label for="p-stack" class="form-label">Technologies</label><input id="p-stack" v-model="form.stackInput" class="field" placeholder="Vue, Flask, SQLAlchemy" /><p class="muted text-xs mt-2">Separate labels with commas. Up to 12.</p></div>
          <div class="form-field"><label for="p-live" class="form-label">Live website URL</label><input id="p-live" v-model="form.live_url" type="url" class="field" placeholder="https://example.com" /></div>
          <div class="form-field"><label for="p-repo" class="form-label">Source repository URL</label><input id="p-repo" v-model="form.repo_url" type="url" class="field" placeholder="https://github.com/..." /></div>
          <label class="flex items-center gap-3 mb-4 text-sm"><input v-model="form.featured" type="checkbox" /> Feature on homepage</label>
          <label class="flex items-center gap-3 mb-7 text-sm"><input v-model="form.published" type="checkbox" /> Published publicly</label>
          <div class="flex gap-3 justify-end"><button class="btn btn-outline" type="button" @click="showEditor = false">Cancel</button><button class="btn btn-primary" type="submit" :disabled="isSaving">{{ isSaving ? 'Saving…' : editingId ? 'Save changes' : 'Add project' }}</button></div>
        </form>
      </div>
    </div>

    <div v-if="history" class="dialog-backdrop" @click.self="history = null">
      <div role="dialog" aria-modal="true" aria-labelledby="history-heading" class="dialog-panel">
        <div class="flex justify-between items-start gap-4 mb-7"><div><span class="upper-label">Admin audit history</span><h2 id="history-heading" class="h3 mt-3 mb-0">Message revisions</h2><p class="muted text-xs mt-3">{{ history.message.sender }} · {{ history.message.email }}</p></div><button class="small-icon-button" type="button" aria-label="Close history" @click="history = null"><X :size="17" /></button></div>
        <div v-if="historyLoading" class="loading-skeleton"></div>
        <div v-else-if="!history.revisions.length" class="notice">No revisions found.</div>
        <div v-else v-for="revision in [...history.revisions].reverse()" :key="revision.id" class="border-b hairline py-5">
          <div class="flex items-center justify-between gap-4 mb-3"><span class="status-pill">Version {{ revision.version }}</span><span class="muted text-xs">{{ new Date(revision.saved_at).toLocaleString() }}</span></div>
          <h3 class="text-base font-bold mb-2">{{ revision.subject }}</h3>
          <p class="muted text-sm whitespace-pre-wrap break-words leading-7">{{ revision.description }}</p>
          <div class="flex gap-2 flex-wrap mt-3"><span v-for="r in revision.reasons" :key="r" class="chip capitalize">{{ r }}</span></div>
        </div>
      </div>
    </div>
  </div>
</template>
