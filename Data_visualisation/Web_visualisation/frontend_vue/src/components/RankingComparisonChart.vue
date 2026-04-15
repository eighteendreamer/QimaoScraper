<template>
  <div class="ranking-comparison-container">
    <div class="controls">
      <div class="toggle-group">
        <button 
          :class="{ active: viewMode === 'all' }" 
          @click="changeViewMode('all')"
        >全部</button>
        <button 
          :class="{ active: viewMode === 'male' }" 
          @click="changeViewMode('male')"
        >男频</button>
        <button 
          :class="{ active: viewMode === 'female' }" 
          @click="changeViewMode('female')"
        >女频</button>
      </div>
      <div class="count-selector">
        <span>显示数量：</span>
        <select v-model="displayCount" @change="updateChart">
          <option value="10">Top 10</option>
          <option value="20">Top 20</option>
          <option value="30">Top 30</option>
          <option value="50">Top 50</option>
        </select>
      </div>
    </div>
    
    <div ref="chartRef" class="chart-content"></div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue';
import * as echarts from 'echarts';
import api from '../api';

const chartRef = ref(null);
let chart = null;
const viewMode = ref('all'); // 'all', 'male', 'female'
const displayCount = ref('10');
const allBooksData = ref([]);

// 颜色配置
const colorPalette = {
  male: '#3b82f6', // 蓝色
  female: '#ec4899', // 粉色
  default: '#888888'
};

// 从后端获取数据
const fetchData = async () => {
  try {
    console.log('开始获取排行榜数据...');
    const response = await api.get('/platform/ranking-comparison');
    console.log('API响应:', response);

    // 检查response的结构（注意：api拦截器已经提取了data字段，response直接就是数组）
    if (!response) {
      console.error('API响应为空');
      allBooksData.value = [];
      return;
    }

    // 检查response是否为数组
    if (!Array.isArray(response)) {
      console.error('API响应不是数组:', response);
      allBooksData.value = [];
      return;
    }

    // response直接就是数组，赋值给allBooksData.value
    allBooksData.value = response;
    console.log('数据加载完成，数据长度:', allBooksData.value.length);
    
    // 确保图表已初始化后再更新
    if (chart) {
      updateChart();
    } else {
      console.log('图表尚未初始化，等待初始化...');
    }
  } catch (error) {
    console.error('获取排行榜数据失败:', error);
  }
};

// 更新图表
const updateChart = () => {
  if (!chart || allBooksData.value.length === 0) {
    console.log('图表未初始化或无数据');
    return;
  }

  console.log('原始数据长度:', allBooksData.value.length);
  
  // 1. 根据 viewMode 筛选数据
  let displayBooks = [...allBooksData.value];
  
  if (viewMode.value === 'male') {
    displayBooks = displayBooks.filter(book => book.gender === 'male' || book.gender === '男生');
    console.log('男频筛选后数据长度:', displayBooks.length);
  } else if (viewMode.value === 'female') {
    displayBooks = displayBooks.filter(book => book.gender === 'female' || book.gender === '女生');
    console.log('女频筛选后数据长度:', displayBooks.length);
  } else {
    console.log('全部数据长度:', displayBooks.length);
  }
  
  // 2. 按热度排序并取前N个
  const topBooks = displayBooks
    .sort((a, b) => (b.popularity || 0) - (a.popularity || 0))
    .slice(0, parseInt(displayCount.value));
  
  console.log('排序并切片后数据长度:', topBooks.length);
  
  // 3. 准备图表数据
  const categories = topBooks.map(book => book.title);
  const data = topBooks.map(book => ({
    value: book.popularity || 0,
    itemStyle: {
      color: book.gender === 'male' ? colorPalette.male : colorPalette.female
    },
    label: {
      show: true,
      position: 'right',
      formatter: (params) => {
        return params.value.toLocaleString();
      }
    }
  }));
  
  // 4. 设置图表选项
  const option = {
    title: {
      text: '作品热度排行榜',
      left: 'center',
      textStyle: {
        color: '#fff',
        fontSize: 16
      }
    },
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'shadow'
      },
      formatter: (params) => {
        const data = params[0];
        const book = topBooks[params[0].dataIndex];
        return `
          <div style="font-weight: bold; margin-bottom: 5px;">${book.title}</div>
          <div>作者: ${book.author}</div>
          <div>分类: ${book.category1_name || '未知'} / ${book.category2_name || '未知'}</div>
          <div>热度: ${(book.popularity || 0).toLocaleString()}</div>
          <div>阅读量: ${(book.read_count || 0).toLocaleString()}</div>
          <div>状态: ${book.status || '未知'}</div>
        `;
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'value',
      name: '热度',
      nameTextStyle: {
        color: '#ddd',
        fontSize: 12
      },
      axisLine: {
        lineStyle: {
          color: '#666'
        }
      },
      axisLabel: {
        color: '#ddd'
      },
      splitLine: {
        lineStyle: {
          color: '#2d3a4b'
        }
      }
    },
    yAxis: {
      type: 'category',
      data: categories,
      axisLabel: {
        color: '#ddd',
        fontSize: 12,
        formatter: (value, index) => {
          // 显示排名
          return `${index + 1}. ${value}`;
        }
      },
      axisLine: {
        show: false
      },
      axisTick: {
        show: false
      }
    },
    series: [
      {
        name: '热度',
        type: 'bar',
        data: data,
        barWidth: '60%',
        itemStyle: {
          borderRadius: [0, 4, 4, 0],
          color: (params) => {
            const book = topBooks[params.dataIndex];
            return book.gender === 'male' ? colorPalette.male : colorPalette.female;
          }
        },
        emphasis: {
          itemStyle: {
            opacity: 0.8
          }
        },
        label: {
          show: true,
          position: 'right',
          color: '#fff',
          formatter: (params) => {
            return params.value.toLocaleString();
          }
        }
      }
    ]
  };

  console.log('更新图表，数据长度:', topBooks.length);
  chart.setOption(option, true);
  chart.resize();
};

const changeViewMode = (mode) => {
  viewMode.value = mode;
  updateChart();
};

const initChart = () => {
  if (!chartRef.value) return;
  chart = echarts.init(chartRef.value);
  console.log('ECharts图表初始化完成');
  
  // 确保图表初始化完成后再获取数据
  fetchData();
};

const resizeHandler = () => {
  chart?.resize();
  console.log('图表已调整大小');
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
.ranking-comparison-container {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
}

.controls {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  padding: 0 16px;
}

.toggle-group {
  display: flex;
  gap: 8px;
}

button {
  padding: 6px 12px;
  border: 1px solid #4a5568;
  background: #2d3748;
  color: #cbd5e0;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.2s;
}

button:hover {
  background: #4a5568;
}

button.active {
  background: #4299e1;
  border-color: #4299e1;
  color: white;
}

.count-selector {
  display: flex;
  align-items: center;
  color: #cbd5e0;
  gap: 8px;
}

select {
  padding: 4px 8px;
  border-radius: 4px;
  background: #2d3748;
  border: 1px solid #4a5568;
  color: #cbd5e0;
  cursor: pointer;
}

.chart-content {
  flex: 1;
  min-height: 500px;
}
</style>
