<template>
  <div class="login-page">
    <!-- 核心登录表单 -->
    <van-form @submit="handleLogin">
      <!-- 用户名输入框 -->
      <van-field
        v-model="form.username"
        name="username"
        label="用户名"
        placeholder="请输入用户名"
        :rules="[{ required: true, message: '请输入用户名' }]"
        clearable
      />

      <!-- 密码输入框 -->
      <van-field
        v-model="form.password"
        name="password"
        label="密码"
        placeholder="请输入密码"
        type="password"
        :rules="[{ required: true, message: '请输入密码' }]"
        clearable
        show-eye
      />

      <!-- 登录按钮 -->
      <van-button
        type="primary"
        block
        native-type="submit"
        :loading="isLoading"
        :disabled="isLoading"
        style="margin-top: 20px"
      >
        登录
      </van-button>
    </van-form>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { showToast, showFailToast } from 'vant'
import { authApi } from '@/service/auth.js'
import { useRouter } from 'vue-router'
// 表单数据（仅用户名+密码）
const form = ref({
  username: '',
  password: ''
})
const router = useRouter()
// 登录加载状态
const isLoading = ref(false)

// 登录提交逻辑
const handleLogin = async () => {
  try {
    isLoading.value = true
    const response = await authApi.login(form.value)
    showToast('登录成功')
    // 存储token到本地存储  
    console.log('登录响应：', response)
    localStorage.setItem('token', response.data)
    // 跳转到首页
    router.push('/Home')
  } catch (error) {
    showFailToast('登录失败，请检查账号密码')
    console.error('登录错误：', error)
  } finally {
    isLoading.value = false
  }
}
</script>

<style scoped>
.login-page {
  padding: 30px 16px;
  background-color: #f8f8f8;
  min-height: 100vh;
}
</style>