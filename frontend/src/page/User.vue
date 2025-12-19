<template>
  <div class="student-management">
    <!-- 顶部导航栏 -->
    <van-nav-bar
      title="学生管理"
      left-text="返回"
      left-arrow
      @click-left="$router.go(-1)"
    >
      <template #right>
        <van-icon name="plus" @click="showAddDialog = true" />
      </template>
    </van-nav-bar>

    <!-- 搜索框 -->
    <van-search
      v-model="searchQuery"
      placeholder="搜索学生姓名或电话"
      @search="onSearch"
      @clear="onClear"
    />

    <!-- 学生列表 -->
    <van-list
      v-model:loading="loading"
      :finished="finished"
      finished-text="没有更多了"
      @load="onLoad"
    >
      <van-cell-group>
        <van-cell
          v-for="student in filteredStudents"
          :key="student.id"
          :title="student.name"
          :label="`状态: ${getStatusText(student.status)} | 剩余余额: ${student.remaining_balance} 元`"
          is-link
          @click="editStudent(student)"
        >
          <template #right-icon>
            <van-icon name="delete" color="#ee0a24" @click.stop="deleteStudentConfirm(student)" />
          </template>
        </van-cell>
      </van-cell-group>
    </van-list>

    <!-- 添加/编辑学生弹窗 -->
    <van-popup
      v-model:show="showAddDialog"
      position="bottom"
      :style="{ height: '80%' }"
    >
      <div class="popup-content">
        <van-nav-bar title="添加学生" />
        <van-form @submit="onSubmit">
          <van-field
            v-model="form.name"
            name="name"
            label="姓名"
            placeholder="请输入学生姓名"
            :rules="[{ required: true, message: '请填写学生姓名' }]"
          />
          
          <van-field
            v-model="form.price_per_hour"
            name="price_per_hour"
            label="课时价格(元)"
            placeholder="请输入每课时价格"
            type="number"
            :rules="[{ pattern: /^\d+(\.\d{1,2})?$/, message: '请输入有效的价格' }]"
          />
          <van-radio-group v-model="form.status" direction="horizontal">
            <van-radio name="active">在读</van-radio>
            <van-radio name="inactive">暂停</van-radio>
            <van-radio name="completed">已毕业</van-radio>
            <van-radio name="trial">试听</van-radio>
          </van-radio-group>
          <div class="form-actions">
            <van-button round block type="primary" native-type="submit" :loading="submitting">
              确定
            </van-button>
            <van-button round block @click="showAddDialog = false">
              取消
            </van-button>
          </div>
        </van-form>
      </div>
    </van-popup>

    <!-- 删除确认弹窗 -->
    <van-dialog
      v-model:show="showDeleteDialog"
      title="确认删除"
      show-cancel-button
      @confirm="confirmDelete"
    >
      <p>确定要删除学生 "{{ currentStudent?.name }}" 吗？</p>
      <p class="warning-text">删除后无法恢复！</p>
    </van-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { showToast, showSuccessToast, showFailToast } from 'vant'
import { studentAPI } from '@/service/student'

// 响应式数据
const students = ref([])
const loading = ref(false)
const finished = ref(false)
const searchQuery = ref('')
const showAddDialog = ref(false)
const showDeleteDialog = ref(false)
const submitting = ref(false)
const currentStudent = ref(null)
const isEdit = ref(false)

// 表单数据
const form = ref({
  name: '',
  phone: '',
  price_per_hour: '',
  status: 'active'
})

// 计算属性
const filteredStudents = computed(() => {
  if (!searchQuery.value) return students.value
  return students.value.filter(student =>
    student.name.includes(searchQuery.value) ||
    (student.phone && student.phone.includes(searchQuery.value))
  )
})

// 状态文本映射
const getStatusText = (status) => {
  const statusMap = {
    active: '在读',
    inactive: '暂停',
    completed: '已毕业',
    trial: '试听'
  }
  return statusMap[status] || status
}

// 加载学生列表
const loadStudents = async () => {
  try {
    loading.value = true
    const response = await studentAPI.getStudents()
    students.value = response.data
  } catch (error) {
    showFailToast('加载学生列表失败')
    console.error('Load students error:', error)
  } finally {
    loading.value = false
  }
}

// 搜索
const onSearch = () => {
  // 搜索逻辑已在计算属性中处理
}

// 清除搜索
const onClear = () => {
  searchQuery.value = ''
}

// 加载更多（用于分页）
const onLoad = () => {
  // 这里可以实现分页加载
  finished.value = true
}

// 编辑学生
const editStudent = (student) => {
  currentStudent.value = student
  isEdit.value = true
  form.value = {
    name: student.name,
    phone: student.phone || '',
    price_per_hour: student.price_per_hour ? student.price_per_hour.toString() : '',
    status: student.status
  }
  showAddDialog.value = true
}

// 删除学生确认
const deleteStudentConfirm = (student) => {
  currentStudent.value = student
  showDeleteDialog.value = true
}

// 确认删除
const confirmDelete = async () => {
  try {
    await studentAPI.deleteStudent(currentStudent.value.id)
    showSuccessToast('删除成功')
    loadStudents() // 重新加载列表
    showDeleteDialog.value = false
  } catch (error) {
    showFailToast('删除失败')
    console.error('Delete student error:', error)
  }
}

// 提交表单
const onSubmit = async () => {
  try {
    submitting.value = true
    const submitData = {
      name: form.value.name,
      phone: form.value.phone || null,
      price_per_hour: form.value.price_per_hour ? parseFloat(form.value.price_per_hour) : null,
      status: form.value.status
    }

    if (isEdit.value) {
      await studentAPI.updateStudent(currentStudent.value.id, submitData)
      showSuccessToast('修改成功')
    } else {
      await studentAPI.createStudent(submitData)
      showSuccessToast('添加成功')
    }

    showAddDialog.value = false
    resetForm()
    loadStudents() // 重新加载列表
  } catch (error) {
    showFailToast(isEdit.value ? '修改失败' : '添加失败')
    console.error('Submit error:', error)
  } finally {
    submitting.value = false
  }
}

// 重置表单
const resetForm = () => {
  form.value = {
    name: '',
    phone: '',
    price_per_hour: '',
    status: 'active'
  }
  currentStudent.value = null
  isEdit.value = false
}

// 组件挂载时加载数据
onMounted(() => {
  loadStudents()
})
</script>

<style scoped>
.student-management {
  min-height: 100vh;
  background-color: #f7f8fa;
}

.popup-content {
  padding: 16px;
  height: 100%;
  display: flex;
  flex-direction: column;
}

.form-actions {
  margin-top: 20px;
  display: flex;
  gap: 12px;
}

.warning-text {
  color: #ee0a24;
  font-size: 14px;
  margin: 8px 0;
}
</style>
