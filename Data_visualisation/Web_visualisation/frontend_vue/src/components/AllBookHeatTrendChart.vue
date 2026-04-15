<template>
  <div class="charts-container">
    <div class="controls">
      <div class="toggle-group">
        <button 
          :class="{ active: viewMode === 'all' }" 
          @click="changeViewMode('all')"
        >Top 10</button>
        <button 
          :class="{ active: viewMode === 'male' }" 
          @click="changeViewMode('male')"
        >男频</button>
        <button 
          :class="{ active: viewMode === 'female' }" 
          @click="changeViewMode('female')"
        >女频</button>
      </div>
    </div>
    
    <div ref="chartRef" class="chart-content"></div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, nextTick } from 'vue';
import * as echarts from 'echarts';
import api from '../api';

const chartRef = ref(null);
let chart = null;
const viewMode = ref('all'); // 'all', 'male', 'female'
const allBooksData = ref([]); // 存储所有书籍数据

// 获取每本书的最大热度 (辅助函数)
const getMaxHeat = (book) => {
  if (book.trend && book.trend.length > 0) {
    return Math.max(...book.trend.map(d => d.heat));
  }
  return 0;
};

const updateChart = () => {
  if (!chart || allBooksData.value.length === 0) return;

  // 1. 根据 viewMode 筛选数据
  let displayBooks = [];
  
  if (viewMode.value === 'all') {
    // Top 15 逻辑: 男频 Top 15 + 女频 Top 15
    const maleBooks = allBooksData.value.filter(b => b.gender === 'male');
    const femaleBooks = allBooksData.value.filter(b => b.gender !== 'male'); // 假设非male即女频
        
    // 排序并取 Top 15
    maleBooks.sort((a, b) => getMaxHeat(b) - getMaxHeat(a));
    femaleBooks.sort((a, b) => getMaxHeat(b) - getMaxHeat(a));
        
    displayBooks = [...maleBooks.slice(0, 15), ...femaleBooks.slice(0, 15)];
  } else if (viewMode.value === 'male') {
    // 全部男频
    displayBooks = allBooksData.value.filter(b => b.gender === 'male');
  } else if (viewMode.value === 'female') {
    // 全部女频
    displayBooks = allBooksData.value.filter(b => b.gender !== 'male');
  }

  // 2. 提取日期
  const dateSet = new Set();
  displayBooks.forEach(book => {
    book.trend.forEach(point => dateSet.add(point.date));
  });
  const dates = Array.from(dateSet).sort();

  // 3. 构建 Series
  const seriesList = [];
  displayBooks.forEach(book => {
    const dataMap = new Map(book.trend.map(t => [t.date, t.heat]));
    const seriesData = dates.map(date => dataMap.get(date) || null);
    
    // 为每本书生成唯一的颜色
    const color = generateUniqueColor(book.book_id);
    
    // 辅助函数：根据book_id生成唯一颜色
    function generateUniqueColor(bookId) {
      if (!bookId) return '#888888';
      
      // 使用bookId的哈希值生成颜色
      let hash = 0;
      for (let i = 0; i < bookId.length; i++) {
        hash = bookId.charCodeAt(i) + ((hash << 5) - hash);
      }
      
      // 生成RGB颜色
      const r = (hash & 0xFF) % 256;
      const g = ((hash >> 8) & 0xFF) % 256;
      const b = ((hash >> 16) & 0xFF) % 256;
      
      return `rgb(${r}, ${g}, ${b})`;
    } // 男频: 蓝色, 女频: 粉色
    
    // 如果不是 Top 10 模式，线条可以细一点，透明度低一点，因为数据量可能很大
    const isDenseMode = viewMode.value !== 'all';
    
    seriesList.push({
      name: book.title,
      type: 'line',
      data: seriesData,
      smooth: true,
      showSymbol: true, // 始终显示数据点
      symbolSize: 4, // 设置点的大小
      lineStyle: {
        width: isDenseMode ? 1 : 2,
        opacity: isDenseMode ? 0.5 : 1,
        color: color
      },
      itemStyle: {
        color: color
      },
      emphasis: {
        focus: 'series',
        blurScope: 'coordinateSystem',
        lineStyle: {
          width: 4,
          opacity: 1
        },
        z: 10
      },
      connectNulls: true,
      triggerLineEvent: true
    });
  });

  // 4. 设置 Option
  const titleMap = {
    'all': `大热榜 Top 30 热度趋势 (男/女频各Top15)`,
    'male': `男频大热榜热度趋势 (共 ${displayBooks.length} 本)`,
    'female': `女频大热榜热度趋势 (共 ${displayBooks.length} 本)`
  };

  const option = {
    backgroundColor: "transparent",
    title: {
      text: titleMap[viewMode.value],
      left: 'center',
      top: 10,
      textStyle: {
        color: '#fff',
        fontSize: 16
      }
    },
    // Legend 在数据量大时可能太乱，Top 10 模式显示，其他模式限制数量或隐藏
    legend: {
      top: 40,
      textStyle: { color: '#ddd' },
      type: 'scroll', // 支持滚动
      data: displayBooks.map(b => b.title),
      show: true
    },
    tooltip: { 
      trigger: "item",
      confine: true, // 防止Tooltip被裁剪
      formatter: (params) => {
        // params.seriesName 是书名
        // params.name 是日期 (x轴)
        // params.value 是热度 (y轴)
        const date = params.name;
        const heat = params.value;
        const title = params.seriesName;
              
        return `
          <div style="font-weight: bold; color: #fff; margin-bottom: 4px;">${title}</div>
          <div style="font-size: 12px; color: #ccc;">日期: ${date}</div>
          <div style="font-size: 12px; color: #fff;">热度: <span style="color: #4ade80; font-weight: bold;">${heat}</span></div>
        `;
      },
      backgroundColor: 'rgba(30, 41, 59, 0.9)',
      borderColor: '#475569',
      textStyle: { color: '#fff' },
      padding: 8,
      show: true,
      axisPointer: {
        type: 'cross',
        label: {
          backgroundColor: '#666'
        }
      }
    },
    grid: {
      top: '20%', // 留出更多空间给 Legend
      left: '5%',
      right: '5%',
      bottom: '10%',
      containLabel: true
    },
    xAxis: { 
      type: "category", 
      data: dates, 
      axisLabel: { color: "#ddd" },
      axisLine: { lineStyle: { color: "#334155" } }
    },
    yAxis: { 
      type: "value", 
      name: "热度",
      nameTextStyle: { color: "#ddd" },
      axisLabel: { color: "#ddd" },
      splitLine: { lineStyle: { color: "#334155" } }
    },
    series: seriesList
  };
  
  chart.setOption(option, true); // true: not merge, clear old data
};

const changeViewMode = (mode) => {
  viewMode.value = mode;
  updateChart();
};

const initChart = async () => {
  if (!chartRef.value) return;
  if (!chart) chart = echarts.init(chartRef.value);
  
  try {
    const books = await api.get('/platform/all-book-trend');
    allBooksData.value = books;
    updateChart();
  } catch (error) {
    console.error("Failed to fetch all book trend data", error);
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
.charts-container {
  width: 100%;
  height: 100%;
  position: relative;
  padding: 10px;
}

.chart-content {
  width: 100%;
  height: 100%;
}

.controls {
  position: absolute;
  top: 5px;
  right: 10px;
  z-index: 20;
}

.toggle-group {
  display: flex;
  background: rgba(30, 41, 59, 0.8);
  border-radius: 4px;
  overflow: hidden;
  border: 1px solid #334155;
}

.toggle-group button {
  background: transparent;
  border: none;
  color: #94a3b8;
  padding: 4px 12px;
  font-size: 12px;
  cursor: pointer;
  transition: all 0.2s;
}

.toggle-group button:hover {
  color: #fff;
  background: rgba(255, 255, 255, 0.1);
}

.toggle-group button.active {
  background: #3b82f6;
  color: #fff;
}
</style>
