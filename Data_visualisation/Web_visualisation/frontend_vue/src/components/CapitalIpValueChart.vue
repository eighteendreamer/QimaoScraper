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
    const data = await api.get('/capital/ip-value');
    // data structure: [{ title: 'Book A', ip_value: 1000 }, ...]
    
    // Top 10
    const sortedData = data.slice(0, 10).reverse();
    const titles = sortedData.map(d => d.title);
    const values = sortedData.map(d => d.ip_value);

    const option = {
      backgroundColor: "transparent",
      tooltip: { trigger: "axis" },
      grid: {
        top: '5%',
        left: '5%',
        right: '10%',
        bottom: '5%',
        containLabel: true
      },
      xAxis: { 
        type: "value", 
        name: "IP价值", 
        axisLabel: { color: "#ddd" },
        splitLine: { lineStyle: { color: "#334155" } }
      },
      yAxis: { 
        type: "category", 
        data: titles, 
        axisLabel: { color: "#ddd", width: 100, overflow: 'truncate' },
        axisLine: { lineStyle: { color: "#334155" } }
      },
      series: [
        { 
          type: "bar", 
          data: values,
          itemStyle: {
            color: new echarts.graphic.LinearGradient(1, 0, 0, 0, [
              { offset: 0, color: '#f43f5e' },
              { offset: 1, color: '#be123c' }
            ]),
            borderRadius: [0, 4, 4, 0]
          },
          label: {
            show: true,
            position: 'right',
            color: '#fff'
          }
        }
      ]
    };
    
    chart.setOption(option);
  } catch (error) {
    console.error("Failed to fetch IP value data", error);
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
