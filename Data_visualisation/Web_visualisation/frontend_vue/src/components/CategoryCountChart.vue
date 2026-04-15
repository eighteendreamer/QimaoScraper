<template>
  <div class="category-count-container">
    <div class="chart-header">
      <h3>小说一级分类统计</h3>
      <p>按一级分类统计小说数量</p>
    </div>
    <div ref="chartRef" class="chart-content"></div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue';
import * as echarts from 'echarts';
import api from '../api';

const chartRef = ref(null);
let chart = null;
const categoryData = ref([]);

const initChart = async () => {
  if (!chartRef.value) return;
  
  chart = echarts.init(chartRef.value);
  
  try {
    const data = await api.get('/platform/category-counts');
    categoryData.value = data;
    updateChart();
  } catch (error) {
    console.error("Failed to fetch category counts", error);
  }
};

const updateChart = () => {
  if (!chart || categoryData.value.length === 0) return;
  
  const option = {
    backgroundColor: "transparent",
    title: {
      text: `小说一级分类统计 (${categoryData.value.length} 个分类)`,
      left: 'center',
      top: 10,
      textStyle: {
        color: '#fff',
        fontSize: 16
      }
    },
    tooltip: {
      trigger: 'item',
      formatter: (params) => {
        return `${params.name}: ${params.value} 本`;
      }
    },
    grid: {
      top: '20%',
      left: '5%',
      right: '5%',
      bottom: '10%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: categoryData.value.map(item => item.category),
      axisLabel: { color: '#ddd' },
      axisLine: { lineStyle: { color: '#334155' } }
    },
    yAxis: {
      type: 'value',
      name: '小说数量',
      nameTextStyle: { color: '#ddd' },
      axisLabel: { color: '#ddd' },
      splitLine: { lineStyle: { color: '#334155' } }
    },
    series: [
      {
        name: '小说数量',
        type: 'bar',
        data: categoryData.value.map(item => item.count),
        itemStyle: {
          color: function(params) {
            // 根据索引生成不同颜色
            const colors = ['#3b82f6', '#ec4899', '#10b981', '#f59e0b', '#8b5cf6', '#0ea5e9', '#f97316', '#a3e635'];
            return colors[params.dataIndex % colors.length];
          }
        },
        emphasis: {
          focus: 'series',
          blurScope: 'coordinateSystem',
          itemStyle: {
            color: function(params) {
              const colors = ['#2563eb', '#db2777', '#059669', '#f59e0b', '#7c3aed', '#0ea5e9', '#f97316', '#a3e635'];
              return colors[params.dataIndex % colors.length];
            }
          }
        }
      }
    ]
  };
  
  chart.setOption(option, true);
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
.category-count-container {
  width: 100%;
  height: 100%;
  position: relative;
  padding: 10px;
}

.chart-header {
  margin-bottom: 10px;
  text-align: center;
}

.chart-header h3 {
  color: #fff;
  font-size: 18px;
  margin: 0;
}

.chart-header p {
  color: #9ca3af;
  font-size: 12px;
  margin: 5px 0 0 0;
}

.chart-content {
  width: 100%;
  height: 100%;
}
</style>