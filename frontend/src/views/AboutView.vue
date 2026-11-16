<script setup>
import { ArrowUpRight, Layers3, Sparkles, HeartHandshake } from 'lucide-vue-next'
</script>
<template>
  <div>
    <header class="container-wide page-top">
      <span class="upper-label">The story behind the work</span>
      <h1 class="h1 mt-8 mb-8">Made with<br /><span style="color:var(--accent-deep)">curiosity.</span></h1>
      <p class="lead max-w-2xl">Project Nest is a personal corner of the internet for building, learning, and sharing the things that make technology feel a little more human.</p>
    </header>
    <section class="container-wide section-space" style="padding-top:30px">
      <div class="grid md:grid-cols-2 gap-14 border-t hairline pt-12">
        <div><span class="upper-label">Why it exists</span><h2 class="h2 mt-6">A place for the journey, not just the destination.</h2></div>
        <div class="lead text-base"><p>The best way to learn is to make things. This project brings ongoing experiments, real applications, and the ideas behind them into one thoughtfully designed space.</p><p>It is also a place to connect. You can sign in, send a message about collaboration, ask a question, offer feedback, or simply say hello.</p></div>
      </div>
    </section>
    <section class="section-space" style="background:var(--surface-alt)">
      <div class="container-wide">
        <span class="upper-label">What matters</span>
        <div class="feature-grid mt-10">
          <article class="feature-card"><div class="feature-icon"><Layers3 :size="23" /></div><h3>Craft</h3><p>Care in every layout, interaction, and piece of code.</p></article>
          <article class="feature-card"><div class="feature-icon"><Sparkles :size="23" /></div><h3>Curiosity</h3><p>Learning new ideas, trying things, and continuously improving.</p></article>
          <article class="feature-card"><div class="feature-icon"><HeartHandshake :size="23" /></div><h3>Connection</h3><p>Useful projects become better through thoughtful conversations.</p></article>
        </div>
      </div>
    </section>
    <div class="container-wide py-24 flex flex-col md:flex-row gap-8 justify-between items-start md:items-center">
      <div><span class="upper-label">Keep the conversation going</span><h2 class="h2 mt-5 mb-0">Have an idea?</h2></div>
      <RouterLink to="/contact" class="btn btn-primary">Get in touch <ArrowUpRight :size="16" /></RouterLink>
    </div>
  </div>
</template>
