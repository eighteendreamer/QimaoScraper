<template>
  <div ref="chartRef" class="chart-container"></div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue';
import * as echarts from 'echarts';
import api from '../api';

const chartRef = ref(null);
let chart = null;

const initChart = async () => {
  if (!chartRef.value) return;
  
  chart = echarts.init(chartRef.value);
  
  try {
    const data = await api.get('/author/category-avg-heat');
    const categories = data.map(d => d.category);
    const heats = data.map(d => d.avg_heat);

    const option = {
      backgroundColor: "transparent",
      tooltip: { trigger: "axis" },
      grid: {
        top: '15%',
        left: '5%',
        right: '5%',
        bottom: '10%',
        containLabel: true
      },
      xAxis: { 
        type: "category", 
        data: categories, 
        axisLabel: { color: "#ddd", rotate: 45 },
        axisLine: { lineStyle: { color: "#334155" } }
      },
      yAxis: { 
        type: "value", 
        name: "平均热度",
        axisLabel: { color: "#ddd" },
        splitLine: { lineStyle: { color: "#334155" } }
      },
      series: [
        { 
          type: "bar", 
          data: heats,
          itemStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: '#10b981' },
              { offset: 1, color: '#059669' }
            ]),
            borderRadius: [4, 4, 0, 0]
          }
        }
      ]
    };
    
    chart.setOption(option);
  } catch (error) {
    console.error("Failed to fetch category heat data", error);
  }
};

const resizeHandler = () => {
  chart?.resize();
};

onMounted(() => {
  initChart();
  window.addEventListener('resize', resizeHandler);
});

onUnmounted(() => {
  window.removeEventListener('resize', resizeHandler);
  chart?.dispose();
});
</script>

<style scoped>
.chart-container {
  width: 100%;
  height: 100%;
}
</style>
