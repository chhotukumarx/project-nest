<script setup>
import { ArrowUpRight } from 'lucide-vue-next'
</script>

<template>
  <footer class="site-footer">
    <div class="container-wide">
      <div class="footer-main">
        <div>
          <RouterLink to="/" class="wordmark">Project Nest<span class="wordmark-dot" aria-hidden="true"></span></RouterLink>
          <p>A home for ideas, useful software, and the little details that make products feel good.</p>
          <span class="upper-label">Made with intention</span>
        </div>
        <div class="footer-links">
          <div>
            <h4>Explore</h4>
            <RouterLink to="/projects">Projects</RouterLink>
            <RouterLink to="/about">Our approach</RouterLink>
            <RouterLink to="/contact">Get in touch</RouterLink>
          </div>
          <div>
            <h4>Your space</h4>
            <RouterLink to="/login">Sign in</RouterLink>
            <RouterLink to="/dashboard">Dashboard</RouterLink>
            <a href="https://github.com/chhotukumarx/project-nest" target="_blank" rel="noopener noreferrer">GitHub <ArrowUpRight :size="11" class="inline" /></a>
          </div>
        </div>
      </div>
      <div class="footer-bottom">
        <span>© {{ new Date().getFullYear() }} Project Nest</span>
        <span>Simple by design. Built for the web.</span>
      </div>
    </div>
  </footer>
</template>
