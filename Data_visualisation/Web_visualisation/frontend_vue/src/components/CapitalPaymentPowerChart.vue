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
    const data = await api.get('/capital/payment-power');
    // data structure: [{ title: 'Book A', payment_rate: 0.5, arpu: 100, fans_count: 5000 }, ...]
    
    // Bubble chart: x=payment_rate, y=arpu, size=fans_count
    const bubbleData = data.map(d => [
      d.payment_rate * 100, // x: payment rate %
      d.arpu,               // y: ARPU
      d.fans_count,         // size
      d.title               // name
    ]);

    const option = {
      backgroundColor: "transparent",
      tooltip: { 
        trigger: "item",
        formatter: (params) => {
          return `${params.data[3]}<br/>付费率: ${params.data[0].toFixed(2)}%<br/>ARPU: ${params.data[1]}<br/>粉丝数: ${params.data[2]}`;
        }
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
        name: "付费率(%)", 
        nameTextStyle: { color: "#ddd" },
        axisLabel: { color: "#ddd" },
        splitLine: { lineStyle: { color: "#334155" } }
      },
      yAxis: { 
        type: "value", 
        name: "ARPU", 
        nameTextStyle: { color: "#ddd" },
        axisLabel: { color: "#ddd" },
        splitLine: { lineStyle: { color: "#334155" } }
      },
      series: [
        { 
          type: "scatter", 
          data: bubbleData,
          symbolSize: (data) => Math.sqrt(data[2]) / 5, // Scale size
          itemStyle: {
            color: new echarts.graphic.RadialGradient(0.4, 0.3, 1, [
              { offset: 0, color: 'rgb(251, 118, 123)' },
              { offset: 1, color: 'rgb(204, 46, 72)' }
            ]),
            shadowBlur: 10,
            shadowColor: 'rgba(204, 46, 72, 0.5)'
          }
        }
      ]
    };
    
    chart.setOption(option);
  } catch (error) {
    console.error("Failed to fetch payment power data", error);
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
