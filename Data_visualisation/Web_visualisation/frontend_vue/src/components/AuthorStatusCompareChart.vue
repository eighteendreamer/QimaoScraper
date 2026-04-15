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
    const data = await api.get('/author/status-heat-compare');
    // data structure: [{ status: '连载', avg_heat: 3000 }, { status: '完结', avg_heat: 2500 }]
    
    const statuses = data.map(d => d.status);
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
        data: statuses, 
        axisLabel: { color: "#ddd" },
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
          barWidth: '40%',
          itemStyle: {
            color: (params) => {
              const colors = ['#f59e0b', '#ec4899'];
              return colors[params.dataIndex % colors.length];
            },
            borderRadius: [4, 4, 0, 0]
          },
          label: {
            show: true,
            position: 'top',
            color: '#fff'
          }
        }
      ]
    };
    
    chart.setOption(option);
  } catch (error) {
    console.error("Failed to fetch status heat data", error);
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
