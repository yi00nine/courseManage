<template>
  <div class="record-page">
    <!-- 折线图容器 -->
    <div class="chart-container">
      <div ref="chartRef" class="echarts-box"></div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch } from "vue";
// 按需引入 ECharts 核心模块（减小体积）
import * as echarts from 'echarts/core';
import { LineChart } from 'echarts/charts';
import {
  TitleComponent,
  TooltipComponent,
  GridComponent,
  DataZoomComponent
} from 'echarts/components';
import { CanvasRenderer } from 'echarts/renderers';

import { recordAPI } from "@/service/record";

// 注册 ECharts 模块
echarts.use([
  LineChart,
  TitleComponent,
  TooltipComponent,
  GridComponent,
  DataZoomComponent,
  CanvasRenderer // 移动端优先用 Canvas 渲染，性能更好
]);

// 响应式数据
const monthData = ref({});
const chartRef = ref(null);
let myChart = null;

// 获取月度统计数据
const fetchMonthlyStats = async () => {
  try {
    const response = await recordAPI.getMonthlyStats();
    console.log("每月统计数据:", response.data);
    monthData.value = response.data;
  } catch (error) {
    console.error("获取每月统计数据失败:", error);
  }
};

// 格式化图表数据（适配 "2024-04": "2320.00" 格式）
const formatChartData = () => {
  // 处理空数据
  if (Object.keys(monthData.value).length === 0) {
    return {
      xAxisData: [],
      seriesData: []
    };
  }

  // 1. 排序月份（按年-月升序，保证 x 轴顺序正确）
  const sortedMonthKeys = Object.keys(monthData.value).sort((a, b) => {
    // 把 "2024-04" 转为时间戳进行排序
    return new Date(a).getTime() - new Date(b).getTime();
  });

  // 2. 组装 x 轴（格式：2024-04 → 2024年4月）和 y 轴（金额转数字）
  const xAxisData = sortedMonthKeys.map(monthKey => {
    const [year, month] = monthKey.split('-');
    return `${year}年${parseInt(month)}月`; // 去掉月份前的0，如 04 → 4
  });
  const seriesData = sortedMonthKeys.map(monthKey => {
    // 把字符串金额转为数字（如 "2320.00" → 2320）
    return parseFloat(monthData.value[monthKey] || 0);
  });

  return { xAxisData, seriesData };
};

// 初始化折线图
const initChart = () => {
  if (!chartRef.value || Object.keys(monthData.value).length === 0) return;

  // 销毁已有实例，避免重复渲染
  if (myChart) {
    myChart.dispose();
  }

  // 创建 ECharts 实例
  myChart = echarts.init(chartRef.value);
  
  // 格式化数据
  const { xAxisData, seriesData } = formatChartData();

  // 图表配置（适配移动端）
  const option = {
    // 标题
    title: {
      text: '月度金额统计',
      left: 'center',
      textStyle: {
        fontSize: 16,
        fontWeight: 500
      }
    },
    // 网格（调整边距，适配移动端）
    grid: {
      left: '8%',
      right: '8%',
      top: '20%',
      bottom: '15%'
    },
    // 提示框（跟随手指，适配移动端触控）
    tooltip: {
      trigger: 'axis',
      position: 'top',
      followPointer: true,
      textStyle: {
        fontSize: 12
      },
      formatter: (params) => {
        const param = params[0];
        return `${param.marker} ${param.axisValue}：¥${param.value.toFixed(2)}`;
      }
    },
    // 移动端缩放/滑动（数据多的时候可交互）
    dataZoom: [
      {
        type: 'inside', // 内部缩放（手指捏合）
        xAxisIndex: 0,
        zoomLock: false // 允许缩放
      },
      {
        type: 'slider', // 底部滑动条（可选）
        xAxisIndex: 0,
        show: xAxisData.length > 6, // 数据超过6个才显示
        bottom: '0%'
      }
    ],
    // x 轴（年月）
    xAxis: {
      type: 'category',
      data: xAxisData,
      axisLabel: {
        fontSize: 12,
        color: '#666',
        // 若x轴文字过多，可倾斜显示
        rotate: xAxisData.length > 8 ? 30 : 0
      },
      axisLine: {
        lineStyle: {
          color: '#e5e5e5'
        }
      },
      splitLine: {
        show: false // 隐藏x轴网格线
      }
    },
    // y 轴（金额）
    yAxis: {
      type: 'value',
      name: '金额（元）',
      nameTextStyle: {
        fontSize: 12,
        color: '#666'
      },
      axisLabel: {
        fontSize: 12,
        color: '#666',
        formatter: (value) => `¥${value.toFixed(2)}` // 金额格式化
      },
      axisLine: {
        lineStyle: {
          color: '#e5e5e5'
        }
      },
      splitLine: {
        lineStyle: {
          color: '#f5f5f5'
        }
      }
    },
    // 折线系列
    series: [
      {
        name: '月度金额',
        type: 'line',
        data: seriesData,
        smooth: true, // 平滑折线
        symbol: 'circle', // 数据点样式
        symbolSize: 6, // 数据点大小
        lineStyle: {
          width: 2,
          color: '#409eff' // 折线颜色
        },
        itemStyle: {
          color: '#409eff' // 数据点颜色
        },
        areaStyle: { // 渐变面积（增强视觉效果）
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: 'rgba(64, 158, 255, 0.3)' },
            { offset: 1, color: 'rgba(64, 158, 255, 0.0)' }
          ])
        },
        // 数据点高亮样式
        emphasis: {
          symbolSize: 8,
          itemStyle: {
            color: '#1989fa'
          }
        }
      }
    ],
    // 关闭冗余动画（移动端更流畅）
    animation: false
  };

  // 设置图表配置
  myChart.setOption(option);
};

// 监听数据变化，重新渲染图表
watch(monthData, () => {
  initChart();
}, { deep: true });

// 监听窗口大小变化，适配屏幕旋转
const resizeChart = () => {
  if (myChart) {
    myChart.resize();
  }
};

// 生命周期：挂载后初始化
onMounted(() => {
  fetchMonthlyStats();
  window.addEventListener('resize', resizeChart);
});

// 生命周期：卸载前销毁图表（避免内存泄漏）
onUnmounted(() => {
  window.removeEventListener('resize', resizeChart);
  if (myChart) {
    myChart.dispose();
    myChart = null;
  }
});
</script>

<style scoped>
.record-page {
  min-height: 40vh;
  background-color: #f7f8fa;
  padding: 16px;
  box-sizing: border-box;
}

.chart-container {
  width: 100%;
  height: 400px; /* 图表高度，适配移动端 */
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
  padding: 16px 0;
}

.echarts-box {
  width: 100%;
  height: 100%;
}

/* 适配小屏手机 */
@media screen and (max-width: 375px) {
  .chart-container {
    height: 300px;
  }
}

/* 适配x轴文字过多的情况 */
:deep(.echarts-xaxis-label) {
  white-space: nowrap;
}
</style>