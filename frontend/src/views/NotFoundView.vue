<script setup>
import { ArrowLeft } from 'lucide-vue-next'
</script>
<template>
  <div class="container-reading py-32 text-center">
    <span class="upper-label">404 / Not found</span>
    <h1 class="h1 mt-7 mb-8">Lost in the <span style="color:var(--accent-deep)">nest?</span></h1>
    <p class="lead max-w-lg mx-auto mb-9">This page doesn't exist, but there's plenty of good stuff to find back on the homepage.</p>
    <RouterLink to="/" class="btn btn-primary"><ArrowLeft :size="15" /> Go home</RouterLink>
  </div>
</template>
