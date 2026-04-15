<template>
  <div ref="chartRef" class="chart-container"></div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue';
import * as echarts from 'echarts';
import api from '../api';

const chartRef = ref(null);
let chart = null;

const loadAllBooks = async () => {
  try {
    const data = await api.get('/platform/new-book-trend');

    // 过滤掉没有数据的书籍
    const booksWithData = data.filter(b => b.trend && b.trend.length > 0);

    if (booksWithData.length === 0) {
      console.warn("No new books data available");
      const option = {
        backgroundColor: "transparent",
        title: {
          text: '暂无新书数据',
          left: 'center',
          top: 'center',
          textStyle: { color: '#666', fontSize: 14 }
        }
      };
      chart.setOption(option, true);
      return;
    }

    // 按发布月份分组数据
    const monthsData = {};

    booksWithData.forEach(book => {
      book.trend.forEach(point => {
        const month = point.months;
        if (!monthsData[month]) {
          monthsData[month] = [];
        }
        monthsData[month].push(point.heat);
      });
    });

    // 排序月份
    const sortedMonths = Object.keys(monthsData).map(Number).sort((a, b) => a - b);

    // 准备箱线图数据
    const boxData = sortedMonths.map(month => {
      const values = monthsData[month].sort((a, b) => a - b);
      const len = values.length;

      // 计算五数概括: 最小值、Q1、中位数、Q3、最大值
      const min = values[0];
      const max = values[len - 1];
      const q1 = values[Math.floor(len * 0.25)];
      const median = values[Math.floor(len * 0.5)];
      const q3 = values[Math.floor(len * 0.75)];

      return [min, q1, median, q3, max];
    });

    // 计算异常值
    const outliers = [];
    sortedMonths.forEach((month, monthIndex) => {
      const values = monthsData[month].sort((a, b) => a - b);
      const len = values.length;
      const q1 = values[Math.floor(len * 0.25)];
      const q3 = values[Math.floor(len * 0.75)];
      const iqr = q3 - q1;
      const lowerBound = q1 - 1.5 * iqr;
      const upperBound = q3 + 1.5 * iqr;

      values.forEach(value => {
        if (value < lowerBound || value > upperBound) {
          outliers.push([monthIndex, value]);
        }
      });
    });

    const xAxisLabels = sortedMonths.map(m => m === 0 ? '首月' : `第${m}月`);

    const option = {
      backgroundColor: "transparent",
      tooltip: {
        trigger: 'item',
        backgroundColor: 'rgba(0,0,0,0.9)',
        borderColor: '#333',
        textStyle: { color: '#fff' },
        formatter: (params) => {
          if (params.componentSubType === 'boxplot') {
            const data = params.data;
            const month = sortedMonths[params.dataIndex];
            const monthText = month === 0 ? '发布首月' : `发布后第 ${month} 个月`;
            return `
              <b>${monthText}</b><br/>
              最大值: ${data[5]}<br/>
              上四分位 (Q3): ${data[4]}<br/>
              中位数: ${data[3]}<br/>
              下四分位 (Q1): ${data[2]}<br/>
              最小值: ${data[1]}<br/>
              书籍数: ${monthsData[sortedMonths[params.dataIndex]].length}
            `;
          } else {
            return `异常值: ${params.data[1]}`;
          }
        }
      },
      grid: {
        top: '10%',
        left: '8%',
        right: '5%',
        bottom: '15%',
        containLabel: true
      },
      xAxis: {
        type: 'category',
        data: xAxisLabels,
        boundaryGap: true,
        nameGap: 30,
        splitArea: {
          show: false
        },
        axisLabel: {
          color: '#ddd',
          fontSize: 11,
          rotate: 0
        },
        splitLine: {
          show: false
        },
        axisLine: {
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
        splitArea: {
          show: true,
          areaStyle: {
            color: ['rgba(250,250,250,0.05)', 'rgba(200,200,200,0.02)']
          }
        },
        axisLabel: {
          color: '#ddd'
        },
        splitLine: {
          lineStyle: { color: '#334155', type: 'dashed' }
        }
      },
      series: [
        {
          name: '热度分布',
          type: 'boxplot',
          data: boxData,
          itemStyle: {
            color: '#3b82f6',
            borderColor: '#60a5fa'
          },
          emphasis: {
            itemStyle: {
              color: '#2563eb',
              borderColor: '#3b82f6',
              borderWidth: 2,
              shadowBlur: 5,
              shadowColor: 'rgba(59, 130, 246, 0.5)'
            }
          }
        },
        {
          name: '异常值',
          type: 'scatter',
          data: outliers,
          itemStyle: {
            color: '#ef4444'
          },
          symbolSize: 6
        }
      ]
    };

    chart.setOption(option, true);
  } catch (error) {
    console.error("Failed to fetch new book trend data", error);
  }
};

const initChart = () => {
  if (!chartRef.value) return;
  chart = echarts.init(chartRef.value);
  loadAllBooks();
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
