<template>
  <div class="all-view">
    <div class="column col-left">
      <div class="panel-box">
        <div class="panel-header">类别词云图</div>
        <div class="panel-body">
          <CategoryWordCloud />
        </div>
      </div>
    </div>
    
    <div class="column col-center">
      <div class="panel-box main-panel">
        <div class="panel-header">榜单横向对比图</div>
        <div class="panel-body">
          <RankingComparisonChart />
        </div>
      </div>
    </div>

    <div class="column col-right">
      <div class="panel-box">
        <div class="panel-header">图表</div>
        <div class="panel-body">
          <TopBooksScatter />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import CategoryWordCloud from '../components/CategoryWordCloud.vue';
import RankingComparisonChart from '../components/RankingComparisonChart.vue';
import TopBooksScatter from '../components/TopBooksScatter.vue';
</script>

<style scoped>
.all-view {
  display: grid;
  grid-template-columns: 25% 50% 25%;
  gap: 15px;
  height: 100%;
}

.column {
  display: flex;
  flex-direction: column;
  height: 100%;
}
</style>
