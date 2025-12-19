<template>
  <div class="record-page">
    <van-nav-bar
      title="上课记录管理"
      left-text="返回"
      left-arrow
      @click-left="$router.go(-1)"
    />

    <van-cell-group>
      <van-cell title="创建上课记录" is-link @click="openCreateDialog" />
    </van-cell-group>

    <!-- 筛选区域 -->
    <van-cell-group title="筛选条件">
      <van-field
        v-model="filters.start_date"
        label="开始日期"
        type="date"
        placeholder="选择开始日期"
      />
      <van-field
        v-model="filters.end_date"
        label="结束日期"
        type="date"
        placeholder="选择结束日期"
      />
      <van-field
        v-model="filters.status"
        label="状态"
        readonly
        right-icon="arrow-down"
        @click="showStatusFilterPicker = true"
        placeholder="选择状态"
      />
      <van-button
        type="primary"
        block
        @click="applyFilters"
        style="margin: 16px;"
      >
        应用筛选
      </van-button>
      <van-button
        type="default"
        block
        @click="clearFilters"
        style="margin: 0 16px 16px;"
      >
        清除筛选
      </van-button>
    </van-cell-group>

    <van-cell-group title="上课记录列表">
      <van-cell
        v-for="record in classRecords"
        :key="record.id"
        :title="`${getStudentName(record.student_id)}`"
        :label="`日期: ${formatDate(record.class_date)} | 时间: ${record.class_start}-${record.class_end} | 课时: ${record.hours} | 状态: ${getStatusText(record.status)}`"
        :value="`金额: ${record.total_amount} 元`"
        is-link
        @click="openEditDialog(record)"
      >
        <template #right-icon>
          <van-button
            size="small"
            type="danger"
            plain
            @click.stop="confirmDelete(record.id)"
          >
            删除
          </van-button>
        </template>
      </van-cell>
      <van-cell v-if="classRecords.length === 0" title="暂无上课记录" />
    </van-cell-group>

    <!-- 创建/编辑上课记录弹窗 -->
    <van-popup
      v-model:show="showDialog"
      position="bottom"
      :style="{ height: '90%' }"
    >
      <div class="popup-header">
        <van-nav-bar
          :title="isEditing ? '编辑上课记录' : '创建上课记录'"
          left-text="取消"
          right-text="确定"
          readonly
          @click-left="closeDialog"
          @click-right="submitRecord"
        />
      </div>

      <div class="popup-content">
        <van-form>
          <van-field
            v-model="selectedStudentText"
            label="选择学生"
            placeholder="请选择学生"
            right-icon="arrow-down"
            @click="showStudentPicker = true"
            :rules="[{ required: true, message: '请选择学生' }]"
          />

        

          <van-field
            v-model="form.class_date"
            name="class_date"
            label="上课日期"
            type="date"
            placeholder="请选择上课日期"
            :rules="[{ required: true, message: '请选择上课日期' }]"
          />

          <van-field
            v-model="form.class_start"
            name="class_start"
            label="开始时间"
            type="time"
            placeholder="请选择开始时间"
            :rules="[{ required: true, message: '请选择开始时间' }]"
          />

          <van-field
            v-model="form.class_end"
            name="class_end"
            label="结束时间"
            type="time"
            placeholder="请选择结束时间"
            :rules="[{ required: true, message: '请选择结束时间' }]"
          />

          <van-field
            v-model="form.hours"
            name="hours"
            label="课时数"
            type="number"
            step="0.5"
            placeholder="请输入课时数"
            :rules="[{ required: true, message: '请输入课时数' }]"
          />

          <van-field
            v-model="form.final_price_per_hour"
            name="final_price_per_hour"
            label="实际单价(元/课时)"
            type="number"
            step="0.01"
            placeholder="请输入实际单价"
            :rules="[{ required: true, message: '请输入单价' }]"
          />

          <van-field
            v-model="form.status"
            name="status"
            label="状态"
            readonly
            right-icon="arrow-down"
            @click="showStatusPicker = true"
            :rules="[{ required: true, message: '请选择状态' }]"
          />

          <van-field
            v-model="form.remark"
            name="remark"
            label="备注"
            type="textarea"
            placeholder="请输入备注（可选）"
            rows="3"
          />
        </van-form>
      </div>

      <div class="popup-footer">
        <van-button
          round
          block
          type="info"
          :loading="submitting"
          @click="submitRecord"
        >
          {{ isEditing ? '更新上课记录' : '创建上课记录' }}
        </van-button>
      </div>
    </van-popup>

    <!-- 学生选择弹窗 -->
    <van-popup
      v-model:show="showStudentPicker"
      position="bottom"
      :style="{ height: '70%' }"
    >
      <div class="student-picker-header">
        <van-nav-bar
          title="选择学生"
          left-text="取消"
          right-text="确定"
          @click-left="showStudentPicker = false"
          @click-right="confirmStudentSelection"
        />
        <van-search
          v-model="studentSearchKeyword"
          placeholder="搜索学生姓名或电话"
          @search="onStudentSearch"
          @clear="onStudentSearch"
        />
      </div>

      <van-radio-group v-model="selectedStudentId">
        <van-cell-group>
          <van-cell
            v-for="student in filteredStudents"
            :key="student.id"
            clickable
            @click='handleChangeStudent(student)'
          >
            <template #title>
              <span class="student-name">{{ student.name }}</span>
              <van-tag type="primary" size="small" class="student-id-tag">ID: {{ student.id }}</van-tag>
            </template>
            <template #label>
              <span class="student-info">
                状态: {{ getStudentStatusText(student.status) }}
                <span v-if="student.phone">| 电话: {{ student.phone }}</span>
              </span>
            </template>
            <template #right-icon>
              <van-radio :name="student.id" />
            </template>
          </van-cell>
          <van-cell v-if="filteredStudents.length === 0" title="暂无匹配的学生" />
        </van-cell-group>
      </van-radio-group>
    </van-popup>

    
    <!-- 状态选择弹窗 -->
    <van-popup
      v-model:show="showStatusPicker"
      position="bottom"
      :style="{ height: '50%' }"
    >
      <div class="status-picker-header">
        <van-nav-bar
          title="选择状态"
          left-text="取消"
          right-text="确定"
          @click-left="showStatusPicker = false"
          @click-right="confirmStatusSelection"
        />
      </div>

      <van-radio-group v-model="selectedStatus">
        <van-cell-group>
          <van-cell
            v-for="status in statusOptions"
            :key="status.value"
            clickable
            @click="selectedStatus = status.value"
          >
            <template #title>
              <span>{{ status.label }}</span>
            </template>
            <template #right-icon>
              <van-radio :name="status.value" />
            </template>
          </van-cell>
        </van-cell-group>
      </van-radio-group>
    </van-popup>

    <!-- 状态筛选弹窗 -->
    <van-popup
      v-model:show="showStatusFilterPicker"
      position="bottom"
      :style="{ height: '50%' }"
    >
      <div class="status-picker-header">
        <van-nav-bar
          title="选择状态"
          left-text="取消"
          right-text="确定"
          @click-left="showStatusFilterPicker = false"
          @click-right="confirmStatusFilterSelection"
        />
      </div>

      <van-radio-group v-model="selectedFilterStatus">
        <van-cell-group>
          <van-cell
            clickable
            @click="selectedFilterStatus = ''"
          >
            <template #title>
              <span>全部</span>
            </template>
            <template #right-icon>
              <van-radio :name="''" />
            </template>
          </van-cell>
          <van-cell
            v-for="status in statusOptions"
            :key="status.value"
            clickable
            @click="selectedFilterStatus = status.value"
          >
            <template #title>
              <span>{{ status.label }}</span>
            </template>
            <template #right-icon>
              <van-radio :name="status.value" />
            </template>
          </van-cell>
        </van-cell-group>
      </van-radio-group>
    </van-popup>
  </div>
