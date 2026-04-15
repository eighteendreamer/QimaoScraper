<template>
  <div ref="chartRef" class="chart-container"></div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue';
import * as echarts from 'echarts';
import api from '../api';

const chartRef = ref(null);
let chart = null;

// 分类颜色映射
const categoryColors = {
  '男频': '#3b82f6',
  '女频': '#ec4899',
  '都市': '#10b981',
  '玄幻': '#8b5cf6',
  '仙侠': '#06b6d4',
  '科幻': '#f59e0b',
  '历史': '#ef4444',
  '游戏': '#84cc16',
  '未分类': '#94a3b8'
};

const initChart = async () => {
  if (!chartRef.value) return;

  chart = echarts.init(chartRef.value);

  try {
    const data = await api.get('/platform/new-book-monthly-growth');

    if (!data || data.length === 0) {
      chart.setOption({
        backgroundColor: "transparent",
        title: {
          text: '暂无数据',
          left: 'center',
          top: 'center',
          textStyle: { color: '#666', fontSize: 14 }
        }
      });
      return;
    }

    // 按分类分组数据
    const categoriesSet = new Set(data.map(d => d.category));
    const categories = Array.from(categoriesSet);

    // 为每个分类准备散点数据
    const seriesData = categories.map(category => {
      const categoryData = data.filter(d => d.category === category);

      return {
        name: category,
        type: 'scatter',
        symbolSize: (dataItem) => {
          // 气泡大小根据阅读量计算 (避免过大或过小)
          const readCount = dataItem[2];
          const minSize = 8;
          const maxSize = 40;
          const scaledSize = Math.sqrt(readCount) / 10;
          return Math.min(Math.max(minSize, scaledSize), maxSize);
        },
        data: categoryData.map(book => [
          book.heat_growth_rate,     // X: 热度增长率
          book.read_growth_rate,     // Y: 人气增长率
          book.avg_read_count,       // 气泡大小数据
          book.title,                // 书名
          book.author,               // 作者
          book.avg_heat              // 平均热度
        ]),
        itemStyle: {
          color: categoryColors[category] || '#94a3b8',
          opacity: 0.7
        },
        emphasis: {
          itemStyle: {
            opacity: 1,
            borderColor: '#fff',
            borderWidth: 2,
            shadowBlur: 10,
            shadowColor: 'rgba(0, 0, 0, 0.5)'
          }
        }
      };
    });

    const option = {
      backgroundColor: "transparent",
      tooltip: {
        trigger: 'item',
        backgroundColor: 'rgba(0, 0, 0, 0.9)',
        borderColor: '#333',
        textStyle: { color: '#fff' },
        formatter: (params) => {
          const [heatGrowth, readGrowth, avgRead, title, author, avgHeat] = params.data;
          return `
            <b>${title}</b><br/>
            作者: ${author}<br/>
            分类: ${params.seriesName}<br/>
            <hr style="margin: 5px 0; border-color: #555;"/>
            热度增长率: <span style="color: ${heatGrowth > 0 ? '#10b981' : '#ef4444'}">${heatGrowth.toFixed(2)}%</span><br/>
            人气增长率: <span style="color: ${readGrowth > 0 ? '#10b981' : '#ef4444'}">${readGrowth.toFixed(2)}%</span><br/>
            平均阅读量: ${avgRead.toFixed(0)}<br/>
            平均热度: ${avgHeat.toFixed(0)}
          `;
        }
      },
      legend: {
        data: categories,
        textStyle: { color: '#ddd', fontSize: 11 },
        top: '3%',
        left: 'center',
        type: 'scroll'
      },
      grid: {
        top: '15%',
        left: '10%',
        right: '8%',
        bottom: '12%',
        containLabel: true
      },
      xAxis: {
        type: 'value',
        name: '热度增长率 (%)',
        nameLocation: 'middle',
        nameGap: 30,
        nameTextStyle: {
          color: '#ddd',
          fontSize: 12
        },
        axisLabel: {
          color: '#ddd',
          formatter: '{value}%'
        },
        splitLine: {
          lineStyle: { color: '#334155', type: 'dashed' }
        },
        axisLine: {
          lineStyle: { color: '#334155' }
        }
      },
      yAxis: {
        type: 'value',
        name: '人气增长率 (%)',
        nameTextStyle: {
          color: '#ddd',
          fontSize: 12
        },
        axisLabel: {
          color: '#ddd',
          formatter: '{value}%'
        },
        splitLine: {
          lineStyle: { color: '#334155', type: 'dashed' }
        },
        axisLine: {
          lineStyle: { color: '#334155' }
        }
      },
      series: seriesData
    };

    chart.setOption(option);
  } catch (error) {
    console.error("Failed to fetch new book monthly growth data", error);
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
