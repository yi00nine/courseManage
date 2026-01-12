<template>
  <div class="record-page">
    <van-nav-bar
      title="统计"
      left-text="返回"
      left-arrow
      @click-left="$router.go(-1)"
    >
    </van-nav-bar>
    <MonthAnalyse></MonthAnalyse>
    <StudentAnalyse></StudentAnalyse>
  </div>
</template>

<script setup>
import MonthAnalyse from "./components/MonthAnalyse.vue";
import StudentAnalyse from "./components/StudentAnalyse.vue";
</script>

<style scoped></style>
