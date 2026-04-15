<template>
  <div class="view-container">
    <div class="grid-layout">
      <div class="grid-item">
        <div class="panel-box h-100">
          <div class="panel-header">作品 IP 价值排行榜</div>
          <div class="panel-body">
            <CapitalIpValueChart />
          </div>
        </div>
      </div>
      <div class="grid-item">
        <div class="panel-box h-100">
          <div class="panel-header">粉丝付费能力分析 (付费率 vs ARPU)</div>
          <div class="panel-body">
            <CapitalPaymentPowerChart />
          </div>
        </div>
      </div>
    </div>

    <div class="full-width-panel">
      <div class="panel-box h-100">
        <div class="panel-header">翻拍潜力分析</div>
        <div class="panel-body">
          <CapitalAdaptationPotentialChart />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import CapitalIpValueChart from '../components/CapitalIpValueChart.vue';
import CapitalPaymentPowerChart from '../components/CapitalPaymentPowerChart.vue';
import CapitalAdaptationPotentialChart from '../components/CapitalAdaptationPotentialChart.vue';
</script>

<style scoped>
.view-container {
  height: 100%;
  padding: 15px;
  overflow: auto;
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.grid-layout {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 15px;
  height: 50vh;
  min-height: 400px;
}

.full-width-panel {
  height: 50vh;
  min-height: 500px;
}

.grid-item {
  height: 100%;
  overflow: hidden;
}

.h-100 {
  height: 100%;
}
</style>
