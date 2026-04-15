<template>
  <div class="adaptation-container">
    <div class="controls">
      <div class="selector">
        <span>选择作品:</span>
        <select v-model="selectedBookIndex" @change="updateRadarChart">
          <option v-for="(book, index) in topBooks" :key="book.book_id" :value="index">
            {{ index + 1 }}. {{ book.title }} ({{ book.adaptation_score.toFixed(2) }})
          </option>
        </select>
      </div>
    </div>

    <div class="charts-layout">
      <div ref="radarChartRef" class="radar-chart"></div>
      <div ref="barChartRef" class="bar-chart"></div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue';
import * as echarts from 'echarts';
import api from '../api';

const radarChartRef = ref(null);
const barChartRef = ref(null);
let radarChart = null;
let barChart = null;
const topBooks = ref([]);
const selectedBookIndex = ref(0);

const initCharts = async () => {
  if (!radarChartRef.value || !barChartRef.value) return;

  radarChart = echarts.init(radarChartRef.value);
  barChart = echarts.init(barChartRef.value);

  try {
    const data = await api.get('/capital/adaptation-potential?limit=50');
    topBooks.value = data;

    if (data.length > 0) {
      updateRadarChart();
      updateBarChart();
    }
  } catch (error) {
    console.error("获取翻拍潜力数据失败", error);
  }
};

const updateRadarChart = () => {
  if (!radarChart || topBooks.value.length === 0) return;

  const book = topBooks.value[selectedBookIndex.value];

  const option = {
    backgroundColor: "transparent",
    title: {
      text: `翻拍潜力分析 - ${book.title}`,
      left: 'center',
      top: '3%',
      textStyle: {
        color: '#fff',
        fontSize: 16
      }
    },
    tooltip: {
      trigger: 'item',
      formatter: (params) => {
        const indicators = ['热度稳定性', '题材匹配度', '读者粘性', '作者等级', '话题性'];
        let html = `<div style="font-weight: bold; margin-bottom: 5px;">${book.title}</div>`;
        html += `<div>排名: 第${book.adaptation_rank}名</div>`;
        html += `<div>综合分数: ${book.adaptation_score.toFixed(4)}</div>`;
        html += '<div style="margin-top: 8px;">各维度得分:</div>';
        params.value.forEach((val, idx) => {
          html += `<div>${indicators[idx]}: ${val.toFixed(4)}</div>`;
        });
        return html;
      }
    },
    radar: {
      indicator: [
        { name: '热度稳定性\n(30%)', max: 1 },
        { name: '题材匹配度\n(25%)', max: 1 },
        { name: '读者粘性\n(20%)', max: 1 },
        { name: '作者等级\n(15%)', max: 1 },
        { name: '话题性\n(10%)', max: 1 }
      ],
      center: ['50%', '55%'],
      radius: '60%',
      axisName: {
        color: '#ddd',
        fontSize: 12
      },
      splitArea: {
        areaStyle: {
          color: ['rgba(59, 130, 246, 0.1)', 'rgba(59, 130, 246, 0.2)']
        }
      },
      splitLine: {
        lineStyle: {
          color: 'rgba(255, 255, 255, 0.2)'
        }
      },
      axisLine: {
        lineStyle: {
          color: 'rgba(255, 255, 255, 0.2)'
        }
      }
    },
    series: [{
      type: 'radar',
      data: [
        {
          value: [
            book.stability_score,
            book.category_score,
            book.retention_score,
            book.author_score,
            book.topic_score
          ],
          name: book.title,
          areaStyle: {
            color: new echarts.graphic.RadialGradient(0.5, 0.5, 0.8, [
              { offset: 0, color: 'rgba(59, 130, 246, 0.5)' },
              { offset: 1, color: 'rgba(59, 130, 246, 0.1)' }
            ])
          },
          lineStyle: {
            color: '#3b82f6',
            width: 2
          },
          itemStyle: {
            color: '#3b82f6'
          }
        }
      ]
    }]
  };

  radarChart.setOption(option, true);
};

