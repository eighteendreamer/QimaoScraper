<template>
  <div class="view-container">
    <div class="grid-layout">
      <div class="grid-item">
        <div class="panel-box h-100">
          <div class="panel-header">热度增长率 Top 10</div>
          <div class="panel-body">
            <PlatformHeatGrowthChart />
          </div>
        </div>
      </div>
      <div class="grid-item">
        <div class="panel-box h-100">
          <div class="panel-header">新作品热度趋势</div>
          <div class="panel-body">
            <NewBookTrendChart />
          </div>
        </div>
      </div>
      <div class="grid-item">
        <div class="panel-box h-100">
          <div class="panel-header">新书人气增长分析</div>
          <div class="panel-body">
            <NewBookMonthlyGrowthChart />
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import PlatformHeatGrowthChart from '../components/PlatformHeatGrowthChart.vue';
import NewBookTrendChart from '../components/NewBookTrendChart.vue';
import NewBookMonthlyGrowthChart from '../components/NewBookMonthlyGrowthChart.vue';
</script>

<style scoped>
.view-container {
  height: 100%;
  padding: 15px;
  overflow: hidden;
}

.grid-layout {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 15px;
  height: 100%;
  width: 100%;
}

/* 当屏幕宽度大于1200px时显示3列 */
@media (min-width: 1200px) {
  .grid-layout {
    grid-template-columns: repeat(3, 1fr);
  }
}

/* 当屏幕宽度在800-1200px时显示2列 */
@media (max-width: 1199px) and (min-width: 800px) {
  .grid-layout {
    grid-template-columns: repeat(2, 1fr);
  }
}

/* 当屏幕宽度小于800px时显示1列 */
@media (max-width: 799px) {
  .grid-layout {
    grid-template-columns: 1fr;
  }
}

.grid-item {
  height: 100%;
  min-height: 400px;
  overflow: hidden;
}

.h-100 {
  height: 100%;
}
</style>
