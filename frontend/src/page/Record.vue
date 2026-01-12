<template>
  <div class="record-page">
    <van-nav-bar
      title="上课记录管理"
      left-text="返回"
      left-arrow
      @click-left="$router.go(-1)"
    >
      <template #right>
        <van-icon
          name="filter-o"
          @click="showFilterPopup = true"
          style="margin-right: 16px"
        />
        <van-icon
          style="margin-right: 16px"
          name="plus"
          @click="openCreateDialog"
        />
        <van-icon
          name="sign"
          @click="() => (calendarStatus = !calendarStatus)"
        />
      </template>
    </van-nav-bar>

    <!-- 筛选弹窗 -->
    <van-popup
      v-model:show="showFilterPopup"
      position="bottom"
      :style="{ height: '70%' }"
    >
      <div class="filter-popup-header">
        <van-nav-bar
          title="筛选条件"
          left-text="取消"
          right-text="确定"
          @click-left="showFilterPopup = false"
          @click-right="applyFilters"
        />
      </div>

      <div class="filter-popup-content">
        <van-cell-group>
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
            type="default"
            block
            @click="clearFilters"
            style="margin: 16px"
          >
            清除筛选
          </van-button>
        </van-cell-group>
      </div>
    </van-popup>

    <van-cell-group v-if="!calendarStatus" title="上课记录列表">
      <van-cell
        v-for="record in classRecords"
        :key="record.id"
        :title="`${getStudentName(record.student_id)}`"
        :value="`金额: ${record.total_amount} 元`"
        is-link
        @click="openEditDialog(record)"
      >
        <template #right-icon>
          <van-icon
            style="padding-left: 10px"
            name="delete"
            color="#ee0a24"
            @click.stop="confirmDelete(record.id)"
          />
        </template>
        <template #label>
          <span>日期: {{ formatDate(record.class_date) }} | 时间: {{ record.class_start }}-{{ record.class_end }} | 时长: {{ record.hours }} | </span>
          <span :style="{ color: getStatusColor(record.status) }">状态: {{ getStatusText(record.status) }}</span>
        </template>
      </van-cell>
      <van-cell v-if="classRecords.length === 0" title="暂无上课记录" />
    </van-cell-group>

    <div v-else>
      <el-calendar v-model="dateValue">
        <template #date-cell="{ data }">
          <div @click="() => handleClick(data)">
            <p :class="data.isSelected ? 'is-selected' : ''">
              {{ data.day.split("-")[2] }}
            </p>
            <div
              style="
                font-size: 12px;
                padding: 0 4px;
                background-color: chartreuse;
              "
            >
              {{
                monthRecords[data.day]
                  ? monthRecords[data.day].length + "节"
                  : ""
              }}
            </div>
            <div
              style="font-size: 12px; padding: 0 4px; background-color: aqua"
            >
              {{
                monthRecords[data.day]
                  ? monthRecords[data.day].reduce(
                      (sum, record) => sum + Number(record.hours),
                      0
                    ) + "H"
                  : ""
              }}
            </div>
          </div>
        </template>
      </el-calendar>
      <div style="display: flex; gap: 20px; padding: 8px 0; justify-content: center">
        <div style="font-size: 14px; color: #666">
          总时长 :
          <strong style="color: #333">{{ CurrentTotalAmountHours }}</strong>
        </div>
        <div style="font-size: 14px; color: #666">
          总收入 : <strong style="color: #333">{{ CurrentTotalAmount }}</strong>
        </div>
      </div>
    </div>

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
            label="时长(小时)"
            type="number"
            step="0.5"
            placeholder="请输入上课时间"
            :rules="[{ required: true, message: '请输入上课时间' }]"
          />

          <van-field
            v-model="form.final_price_per_hour"
            name="final_price_per_hour"
            label="实际单价(元/小时)"
            type="number"
            step="0.01"
            placeholder="请输入实际单价"
            :rules="[{ required: true, message: '请输入单价' }]"
          />

          <van-field
            name="deduction_type"
            label="扣费方式"
            :rules="[{ required: true, message: '请选择扣费方式' }]"
          >
            <template #input>
              <van-radio-group
                v-model="form.deduction_type"
                direction="horizontal"
              >
                <van-radio name="balance">余额抵扣</van-radio>
                <van-radio name="non_balance">单次付费</van-radio>
              </van-radio-group>
            </template>
          </van-field>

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
          {{ isEditing ? "更新上课记录" : "创建上课记录" }}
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
            @click="handleChangeStudent(student)"
          >
            <template #title>
              <span class="student-name">{{ student.name }}</span>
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
          <van-cell clickable @click="selectedFilterStatus = ''">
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

    <!-- 详细记录弹窗 -->
    <van-popup
      v-model:show="showCurrentDayStatus"
      position="bottom"
      :style="{ height: '50%' }"
    >
      <div class="status-picker-header">
        <van-nav-bar
          :title="activeDay"
          left-text="取消"
          @click-left="showCurrentDayStatus = false"
        />
      </div>
      <van-cell
        v-for="record in monthRecords[activeDay] || []"
        :key="record.id"
        :title="`${getStudentName(record.student_id)}`"
        :value="`金额: ${record.total_amount} 元`"
        is-link
        @click="openEditDialog(record)"
      >
        <template #right-icon>
          <van-icon
            style="padding-left: 10px"
            name="delete"
            color="#ee0a24"
            @click.stop="confirmDelete(record.id)"
          />
        </template>
        <template #label>
          <span>日期: {{ formatDate(record.class_date) }} | 时间: {{ record.class_start }}-{{ record.class_end }} | 时长: {{ record.hours }} | </span>
          <span :style="{ color: getStatusColor(record.status) }">状态: {{ getStatusText(record.status) }}</span>
        </template>
      </van-cell>
    </van-popup>
  </div>
