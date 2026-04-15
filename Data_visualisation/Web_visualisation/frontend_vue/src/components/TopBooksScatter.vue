<template>
  <div ref="chartRef" class="chart-container"></div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue';
import * as echarts from 'echarts';
import api from '../api';

const chartRef = ref(null);
let chart = null;

const getColorByRiskAndGender = (riskLevel, genderType) => {
  if (riskLevel === '高危' || riskLevel === '高风险') {
    return '#ef4444';
  }
  if (riskLevel === '中风险') {
    return '#f97316';
  }
  if (riskLevel === '低风险') {
    return '#22c55e';
  }
  if (genderType === '男频' || genderType === 'male' || genderType === '男生') {
    return '#3b82f6';
  }
  if (genderType === '女频' || genderType === 'female' || genderType === '女生') {
    return '#ec4899';
  }
  return '#38bdf8';
};

const initChart = async () => {
  if (!chartRef.value) return;

  chart = echarts.init(chartRef.value);

  try {
    const data = await api.get('/platform/heat-score-scatter', {
      params: { limit: 1000 }
    });

    if (!data || data.length === 0) {
      chart.clear();
      chart.setOption({
        title: {
          text: '暂无数据',
          left: 'center',
          top: 'middle',
          textStyle: { color: '#6b7280', fontSize: 16 }
        }
      });
      return;
    }

    const processed = data
      .filter(d => d.heat && d.score !== null && d.score !== undefined)
      .map(item => {
        const heat = Number(item.heat) || 0;
        const score = Number(item.score) || 0;
        const readCount = Number(item.read_count) || 0;
        const riskLevel = item.risk_level || '';
        const genderType = item.gender_type || '';

        const size = Math.min(40, Math.max(8, Math.sqrt(readCount) * 0.5 + 6));
        const color = getColorByRiskAndGender(riskLevel, genderType);

        return {
          value: [heat, score],
          symbolSize: size,
          itemStyle: { color },
          title: item.title || '',
          author: item.author || '',
          heat,
          score,
          readCount,
          genderType,
          riskLevel
        };
      });

    if (processed.length === 0) {
      chart.clear();
      chart.setOption({
        title: {
          text: '暂无有效数据',
          left: 'center',
          top: 'middle',
          textStyle: { color: '#6b7280', fontSize: 16 }
        }
      });
      return;
    }

    const maxHeat = Math.max(...processed.map(d => d.heat));
    const avgHeat = processed.reduce((sum, d) => sum + d.heat, 0) / processed.length;
    const avgScore = processed.reduce((sum, d) => sum + d.score, 0) / processed.length;

    const option = {
      backgroundColor: 'transparent',
      tooltip: {
        trigger: 'item',
        formatter: params => {
          const d = params.data;
          const risk = d.riskLevel || '正常';
          const gender = d.genderType || '未知';
          return [
            `书名：${d.title}`,
            d.author ? `作者：${d.author}` : '',
            `热度：${d.heat.toLocaleString()}`,
            `评分：${d.score.toFixed(1)}`,
            `阅读量：${d.readCount.toLocaleString()}`,
            `性别向：${gender}`,
            `风险等级：${risk}`
          ]
            .filter(Boolean)
            .join('<br/>');
        }
      },
      grid: {
        top: '15%',
        left: '10%',
        right: '10%',
        bottom: '12%',
        containLabel: true
      },
      xAxis: {
        type: 'value',
        name: '热度',
        nameTextStyle: { color: '#e5e7eb' },
        axisLabel: {
          color: '#e5e7eb',
          formatter: value => {
            if (value >= 10000) return (value / 10000).toFixed(1) + '万';
            if (value >= 1000) return (value / 1000).toFixed(1) + 'k';
            return value;
          }
        },
        splitLine: { lineStyle: { color: '#374151', type: 'dashed' } },
        max: maxHeat * 1.1
      },
      yAxis: {
        type: 'value',
        name: '评分',
        nameTextStyle: { color: '#e5e7eb' },
        axisLabel: { color: '#e5e7eb' },
        splitLine: { lineStyle: { color: '#374151', type: 'dashed' } },
        min: 0,
        max: 10
      },
      series: [
        {
          type: 'scatter',
          data: processed,
          emphasis: {
            focus: 'series',
            scale: true
          },
          markLine: {
            silent: true,
            lineStyle: {
              type: 'dashed',
              color: '#9ca3af'
            },
            data: [{ xAxis: avgHeat }, { yAxis: avgScore }]
          }
        }
      ]
    };

    chart.setOption(option);
  } catch (error) {
    console.error('Failed to fetch heat-score scatter data', error);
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
