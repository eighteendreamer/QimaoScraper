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
    const data = await api.get('/author/wordcount-vs-heat');
    // data structure: [{ word_count: 100000, heat: 5000 }, ...]
    
    const scatterData = data.map(d => [d.word_count, d.heat]);

    const option = {
      backgroundColor: "transparent",
      tooltip: { 
        trigger: "item",
        formatter: (params) => `字数: ${(params.value[0]/10000).toFixed(1)}万<br/>热度: ${params.value[1]}`
      },
      grid: {
        top: '15%',
        left: '10%',
        right: '10%',
        bottom: '10%',
        containLabel: true
      },
      xAxis: { 
        type: "value", 
        name: "字数",
        nameTextStyle: { color: "#ddd" },
        axisLabel: { color: "#ddd", formatter: (val) => (val/10000) + '万' },
        splitLine: { lineStyle: { color: "#334155" } }
      },
      yAxis: { 
        type: "value", 
        name: "热度",
        nameTextStyle: { color: "#ddd" },
        axisLabel: { color: "#ddd" },
        splitLine: { lineStyle: { color: "#334155" } }
      },
      series: [
        { 
          type: "scatter", 
          data: scatterData,
          itemStyle: { color: "#8b5cf6", opacity: 0.7 },
          symbolSize: 8
        }
      ]
    };
    
    chart.setOption(option);
  } catch (error) {
    console.error("Failed to fetch word count data", error);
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
