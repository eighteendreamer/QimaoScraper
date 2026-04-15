<script setup>
import NavBar from './components/NavBar.vue'
</script>

<template>
  <div class="dashboard-container">
    <NavBar />
    <main class="dashboard-main">
      <router-view></router-view>
    </main>
  </div>
</template>

<style scoped>
</style>