</template>

<script>
import { showSuccessToast, showFailToast, Dialog } from 'vant'
import { recordAPI } from '@/service/record'
import { studentAPI } from '@/service/student'
import { rechargeAPI } from '@/service/recharge'

export default {
  name: 'RecordPage',
  data() {
    return {
      classRecords: [],
      students: [],
      showDialog: false,
      showStudentPicker: false,
      showRechargePicker: false,
      showStatusPicker: false,
      showStatusFilterPicker: false,
      selectedStudentId: null,
      selectedStudentText: '',
      selectedStatus: 'scheduled',
      selectedFilterStatus: '',
      studentSearchKeyword: '',
      submitting: false,
      isEditing: false,
      editingId: null,
      filters: {
        start_date: '',
        end_date: '',
        month: '',
        status: ''
      },
      form: {
        student_id: '',
        class_date: '',
        class_start: '',
        class_end: '',
        hours: '',
        status: 'scheduled',
        final_price_per_hour: '',
        remark: ''
      },
      statusOptions: [
        { value: 'scheduled', label: '待上课' },
        { value: 'completed', label: '已完成' },
        { value: 'cancelled', label: '已取消' }
      ]
    }
  },
  computed: {
    filteredStudents() {
      if (!this.studentSearchKeyword) {
        return this.students
      }
      const keyword = this.studentSearchKeyword.toLowerCase()
      return this.students.filter(student =>
        student.name.toLowerCase().includes(keyword) ||
        (student.phone && student.phone.includes(keyword))
      )
    },
  },
  mounted() {
    this.loadClassRecords()
    this.loadStudents()
  },
  methods: {
    openCreateDialog() {
      this.isEditing = false
      this.editingId = null
      this.resetForm()
      this.showDialog = true
    },

    openEditDialog(record) {
      this.isEditing = true
      this.editingId = record.id
      this.form = { ...record }
      this.selectedStudentId = record.student_id
      this.selectedStudentText = this.getStudentName(record.student_id)
      this.selectedStatus = record.status
      this.showDialog = true
    },

    closeDialog() {
      this.showDialog = false
      this.resetForm()
    },

    confirmStudentSelection() {
      if (this.selectedStudentId) {
        const student = this.students.find(s => s.id === this.selectedStudentId)
        this.selectedStudentText = student ? `${student.name}` : `学生${this.selectedStudentId}`
        this.form.student_id = this.selectedStudentId
        this.showStudentPicker = false
      }
    },


    confirmStatusSelection() {
      this.form.status = this.selectedStatus
      this.showStatusPicker = false
    },

    confirmStatusFilterSelection() {
      this.filters.status = this.selectedFilterStatus
      this.showStatusFilterPicker = false
    },

    applyFilters() {
      this.loadClassRecords()
    },

    clearFilters() {
      this.filters = {
        start_date: '',
        end_date: '',
        month: '',
        status: ''
      }
      this.selectedFilterStatus = ''
      this.loadClassRecords()
    },

    onStudentSearch() {
      // 搜索逻辑由 computed 属性 filteredStudents 处理
    },

    async loadStudents() {
      try {
        const response = await studentAPI.getStudents()
        if (response.code === 200) {
          this.students = response.data
        } else {
          showFailToast('加载学生列表失败')
        }
      } catch (error) {
        showFailToast('加载学生列表失败')
        console.error('Load students error:', error)
      }
    },


    async loadClassRecords() {
      try {
        const params = {}
        if (this.filters.start_date) params.start_date = this.filters.start_date
        if (this.filters.end_date) params.end_date = this.filters.end_date
        if (this.filters.status) params.status = this.filters.status

        const response = await recordAPI.getRecords(params)
        if (response.code === 200) {
          this.classRecords = response.data
        } else {
          showFailToast(response.message || '加载上课记录失败')
        }
      } catch (error) {
        showFailToast('加载上课记录失败')
        console.error('Load class records error:', error)
      }
    },

    async submitRecord() {
      // 表单验证
      if (!this.form.student_id || !this.form.class_date || !this.form.class_start || !this.form.class_end || !this.form.hours || !this.form.final_price_per_hour) {
        showFailToast('请填写所有必填字段')
        return
      }

      this.submitting = true
      try {
        const formData = {
          student_id: parseInt(this.form.student_id),
          recharge_record_id: this.form.recharge_record_id ? parseInt(this.form.recharge_record_id) : null,
          class_date: this.form.class_date,
          class_start: this.form.class_start,
          class_end: this.form.class_end,
          hours: parseFloat(this.form.hours),
          status: this.form.status,
          final_price_per_hour: parseFloat(this.form.final_price_per_hour),
          remark: this.form.remark || null
        }

        let response
        if (this.isEditing) {
          response = await recordAPI.updateRecord(this.editingId, formData)
        } else {
          response = await recordAPI.createRecord(formData)
        }
        console.log('Submit record response:', response)

        if (response.code === 200) {
          showSuccessToast(this.isEditing ? '更新上课记录成功' : '创建上课记录成功')
          this.closeDialog()
          this.loadClassRecords()
        } else {
          showFailToast(response.message || (this.isEditing ? '更新上课记录失败' : '创建上课记录失败'))
        }
      } catch (error) {
        showFailToast(this.isEditing ? '更新上课记录失败' : '创建上课记录失败')
        console.error('Submit record error:', error)
      } finally {
        this.submitting = false
      }
    },

    async confirmDelete(recordId) {
      try {
        await Dialog.confirm({
          title: '确认删除',
          message: '确定要删除这条上课记录吗？此操作不可撤销。'
        })
        await this.deleteRecord(recordId)
      } catch (error) {
        // 用户取消删除
      }
    },

    async deleteRecord(recordId) {
      try {
        const response = await recordAPI.deleteRecord(recordId)
        if (response.code === 200) {
          showSuccessToast('删除上课记录成功')
          this.loadClassRecords()
        } else {
          showFailToast(response.message || '删除上课记录失败')
        }
      } catch (error) {
        showFailToast('删除上课记录失败')
        console.error('Delete record error:', error)
      }
    },

    resetForm() {
      this.form = {
        student_id: '',
        recharge_record_id: null,
        class_date: '',
        class_start: '',
        class_end: '',
        hours: '',
        status: 'scheduled',
        final_price_per_hour: '',
        remark: ''
      }
      this.selectedStudentId = null
      this.selectedStudentText = ''
      this.selectedStatus = 'scheduled'
    },

    formatDate(dateString) {
      return new Date(dateString).toLocaleDateString('zh-CN')
    },

    getStudentStatusText(status) {
      const statusMap = {
        active: '活跃',
        inactive: '非活跃',
        completed: '已完成',
        trial: '试听'
      }
      return statusMap[status] || status
    },

    getStatusText(status) {
      if (!status) return '全部'
      const statusMap = {
        scheduled: '待上课',
        completed: '已完成',
        cancelled: '已取消'
      }
      return statusMap[status] || status
    },

    getStudentName(studentId) {
      const student = this.students.find(s => s.id === studentId)
      return student ? student.name : `学生${studentId}`
    },

    handleChangeStudent(student) {
      this.selectedStudentId = student.id
      this.form.final_price_per_hour = student.latest_discount_price || student.price_per_hour
    }
  }
}
</script>

<style scoped>
.record-page {
  padding-bottom: 20px;
}

.popup-header {
  background-color: #fff;
  border-bottom: 1px solid #ebedf0;
}

.popup-content {
  padding: 16px;
  height: calc(100% - 46px - 80px);
  overflow-y: auto;
}

.popup-footer {
  padding: 16px;
  background-color: #fff;
  border-top: 1px solid #ebedf0;
}

.student-picker-header,
.recharge-picker-header,
.status-picker-header {
  background-color: #fff;
  border-bottom: 1px solid #ebedf0;
}

.student-picker-header .van-search,
.recharge-picker-header .van-search {
  padding: 8px 16px;
  background-color: #f7f8fa;
}

.student-name {
  font-weight: 500;
  margin-right: 8px;
}

.student-id-tag {
  font-size: 12px;
}

.student-info {
  color: #969799;
  font-size: 12px;
}

.van-cell-group {
  margin: 16px;
}
</style>
