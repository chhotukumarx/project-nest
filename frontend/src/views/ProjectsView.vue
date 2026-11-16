<script setup>
import { computed, onMounted, ref } from 'vue'
import { ArrowUpRight, FolderOpen, RefreshCw } from 'lucide-vue-next'
import ProjectCard from '../components/ProjectCard.vue'
import { api } from '../lib/api'
import { sampleProjects } from '../data/demo'

const projects = ref([])
const selected = ref('All')
const busy = ref(true)
const error = ref('')
const samples = ref(false)
const categories = computed(() => ['All', ...new Set(projects.value.map(p => p.category))])
const filtered = computed(() => selected.value === 'All' ? projects.value : projects.value.filter(p => p.category === selected.value))
async function load() {
  busy.value = true
  error.value = ''
  try {
    const result = await api('/projects')
    projects.value = result.projects?.length ? result.projects : sampleProjects
    samples.value = !result.projects?.length
  } catch (e) {
    projects.value = sampleProjects
    samples.value = true
    error.value = 'Project previews are shown while the backend is unavailable.'
  } finally {
    busy.value = false
  }
}
onMounted(load)
</script>
<template>
  <div class="container-wide pb-28">
    <header class="page-top">
      <span class="upper-label">Our work / The archive</span>
      <h1 class="h2">A home for<br />what we've made<span style="color:var(--accent-deep)">.</span></h1>
      <p class="lead">Products, experiments, and thoughtful little solutions. Every project has a story, and this is where they live.</p>
    </header>
    <p v-if="error" class="notice mb-6" role="status">{{ error }}</p>
    <div class="flex items-center justify-between gap-4 flex-wrap">
      <div class="filter-bar" aria-label="Filter projects by category">
        <button v-for="category in categories" :key="category" type="button" class="chip" :class="{ 'chip-active': selected === category }" :aria-pressed="selected === category" @click="selected = category">{{ category }}</button>
      </div>
      <span class="muted text-xs mb-8">{{ filtered.length }} projects</span>
    </div>
    <div v-if="busy" class="project-grid"><div v-for="n in 3" :key="n" class="loading-skeleton"></div></div>
    <div v-else-if="filtered.length" class="project-grid">
      <ProjectCard v-for="(p, index) in filtered" :key="p.id" :project="p" :index="index" />
    </div>
    <div v-else class="empty-state"><FolderOpen :size="32" /><h3 class="h3">Nothing in this category yet.</h3><p>Choose another category to explore more work.</p><button class="btn btn-outline" @click="selected = 'All'">See all projects <ArrowUpRight :size="14" /></button></div>
    <p v-if="samples && !busy" class="muted text-xs mt-6">These are example layouts, not published project claims. Admin-created projects will replace them.</p>
  </div>
</template>
