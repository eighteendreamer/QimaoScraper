<template>
  <div ref="chartRef" class="chart-container"></div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue';
import * as echarts from 'echarts';
import 'echarts-wordcloud';
import api from '../api';

const chartRef = ref(null);
let chart = null;

const initChart = async () => {
  if (!chartRef.value) return;
  
  chart = echarts.init(chartRef.value);
  
  try {
    const data = await api.get('/platform/category-counts');
    const colors = ["#03a9f4", "#4caf50", "#ff9800", "#e91e63", "#9c27b0", "#00bcd4", "#8bc34a"];
    
    const words = data.map(d => ({
      name: d.category,
      value: d.count,  // 使用小说数量作为词云图的值
      textStyle: {
        color: colors[Math.floor(Math.random() * colors.length)]
      }
    }));

    const option = {
      backgroundColor: "transparent",
      tooltip: { show: true },
      series: [{
        type: "wordCloud",
        shape: "circle",
        gridSize: 8,
        sizeRange: [12, 40],
        rotationRange: [-45, 45],
        textStyle: { fontFamily: "sans-serif" },
        width: '100%',
        height: '100%',
        data: words
      }]
    };
    
    chart.setOption(option);
  } catch (error) {
    console.error("Failed to fetch word cloud data", error);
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
