<script setup>
import { onMounted, ref } from 'vue'
import { ArrowRight, ArrowUpRight, ArrowDown, Sparkles, Layers3, ShieldCheck, MoveUpRight, Box, Braces } from 'lucide-vue-next'
import ProjectCard from '../components/ProjectCard.vue'
import { sampleProjects } from '../data/demo'
import { api } from '../lib/api'

const projects = ref([])
const loading = ref(true)
const pointer = ref({ x: 0, y: 0 })
const useSamples = ref(false)
function moveGlow(event) {
  if (!event.currentTarget || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return
  const rect = event.currentTarget.getBoundingClientRect()
  pointer.value = { x: (event.clientX - rect.left - rect.width / 2) * .055, y: (event.clientY - rect.top - rect.height / 2) * .055 }
}
onMounted(async () => {
  try {
    const data = await api('/projects')
    projects.value = data.projects?.slice(0, 3) || []
    useSamples.value = projects.value.length === 0
  } catch {
    projects.value = []
    useSamples.value = true
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <div>
    <section class="hero" @pointermove="moveGlow" @pointerleave="pointer = { x: 0, y: 0 }">
      <div class="hero-glow" :style="{ transform: 'translate(' + pointer.x + 'px,' + pointer.y + 'px)' }"></div>
      <div class="container-wide hero-content">
        <div class="hero-left">
          <div class="live-indicator reveal">Independent work, thoughtfully built</div>
          <h1 class="h1 hero-title reveal reveal-delay">Ideas made<br /><em>real.</em> Work made<br />to matter<span style="color:var(--accent-deep)">.</span></h1>
          <p class="lead hero-intro reveal reveal-delay">A little home for useful software, curious experiments, and meaningful connections. Welcome to Project Nest.</p>
          <div class="hero-actions reveal reveal-delay">
            <RouterLink to="/projects" class="btn btn-primary">Explore projects <ArrowUpRight :size="16" /></RouterLink>
            <RouterLink to="/about" class="btn btn-outline">The story <ArrowRight :size="15" /></RouterLink>
          </div>
          <div class="hero-bottom">
            <span class="upper-label">Scroll to explore</span>
            <span class="dash"></span>
            <ArrowDown :size="14" />
          </div>
        </div>
      </div>
      <div class="float-chip one"><Sparkles :size="15" style="color:var(--accent-deep)" /> Small details, big difference</div>
      <div class="float-chip two"><span class="mini-dot"></span> Built to stay curious <MoveUpRight :size="14" /></div>
    </section>

    <div class="marquee-band">
      <div class="container-wide tech-row">
        <span>MADE WITH GOOD TOOLS</span><span>Vue.js</span><span>Flask</span><span>Tailwind CSS</span><span>Python</span><span>PostgreSQL</span>
      </div>
    </div>

    <section class="section-space">
      <div class="container-wide">
        <div class="section-header">
          <div>
            <span class="upper-label">01 / Selected work</span>
            <h2 class="h2 mt-5 mb-0">A few things<br />worth exploring.</h2>
          </div>
          <RouterLink to="/projects" class="text-link">All projects <ArrowUpRight :size="17" /></RouterLink>
        </div>
        <div v-if="loading" class="project-grid"><div v-for="n in 3" :key="n" class="loading-skeleton"></div></div>
        <div v-else class="project-grid">
          <ProjectCard v-for="(p, index) in (useSamples ? sampleProjects : projects)" :key="p.id" :project="p" :index="index" />
        </div>
        <p v-if="useSamples && !loading" class="muted text-xs mt-5">Preview concepts only. Published projects will appear here when added from the admin studio.</p>
      </div>
    </section>

    <section class="section-space" style="padding-top:0">
      <div class="container-wide">
        <div class="section-header">
          <div>
            <span class="upper-label">02 / The approach</span>
            <h2 class="h2 mt-5 mb-0">Built for the<br />way we use it.</h2>
          </div>
          <p class="lead max-w-sm mb-0">No unnecessary noise. Just interfaces that feel clear, capable, and considered.</p>
        </div>
        <div class="feature-grid">
          <article class="feature-card"><div class="feature-icon"><Layers3 :size="23" /></div><h3>Less, but better.</h3><p>A clear visual language, carefully chosen components, and room for the good ideas to breathe.</p></article>
          <article class="feature-card"><div class="feature-icon"><Braces :size="23" /></div><h3>Built to evolve.</h3><p>Modular frontend, practical APIs, and sensible architecture without unnecessary complexity.</p></article>
          <article class="feature-card"><div class="feature-icon"><ShieldCheck :size="23" /></div><h3>People first.</h3><p>Accessible by default, responsive on every screen, and respectful of your device preferences.</p></article>
        </div>
      </div>
    </section>

    <section class="pb-28">
      <div class="container-wide">
        <div class="split-panel">
          <div>
            <span class="upper-label" style="color:inherit">03 / Let's connect</span>
            <h2 class="h2 mt-8 mb-6">The next idea<br />starts here.</h2>
            <p class="text-sm leading-8 max-w-sm mb-8" style="opacity:.75">Questions, collaborations, feedback, or simply a friendly hello. There's room for all of it.</p>
            <RouterLink to="/contact" class="btn btn-accent">Get in touch <ArrowUpRight :size="16" /></RouterLink>
          </div>
          <div class="side-art" aria-hidden="true"><span>↗</span></div>
        </div>
      </div>
    </section>
  </div>
</template>
