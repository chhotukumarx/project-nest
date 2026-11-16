<script setup>
import { computed } from 'vue'
import { ArrowUpRight } from 'lucide-vue-next'

const props = defineProps({ project: { type: Object, required: true }, index: { type: Number, default: 0 } })
const tone = computed(() => props.project.tone || ['green','violet','orange','blue'][props.index % 4])
</script>

<template>
  <article class="project-card">
    <div :class="['project-visual','tone-' + tone]" aria-hidden="true">
      <div class="project-mock">
        <div class="mock-top"><span class="mock-dots"><span></span><span></span><span></span></span><span class="mock-pill"></span></div>
        <div class="mock-hero"><div class="mock-line"></div><div class="mock-line short"></div></div>
        <div class="mock-tiles"><span></span><span></span><span></span></div>
      </div>
    </div>
    <div class="project-body">
      <div class="flex items-center justify-between gap-3">
        <span class="upper-label" style="letter-spacing:.08em">{{ project.category }}</span>
        <span v-if="project.demo" class="demo-note">Sample concept</span>
        <span v-else class="muted text-xs">{{ project.year }}</span>
      </div>
      <h3>{{ project.title }}</h3>
      <p>{{ project.summary }}</p>
      <div class="flex justify-between items-end gap-3">
        <div class="project-stack"><span v-for="tech in project.stack" :key="tech">{{ tech }}</span></div>
        <a v-if="project.live_url" :href="project.live_url" target="_blank" rel="noopener noreferrer" class="small-icon-button" :aria-label="'Open ' + project.title"><ArrowUpRight :size="17" /></a>
        <a v-else-if="project.repo_url" :href="project.repo_url" target="_blank" rel="noopener noreferrer" class="small-icon-button" :aria-label="'View source for ' + project.title"><ArrowUpRight :size="17" /></a>
      </div>
    </div>
  </article>
</template>
