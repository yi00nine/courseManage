<template>
  <div class="home-page">
    <van-nav-bar title="学生管理系统" />

    <van-grid :column-num="2" :border="true">
      <van-grid-item icon="user-o" text="学生管理" to="/User" />
      <van-grid-item icon="cash-on-deliver" text="充值记录" to="/Recharge" />
      <van-grid-item icon="edit" text="上课记录" to="/Record" />
      <van-grid-item
        icon="photo-o"
        text="统计分析"
        to="/Analyse"
      />
    </van-grid>
  </div>
</template>

<script setup>
import { Grid, GridItem, NavBar } from "vant";


</script>

<style scoped>
.home-page {
  min-height: 100vh;
  background-color: #f7f8fa;
}

.van-grid {
  padding: 16px;
}
</style>
