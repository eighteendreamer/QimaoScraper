<template>
  <div class="chart-wrapper">
    <!-- 榜单选择器 -->
    <div class="rank-selector">
      <button 
        v-for="rank in rankOptions" 
        :key="rank.value"
        :class="['rank-btn', { active: selectedRank === rank.value }]"
        @click="selectRank(rank.value)"
      >
        {{ rank.label }}
      </button>
    </div>
    <!-- 图表容器 -->
    <div ref="chartRef" class="chart-container"></div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue';
import * as echarts from 'echarts';
import api from '../api';

const chartRef = ref(null);
let chart = null;

// 榜单选项
const rankOptions = [
  { label: '大热榜', value: '大热' },
  { label: '完结榜', value: '完结' },
  { label: '新书榜', value: '新书' }
];

const selectedRank = ref('大热');

// 颜色池
const colors = [
  '#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', 
  '#ec4899', '#06b6d4', '#84cc16', '#f97316', '#6366f1'
];

const loadData = async (rankName) => {
  try {
    const params = rankName ? { rank_name: rankName } : {};
    const data = await api.get('/platform/heat-growth', { params });

    // 如果没有数据
    if (!data || data.length === 0) {
      chart.clear();
      chart.setOption({
        title: { text: '暂无数据', left: 'center', textStyle: { color: '#666' } }
      });
      return;
    }

    // 斜率图：X轴是上月→本月，Y轴是热度值
    // 每本书一条线，连接上月和本月的两个点

    // 构建Series（每本书一条线）
    const series = data.map((book, index) => {
      return {
        name: book.title,
        type: 'line',
        data: [book.previous_heat, book.current_heat],
        smooth: false, // 斜率图不需要平滑
        symbol: 'circle',
        symbolSize: 8,
        itemStyle: {
          color: colors[index % colors.length]
        },
        lineStyle: {
          width: 3,
          color: colors[index % colors.length]
        },
        label: {
          show: true,
          position: 'right',
          formatter: '{b}',
          color: colors[index % colors.length],
          fontSize: 11
        },
        emphasis: {
          lineStyle: {
            width: 4
          }
        }
      };
    });

    const option = {
      backgroundColor: "transparent",
      tooltip: {
        trigger: 'item',
        backgroundColor: 'rgba(0,0,0,0.9)',
        borderColor: '#333',
        textStyle: { color: '#fff', fontSize: 12 },
        formatter: (params) => {
          const book = data[params.seriesIndex];
          const isCurrentMonth = params.dataIndex === 1;
          let res = `<b>${book.title}</b><br/>`;
          res += `榜单: ${book.rank_name}<br/>`;
          res += `${isCurrentMonth ? '本月' : '上月'}热度: ${params.value.toFixed(0)}<br/>`;
          if (isCurrentMonth) {
            // growth_rate 后端已经是百分比数值(如50代表50%)
            res += `增长率: <span style="color: ${book.growth_rate > 0 ? '#10b981' : '#ef4444'}">${book.growth_rate.toFixed(2)}%</span>`;
          }
          return res;
        }
      },
      grid: {
        top: '8%',
        left: '8%',
        right: '20%', // 给右侧标签留空间
        bottom: '8%',
        containLabel: false
      },
      xAxis: {
        type: 'category',
        data: ['上月', '本月'],
        axisLabel: {
          color: '#ddd',
          fontSize: 13,
          fontWeight: 'bold'
        },
        axisLine: {
          lineStyle: { color: '#334155', width: 2 }
        },
        axisTick: {
          show: true,
          lineStyle: { color: '#334155' }
        }
      },
      yAxis: {
        type: 'value',
        name: '热度值',
        nameTextStyle: {
          color: '#ddd',
          fontSize: 12
        },
        axisLabel: {
          color: '#bbb',
          formatter: (value) => {
            if (value >= 1000) {
              return (value / 1000).toFixed(1) + 'k';
            }
            return value;
          }
        },
        splitLine: {
          lineStyle: { color: '#334155', type: 'dashed' }
        }
      },
      series: series
    };

    chart.setOption(option, true);
  } catch (error) {
    console.error("Failed to fetch heat growth data", error);
  }
};

const selectRank = (rankValue) => {
  selectedRank.value = rankValue;
  loadData(rankValue);
};

const initChart = () => {
  if (chartRef.value) {
    chart = echarts.init(chartRef.value);
    loadData(selectedRank.value);
    
    window.addEventListener('resize', () => chart.resize());
  }
};

onMounted(() => {
  initChart();
});

onUnmounted(() => {
  if (chart) {
    chart.dispose();
    window.removeEventListener('resize', () => chart.resize());
  }
});
</script>

<style scoped>
.chart-wrapper {
  position: relative;
  width: 100%;
  height: 100%;
  padding-top: 40px; /* 给Rank Selector留空间 */
}

.chart-container {
  width: 100%;
  height: 100%;
}

.rank-selector {
  position: absolute;
  top: 0;
  right: 0;
  z-index: 10;
  display: flex;
  gap: 8px;
}

.rank-btn {
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.1);
  color: #94a3b8;
  padding: 4px 12px;
  border-radius: 4px;
  font-size: 12px;
  cursor: pointer;
  transition: all 0.3s;
}

.rank-btn:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #fff;
}

.rank-btn.active {
  background: #3b82f6;
  border-color: #3b82f6;
  color: #fff;
}
</style>
