<template>
  <header class="dashboard-header">
    <div class="header-left">
      <div class="header-title">七猫数据分析大平台</div>
    </div>
    <div class="header-center">
      <nav class="nav-tabs">
        <router-link to="/author" class="nav-tab-item" active-class="active">
          <span class="tab-text">作者</span>
        </router-link>
        <router-link to="/platform" class="nav-tab-item" active-class="active">
          <span class="tab-text">平台</span>
        </router-link>
        <router-link to="/" class="nav-tab-item center-tab" active-class="active">
          <span class="tab-text">全部</span>
        </router-link>
        <router-link to="/capital" class="nav-tab-item" active-class="active">
          <span class="tab-text">资本</span>
        </router-link>
        <router-link to="/reader" class="nav-tab-item" active-class="active">
          <span class="tab-text">读者</span>
        </router-link>
      </nav>
    </div>
    <div class="header-right">
      <div class="header-time">{{ currentTime }}</div>
    </div>
  </header>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue';

const currentTime = ref('');
let timer = null;

const updateTime = () => {
  currentTime.value = new Date().toLocaleString('zh-CN');
};

onMounted(() => {
  updateTime();
  timer = setInterval(updateTime, 1000);
});

onUnmounted(() => {
  if (timer) clearInterval(timer);
});
</script>

<style scoped>
.dashboard-header {
  height: var(--header-height);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  background: linear-gradient(to bottom, #111827, #0b0f19);
  border-bottom: 2px solid var(--border-color);
  position: relative;
  z-index: 100;
}

.header-left, .header-right {
  flex: 1;
}

.header-right {
  display: flex;
  justify-content: flex-end;
}

.header-title {
  font-size: 24px;
  font-weight: bold;
  letter-spacing: 2px;
  color: #fff;
  text-shadow: 0 0 10px rgba(59, 130, 246, 0.5);
  background: linear-gradient(90deg, #fff, #93c5fd);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}

.header-center {
  flex: 2;
  display: flex;
  justify-content: center;
  align-items: flex-start;
  height: 100%;
}

.nav-tabs {
  display: flex;
  gap: 15px;
  height: 100%;
  align-items: center;
}

.nav-tab-item {
  position: relative;
  width: 110px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  color: var(--text-secondary);
  font-size: 16px;
  font-weight: 500;
  transition: all 0.3s;
  background: #1f2937;
  /* Standard Trapezoid (Wider Bottom): Author, Platform, Capital, Reader */
  clip-path: polygon(15% 0, 85% 0, 100% 100%, 0% 100%);
  text-decoration: none;
  margin-top: 5px; /* Slight offset to align vertically center or top */
}

/* Center tab (All): Inverted Trapezoid (Wider Top) & Larger */
.nav-tab-item.center-tab {
  width: 140px;
  height: 55px;
  font-size: 18px;
  font-weight: bold;
  background: #1f2937;
  /* Inverted Trapezoid */
  clip-path: polygon(0 0, 100% 0, 85% 100%, 15% 100%);
  margin-top: 0; /* Flush with top */
}

.nav-tab-item:hover {
  background: #374151;
  color: #fff;
}

.nav-tab-item.active {
  background: var(--accent-color);
  color: #fff;
  box-shadow: 0 0 15px rgba(59, 130, 246, 0.4);
}

.tab-text {
  z-index: 1;
}

.header-time {
  font-family: monospace;
  font-size: 16px;
  color: var(--text-secondary);
}
</style>
