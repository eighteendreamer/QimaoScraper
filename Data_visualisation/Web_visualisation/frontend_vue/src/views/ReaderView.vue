<template>
  <div class="view-container">
    <div class="grid-layout">
      <div class="grid-item">
        <div class="panel-box h-100">
          <div class="panel-header">各分类 Top 5 热门作品</div>
          <div class="panel-body">
            <ReaderTopBooksList />
          </div>
        </div>
      </div>
      <div class="grid-item">
        <div class="panel-box h-100">
          <div class="panel-header">高热低分作品避坑 (热度>均值 & 评分<均分)</div>
          <div class="panel-body">
            <ReaderHighHeatLowScoreScatter />
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import ReaderTopBooksList from '../components/ReaderTopBooksList.vue';
import ReaderHighHeatLowScoreScatter from '../components/ReaderHighHeatLowScoreScatter.vue';
</script>

<style scoped>
.view-container {
  height: 100%;
  padding: 15px;
  overflow: hidden;
}

.grid-layout {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 15px;
  height: 100%;
  width: 100%;
}

.grid-item {
  height: 100%;
  overflow: hidden;
}

.h-100 {
  height: 100%;
}
</style>
