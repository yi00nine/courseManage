<template>
  <div class="student-amount-page">
    <!-- 柱状图容器 -->
    <div class="chart-container">
      <div ref="chartRef" class="echarts-box"></div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch } from "vue";
// 按需引入 ECharts 核心模块（减小体积）
import * as echarts from 'echarts/core';
import { BarChart } from 'echarts/charts';
import {
  TitleComponent,
  TooltipComponent,
  GridComponent,
  DataZoomComponent
} from 'echarts/components';
import { CanvasRenderer } from 'echarts/renderers';

// 替换为你的实际接口导入路径
import { recordAPI } from "@/service/record";

// 注册 ECharts 模块
echarts.use([
  BarChart,
  TitleComponent,
  TooltipComponent,
  GridComponent,
  DataZoomComponent,
  CanvasRenderer // 移动端优先 Canvas 渲染
]);

// 响应式数据
const studentAmountData = ref({}); // 格式：{学生a: 1000, 学生b: 500...}
const chartRef = ref(null);
let myChart = null;

// 获取学生金额数据
const fetchStudentAmounts = async () => {
  try {
    const response = await recordAPI.getStudentStats(); 
    console.log("学生金额数据:", response.data);
    studentAmountData.value = response.data;
  } catch (error) {
    console.error("获取学生金额数据失败:", error);
  }
};

/**
 * 格式化并排序数据：金额从高到低
 * @returns {Object} 包含排序后的 x轴（学生名）和 y轴（金额）
 */
const formatAndSortData = () => {
  // 处理空数据
  if (Object.keys(studentAmountData.value).length === 0) {
    return {
      xAxisData: [],
      seriesData: []
    };
  }

  // 1. 将对象转为数组：[[学生名, 金额], ...]
  const dataArr = Object.entries(studentAmountData.value)
    // 2. 金额转为数字（兼容字符串格式）
    .map(([name, amount]) => [name, Number(amount) || 0])
    // 3. 按金额从高到低排序
    .sort((a, b) => b[1] - a[1]);

  // 4. 拆分 x轴（学生名）和 y轴（金额）
  const xAxisData = dataArr.map(item => item[0]);
  const seriesData = dataArr.map(item => item[1]);

  return { xAxisData, seriesData };
};

// 初始化柱状图
const initBarChart = () => {
  if (!chartRef.value || Object.keys(studentAmountData.value).length === 0) return;

  // 销毁已有实例，避免重复渲染
  if (myChart) {
    myChart.dispose();
  }

  // 创建 ECharts 实例
  myChart = echarts.init(chartRef.value);
  
  // 格式化并排序数据
  const { xAxisData, seriesData } = formatAndSortData();

  // 柱状图配置（适配移动端）
  const option = {
    // 标题
    title: {
      text: '学生金额统计',
      left: 'center',
      textStyle: {
        fontSize: 16,
        fontWeight: 500,
        color: '#333'
      }
    },
    // 网格（调整边距，适配移动端）
    grid: {
      left: '10%',   // 左间距（防止学生名显示不全）
      right: '8%',
      top: '20%',
      bottom: xAxisData.length > 8 ? '20%' : '15%' // 学生名多则加大底部间距
    },
    // 提示框（跟随手指，金额格式化）
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' }, // 阴影指示器
      textStyle: { fontSize: 12 },
      formatter: (params) => {
        if (!Array.isArray(params) || params.length === 0) return '';
        const { name, value } = params[0];
        return `${name}：¥${Number(value).toFixed(2)}`;
      }
    },
    // 移动端横向滑动（学生名过多时）
    dataZoom: [
      {
        type: 'inside', // 内部滑动（手指拖拽）
        xAxisIndex: 0,
        zoomLock: true // 禁止缩放，仅允许滑动
      },
      {
        type: 'slider', // 底部滑动条
        xAxisIndex: 0,
        show: xAxisData.length > 6, // 超过6个学生才显示
        bottom: '0%'
      }
    ],
    // x轴（学生名，已按金额排序）
    xAxis: {
      type: 'category',
      data: xAxisData,
      axisLabel: {
        fontSize: 11,
        color: '#666',
        rotate: xAxisData.length > 8 ? 45 : 0, // 学生名多则倾斜显示
        interval: 0 // 强制显示所有标签（不省略）
      },
      axisLine: { lineStyle: { color: '#e5e5e5' } },
      axisTick: { show: false } // 隐藏刻度线
    },
    // y轴（金额）
    yAxis: {
      type: 'value',
      name: '金额（元）',
      nameTextStyle: { fontSize: 12, color: '#666' },
      axisLabel: {
        fontSize: 11,
        color: '#666',
        formatter: (value) => `¥${value.toFixed(0)}` // 金额取整显示
      },
      axisLine: { lineStyle: { color: '#e5e5e5' } },
      splitLine: { lineStyle: { color: '#f5f5f5' } }
    },
    // 柱状图系列（渐变颜色 + 圆角）
    series: [
      {
        name: '总金额',
        type: 'bar',
        data: seriesData,
        barWidth: '60%', // 柱子宽度（占类目宽度的比例）
        itemStyle: {
          // 渐变背景色
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#409eff' },
            { offset: 1, color: '#66b1ff' }
          ]),
          borderRadius: [4, 4, 0, 0], // 柱子顶部圆角
          barBorderColor: '#409eff',
          barBorderWidth: 0.5
        },
        // 柱子上显示金额数值
        label: {
          show: true,
          position: 'top', // 数值显示在柱子顶部
          fontSize: 11,
          color: '#333',
          formatter: (params) => `¥${params.value.toFixed(2)}`
        },
        // 高亮样式（hover 时）
        emphasis: {
          itemStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: '#1989fa' },
              { offset: 1, color: '#409eff' }
            ])
          }
        }
      }
    ],
    animation: false // 关闭动画，移动端更流畅
  };

  myChart.setOption(option);
};

// 监听数据变化，重新渲染图表
watch(studentAmountData, () => {
  initBarChart();
}, { deep: true });

// 监听窗口大小变化，适配屏幕旋转
const resizeChart = () => {
  if (myChart) myChart.resize();
};

// 生命周期
onMounted(() => {
  fetchStudentAmounts();
  window.addEventListener('resize', resizeChart);
});

onUnmounted(() => {
  window.removeEventListener('resize', resizeChart);
  if (myChart) {
    myChart.dispose();
    myChart = null;
  }
});
</script>

<style scoped>
.student-amount-page {
  min-height: 40vh;
  background-color: #f7f8fa;
  padding: 16px;
  box-sizing: border-box;
}

.chart-container {
  width: 100%;
  height: 450px; /* 适配移动端的高度 */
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
    height: 350px;
  }
}

/* 适配学生名过多的情况 */
:deep(.echarts-xaxis-label) {
  white-space: nowrap;
}
</style>