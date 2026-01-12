<template>
  <div class="recharge-page">
    <van-nav-bar
      title="充值记录管理"
      left-text="返回"
      left-arrow
      @click-left="$router.go(-1)"
    >
      <template #right>
        <van-icon name="plus" @click="openCreateDialog" />
      </template>
    </van-nav-bar>

    <van-cell-group title="充值记录列表">
      <van-cell v-for="record in rechargeRecords" :key="record.id">
        <template #title>
          <div class="record-title">
            <span class="student-name">{{
              getStudentName(record.student_id)
            }}</span>
            <van-tag type="primary" size="small" class="amount-tag">
              ¥{{
                (record.recharge_hours * record.actual_price_per_hour).toFixed(
                  2
                )
              }}
            </van-tag>
          </div>
        </template>
        <template #label>
          <div class="record-detail">
            <div class="detail-item">
              <van-icon name="calendar-o" size="12" />
              <span>{{ formatDate(record.recharge_date) }}</span>
            </div>
            <div class="detail-item">
              <van-icon name="clock-o" size="12" />
              <span>课时: {{ record.recharge_hours }} 小时</span>
            </div>
            <div class="detail-item">
              <van-icon name="price-o" size="12" />
              <span>单价: ¥{{ record.actual_price_per_hour }}/小时</span>
            </div>
          </div>
        </template>

        <!-- 右侧箭头 -->
        <template #right-icon>
          <van-icon name="delete" size="16" @click="() => handleDelete(record.id)"/>
        </template>
      </van-cell>
    </van-cell-group>

    <!-- 创建充值记录弹窗 -->
    <van-popup
      v-model:show="showCreateDialog"
      position="bottom"
      :style="{ height: '80%' }"
    >
      <div class="popup-header">
        <van-nav-bar
          title="创建充值记录"
          left-text="取消"
          right-text="确定"
          readonly
          @click-left="closeCreateDialog"
          @click-right="createRechargeRecord"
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
            v-model="createForm.recharge_date"
            name="recharge_date"
            label="充值日期"
            type="date"
            placeholder="请选择充值日期"
            :rules="[{ required: true, message: '请选择充值日期' }]"
          />

          <van-field
            v-model="createForm.recharge_hours"
            name="recharge_hours"
            label="充值时长(小时)"
            type="number"
            step="0.1"
            placeholder="请输入充值时长"
            :rules="[{ required: true, message: '请填写充值时长' }]"
          />

          <van-field
            v-model="createForm.actual_price_per_hour"
            name="actual_price_per_hour"
            label="实际单价(元/小时)"
            type="number"
            step="0.01"
            placeholder="请输入实际单价"
            :rules="[{ required: true, message: '请输入单价' }]"
          />
        </van-form>
      </div>

      <div class="popup-footer">
        <van-button
          round
          block
          type="info"
          :loading="submitting"
          @click="createRechargeRecord"
        >
          创建充值记录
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
            @click="selectedStudentId = student.id"
          >
            <template #title>
              <span class="student-name">{{ student.name }}</span>
              <van-tag type="primary" size="small" class="student-id-tag"
                >ID: {{ student.id }}</van-tag
              >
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
          <van-cell
            v-if="filteredStudents.length === 0"
            title="暂无匹配的学生"
          />
        </van-cell-group>
      </van-radio-group>
    </van-popup>
  </div>
</template>

<script>
import { showSuccessToast, showFailToast } from "vant";
import { rechargeAPI } from "@/service/recharge";
import { studentAPI } from "@/service/student";

