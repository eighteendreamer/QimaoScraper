<template>
  <div class="view-container">
    <div class="grid-layout">
      <div class="grid-item item-main">
        <div class="panel-box h-100">
          <div class="panel-header">各类题材平均热度</div>
          <div class="panel-body">
            <AuthorCategoryBarChart />
          </div>
        </div>
      </div>
      <div class="grid-item item-side-1">
        <div class="panel-box h-100">
          <div class="panel-header">完结 vs 连载热度对比</div>
          <div class="panel-body">
            <AuthorStatusCompareChart />
          </div>
        </div>
      </div>
      <div class="grid-item item-side-2">
        <div class="panel-box h-100">
          <div class="panel-header">字数与热度关系分布</div>
          <div class="panel-body">
            <AuthorWordCountScatter />
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import AuthorCategoryBarChart from '../components/AuthorCategoryBarChart.vue';
import AuthorStatusCompareChart from '../components/AuthorStatusCompareChart.vue';
import AuthorWordCountScatter from '../components/AuthorWordCountScatter.vue';
</script>

<style scoped>
.view-container {
  height: 100%;
  padding: 15px;
  overflow: hidden;
}

.grid-layout {
  display: grid;
  grid-template-columns: 50% 25% 25%;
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