const updateBarChart = () => {
  if (!barChart || topBooks.value.length === 0) return;

  // 显示前20名
  const displayBooks = topBooks.value.slice(0, 20).reverse();
  const titles = displayBooks.map(d => d.title);
  const scores = displayBooks.map(d => d.adaptation_score);

  const option = {
    backgroundColor: "transparent",
    title: {
      text: '翻拍潜力 Top 20 排行榜',
      left: 'center',
      top: '3%',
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
        const book = displayBooks[params[0].dataIndex];
        return `
          <div style="font-weight: bold; margin-bottom: 5px;">${book.title}</div>
          <div>排名: 第${book.adaptation_rank}名</div>
          <div>作者: ${book.author}</div>
          <div>分类: ${book.category1_name}/${book.category2_name}</div>
          <div>综合分数: ${book.adaptation_score.toFixed(4)}</div>
          <div style="margin-top: 5px;">各维度分数:</div>
          <div>・热度稳定性: ${book.stability_score.toFixed(4)}</div>
          <div>・题材匹配度: ${book.category_score.toFixed(4)}</div>
          <div>・读者粘性: ${book.retention_score.toFixed(4)}</div>
          <div>・作者等级: ${book.author_score.toFixed(4)}</div>
          <div>・话题性: ${book.topic_score.toFixed(4)}</div>
        `;
      }
    },
    grid: {
      top: '12%',
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'value',
      name: '综合分数',
      nameTextStyle: {
        color: '#ddd',
        fontSize: 12
      },
      axisLabel: {
        color: '#ddd',
        formatter: (value) => value.toFixed(2)
      },
      splitLine: {
        lineStyle: {
          color: 'rgba(255, 255, 255, 0.1)'
        }
      }
    },
    yAxis: {
      type: 'category',
      data: titles,
      axisLabel: {
        color: '#ddd',
        fontSize: 11,
        width: 120,
        overflow: 'truncate',
        formatter: (value, index) => {
          return `${20 - index}. ${value}`;
        }
      },
      axisLine: {
        show: false
      },
      axisTick: {
        show: false
      }
    },
    series: [{
      type: 'bar',
      data: scores,
      barWidth: '60%',
      itemStyle: {
        color: new echarts.graphic.LinearGradient(1, 0, 0, 0, [
          { offset: 0, color: '#3b82f6' },
          { offset: 1, color: '#1d4ed8' }
        ]),
        borderRadius: [0, 4, 4, 0]
      },
      label: {
        show: true,
        position: 'right',
        color: '#fff',
        fontSize: 11,
        formatter: (params) => params.value.toFixed(3)
      }
    }]
  };

  barChart.setOption(option, true);
};

const resizeHandler = () => {
  radarChart?.resize();
  barChart?.resize();
};

onMounted(() => {
  initCharts();
  window.addEventListener('resize', resizeHandler);
});

onUnmounted(() => {
  window.removeEventListener('resize', resizeHandler);
  radarChart?.dispose();
  barChart?.dispose();
});
</script>

<style scoped>
.adaptation-container {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
}

.controls {
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 10px 16px;
  margin-bottom: 10px;
}

.selector {
  display: flex;
  align-items: center;
  color: #cbd5e0;
  gap: 8px;
}

select {
  padding: 6px 12px;
  border-radius: 4px;
  background: #2d3748;
  border: 1px solid #4a5568;
  color: #cbd5e0;
  cursor: pointer;
  min-width: 300px;
  max-width: 400px;
}

.charts-layout {
  flex: 1;
  display: grid;
  grid-template-columns: 45% 55%;
  gap: 15px;
  min-height: 0;
}

.radar-chart,
.bar-chart {
  width: 100%;
  height: 100%;
  min-height: 400px;
}
</style>