export default {
  name: "RechargePage",
  data() {
    return {
      rechargeRecords: [],
      students: [],
      showCreateDialog: false,
      showStudentPicker: false,
      selectedStudentId: null,
      selectedStudentText: "",
      studentSearchKeyword: "",
      submitting: false,
      createForm: {
        student_id: "",
        recharge_date: "",
        recharge_hours: "",
        actual_price_per_hour: "",
      },
    };
  },
  computed: {
    filteredStudents() {
      if (!this.studentSearchKeyword) {
        return this.students;
      }
      const keyword = this.studentSearchKeyword.toLowerCase();
      return this.students.filter(
        (student) =>
          student.name.toLowerCase().includes(keyword) ||
          (student.phone && student.phone.includes(keyword))
      );
    },
  },
  mounted() {
    this.loadRechargeRecords();
    this.loadStudents();
  },
  methods: {
    openCreateDialog() {
      this.showCreateDialog = true;
    },

    closeCreateDialog() {
      this.showCreateDialog = false;
      this.resetForm();
    },

    confirmStudentSelection() {
      if (this.selectedStudentId) {
        this.createForm.student_id = this.selectedStudentId;
        const student = this.students.find(
          (s) => s.id === this.selectedStudentId
        );
        this.selectedStudentText = student
          ? `${student.name} (ID: ${student.id})`
          : `学生${this.selectedStudentId}`;
        this.showStudentPicker = false;
      }
    },

    onStudentSearch() {
      // 搜索逻辑由 computed 属性 filteredStudents 处理
    },

    async loadStudents() {
      try {
        const response = await studentAPI.getStudents();
        if (response.code === 200) {
          this.students = response.data;
        } else {
          showFailToast("加载学生列表失败");
        }
      } catch (error) {
        showFailToast("加载学生列表失败");
        console.error("Load students error:", error);
      }
    },

    async loadRechargeRecords() {
      try {
        const response = await rechargeAPI.getRechargeRecords();
        console.log("Loaded recharge records:", response);
        if (response.code === 200) {
          this.rechargeRecords = response.data;
        } else {
          showFailToast(response.message || "加载充值记录失败");
        }
      } catch (error) {
        showFailToast("加载充值记录失败");
        console.error("Load recharge records error:", error);
      }
    },

    async createRechargeRecord() {
      // 表单验证
      if (
        !this.createForm.student_id ||
        !this.createForm.recharge_date ||
        !this.createForm.recharge_hours
      ) {
        showFailToast("请填写所有必填字段");
        return;
      }

      this.submitting = true;
      try {
        const formData = {
          student_id: parseInt(this.createForm.student_id),
          recharge_date: this.createForm.recharge_date,
          recharge_hours: parseFloat(this.createForm.recharge_hours),
          actual_price_per_hour: this.createForm.actual_price_per_hour
            ? parseFloat(this.createForm.actual_price_per_hour)
            : null,
        };

        const response = await rechargeAPI.createRechargeRecord(formData);
        if (response.code === 200) {
          showSuccessToast("创建充值记录成功");
          this.closeCreateDialog();
          this.loadRechargeRecords();
        } else {
          showFailToast(response.message || "创建充值记录失败");
        }
      } catch (error) {
        showFailToast("创建充值记录失败");
        console.error("Create recharge record error:", error);
      } finally {
        this.submitting = false;
      }
    },

    resetForm() {
      this.createForm = {
        student_id: "",
        recharge_date: "",
        recharge_hours: "",
        actual_price_per_hour: "",
      };
      this.selectedStudentId = null;
      this.selectedStudentText = "";
    },

    formatDate(dateString) {
      return new Date(dateString).toLocaleDateString("zh-CN");
    },

    getStudentStatusText(status) {
      const statusMap = {
        active: "活跃",
        inactive: "非活跃",
        completed: "已完成",
        trial: "试听",
      };
      return statusMap[status] || status;
    },

    getStudentName(studentId) {
      const student = this.students.find((s) => s.id === studentId);
      return student ? student.name : `学生${studentId}`;
    },
    async handleDelete(id) {
      try {
        const response = await rechargeAPI.deleteRechargeRecord(id);
        if (response.code === 200) {
          showSuccessToast("删除充值记录成功");
          this.loadRechargeRecords();
        } else {
          showFailToast(response.message || "删除充值记录失败");
        }
      } catch (error) {
        showFailToast("删除充值记录失败");
        console.error("Delete recharge record error:", error);
      }

    }
  },
};
</script>

<style scoped>
.recharge-page {
  padding-bottom: 20px;
}

.popup-header {
  background-color: #fff;
  border-bottom: 1px solid #ebedf0;
}

.popup-content {
  padding: 16px;
  height: calc(100% - 46px - 80px); /* 减去header和footer的高度 */
  overflow-y: auto;
}

.popup-footer {
  padding: 16px;
  background-color: #fff;
  border-top: 1px solid #ebedf0;
}

.student-picker-header {
  background-color: #fff;
  border-bottom: 1px solid #ebedf0;
}

.student-picker-header .van-search {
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

.recharge-record-item {
  padding: 12px 16px;
}

/* 标题区域 */
.record-title {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.student-name {
  font-size: 16px;
  font-weight: 500;
  color: #323233;
}

.amount-tag {
  background-color: #1989fa;
}

/* 详情区域 */
.record-detail {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  color: #969799;
  font-size: 12px;
  margin-top: 4px;
}

.detail-item {
  display: flex;
  align-items: center;
  gap: 4px;
}

/* 图标样式 */
.van-icon {
  font-size: 12px;
}
</style>