</template>

<script>
import { showSuccessToast, showFailToast, showConfirmDialog } from "vant";
import { recordAPI } from "@/service/record";
import { studentAPI } from "@/service/student";

export default {
  name: "RecordPage",
  data() {
    return {
      classRecords: [],
      students: [],
      showDialog: false,
      showStudentPicker: false,
      showRechargePicker: false,
      showStatusPicker: false,
      showStatusFilterPicker: false,
      showFilterPopup: false,
      selectedStudentId: null,
      selectedStudentText: "",
      selectedStatus: "scheduled",
      selectedFilterStatus: "",
      studentSearchKeyword: "",
      submitting: false,
      isEditing: false,
      editingId: null,
      filters: {
        start_date: "",
        end_date: "",
        month: "",
        status: "",
      },
      form: {
        student_id: "",
        class_date: "",
        class_start: "",
        class_end: "",
        hours: "",
        status: "scheduled",
        final_price_per_hour: "",
        deduction_type: "balance",
        remark: "",
      },
      statusOptions: [
        { value: "scheduled", label: "待上课" },
        { value: "completed", label: "已完成" },
        { value: "cancelled", label: "已取消" },
      ],
      calendarStatus: false,
      dateValue: new Date(),
      currentViewMonth: "",
      monthRecords: {},
      showCurrentDayStatus: false,
      activeDay: null,
      monthRecordsArr:[]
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
    CurrentTotalAmount() {
      return this.monthRecordsArr.reduce((sum, record) => {
        return sum + Number(record.total_amount);
      }, 0);
    },
    CurrentTotalAmountHours() {
      return this.monthRecordsArr.reduce((sum, record) => {
        return sum + Number(record.hours);
      }, 0);
    },
  },
  mounted() {
    this.loadClassRecords();
    this.loadStudents();
  },
  methods: {
    openCreateDialog() {
      this.isEditing = false;
      this.editingId = null;
      this.resetForm();
      this.showDialog = true;
    },

    openEditDialog(record) {
      this.isEditing = true;
      this.editingId = record.id;
      this.form = { ...record };
      this.selectedStudentId = record.student_id;
      this.selectedStudentText = this.getStudentName(record.student_id);
      this.selectedStatus = record.status;
      this.showDialog = true;
    },

    closeDialog() {
      this.showDialog = false;
      this.resetForm();
    },

    confirmStudentSelection() {
      if (this.selectedStudentId) {
        const student = this.students.find(
          (s) => s.id === this.selectedStudentId
        );
        this.selectedStudentText = student
          ? `${student.name}`
          : `学生${this.selectedStudentId}`;
        this.form.student_id = this.selectedStudentId;
        this.showStudentPicker = false;
      }
    },

    confirmStatusSelection() {
      this.form.status = this.selectedStatus;
      this.showStatusPicker = false;
    },

    confirmStatusFilterSelection() {
      this.filters.status = this.selectedFilterStatus;
      this.showStatusFilterPicker = false;
    },

    applyFilters() {
      this.loadClassRecords();
      this.showFilterPopup = false;
    },

    clearFilters() {
      this.filters = {
        start_date: "",
        end_date: "",
        month: "",
        status: "",
      };
      this.selectedFilterStatus = "";
      this.loadClassRecords();
      this.showFilterPopup = false;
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

    async loadClassRecords() {
      try {
        const params = {};
        if (this.filters.start_date)
          params.start_date = this.filters.start_date;
        if (this.filters.end_date) params.end_date = this.filters.end_date;
        if (this.filters.status) params.status = this.filters.status;

        const response = await recordAPI.getRecords(params);
        if (response.code === 200) {
          this.classRecords = response.data;
        } else {
          showFailToast(response.message || "加载上课记录失败");
        }
        this.refreshCalendar();
      } catch (error) {
        showFailToast("加载上课记录失败");
        console.error("Load class records error:", error);
      }
    },

    async submitRecord() {
      // 表单验证
      if (
        !this.form.student_id ||
        !this.form.class_date ||
        !this.form.class_start ||
        !this.form.class_end ||
        !this.form.hours ||
        !this.form.final_price_per_hour 

      ) {
        showFailToast("请填写所有必填字段");
        return;
      }

      this.submitting = true;
      try {
        const formData = {
          student_id: parseInt(this.form.student_id),
          recharge_record_id: this.form.recharge_record_id
            ? parseInt(this.form.recharge_record_id)
            : null,
          class_date: this.form.class_date,
          class_start: this.form.class_start,
          class_end: this.form.class_end,
          hours: parseFloat(this.form.hours),
          status: this.form.status,
          final_price_per_hour: parseFloat(this.form.final_price_per_hour),
          deduction_type: this.form.deduction_type,
          remark: this.form.remark || null,
        };

        let response;
        if (this.isEditing) {
          response = await recordAPI.updateRecord(this.editingId, formData);
        } else {
          response = await recordAPI.createRecord(formData);
        }
        console.log("Submit record response:", response);

        if (response.code === 200) {
          showSuccessToast(
            this.isEditing ? "更新上课记录成功" : "创建上课记录成功"
          );
          this.closeDialog();
          this.loadClassRecords();
        } else {
          showFailToast(
            response.message ||
              (this.isEditing ? "更新上课记录失败" : "创建上课记录失败")
          );
        }
      } catch (error) {
        showFailToast(this.isEditing ? "更新上课记录失败" : "创建上课记录失败");
        console.error("Submit record error:", error);
      } finally {
        this.submitting = false;
      }
    },

    async confirmDelete(recordId) {
      console.log("Confirm delete record ID:", recordId);
      try {
        await showConfirmDialog({
          title: "确认删除",
          message: "确定要删除这条上课记录吗？此操作不可撤销。",
        });
        await this.deleteRecord(recordId);
      } catch (error) {
        console.log("Delete cancelled or error:", error);
      }
    },

    async deleteRecord(recordId) {
      try {
        const response = await recordAPI.deleteRecord(recordId);
        if (response.code === 200) {
          showSuccessToast("删除上课记录成功");
          this.loadClassRecords();
        } else {
          showFailToast(response.message || "删除上课记录失败");
        }
      } catch (error) {
        showFailToast("删除上课记录失败");
        console.error("Delete record error:", error);
      }
    },

    resetForm() {
      this.form = {
        student_id: "",
        recharge_record_id: null,
        class_date: "",
        class_start: "",
        class_end: "",
        hours: "",
        status: "scheduled",
        deduction_type: "balance",
        final_price_per_hour: "",
        remark: "",
      };
      this.selectedStudentId = null;
      this.selectedStudentText = "";
      this.selectedStatus = "scheduled";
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

    getStatusText(status) {
      if (!status) return "全部";
      const statusMap = {
        scheduled: "待上课",
        completed: "已完成",
        cancelled: "已取消",
      };
      return statusMap[status] || status;
    },

    getStudentName(studentId) {
      const student = this.students.find((s) => s.id === studentId);
      return student ? student.name : `学生${studentId}`;
    },

    handleChangeStudent(student) {
      this.selectedStudentId = student.id;
      this.form.final_price_per_hour =
        student.latest_discount_price || student.price_per_hour;
    },
    handleClick(data) {
      console.log("Clicked date cell data:", data);
      this.activeDay = data.day;
      this.showCurrentDayStatus = true;
    },
    async refreshCalendar() {
      const params = {
        month: this.currentViewMonth,
      };
      const response = await recordAPI.getRecords(params);
      let obj = {};
      response.data.forEach((el) => {
        if (obj[el.class_date]) {
          obj[el.class_date].push(el);
        } else {
          obj[el.class_date] = [el];
        }
      });
      this.monthRecords = obj;
      this.monthRecordsArr = response.data;
    },
    getStatusColor(status) {
      const colorMap = {
        completed: '#07c160', // 已完成 - 绿色
        scheduled: '#ff976a',   // 待上课 - 橙色
        cancelled: '#969799', // 已取消 - 灰色
      };
      return colorMap[status] || '#333';
    },
  },
  watch: {
    dateValue: {
      async handler(newDate) {
        const year = newDate.getFullYear();
        const month = newDate.getMonth() + 1;
        const formattedMonth = `${year}-${month.toString().padStart(2, "0")}`;
        if (formattedMonth == this.currentViewMonth) return;
        this.currentViewMonth = formattedMonth;
        const params = {
          month: formattedMonth,
        };
        const response = await recordAPI.getRecords(params);
        let obj = {};
        response.data.forEach((el) => {
          if (obj[el.class_date]) {
            obj[el.class_date].push(el);
          } else {
            obj[el.class_date] = [el];
          }
        });
        this.monthRecords = obj;
        this.monthRecordsArr = response.data;
      
      },
      immediate: true,
    },
  },
};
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

.filter-popup-header {
  background-color: #fff;
  border-bottom: 1px solid #ebedf0;
}

.filter-popup-content {
  padding: 16px;
  height: calc(100% - 46px);
  overflow-y: auto;
}
</style>
