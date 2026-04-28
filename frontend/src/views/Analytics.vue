<template>
  <div class="analytics-page">
    <el-card>
      <template #header>
        <h2>学习分析</h2>
      </template>
      
      <el-row :gutter="20">
        <el-col :span="8">
          <el-statistic title="完成题目数" :value="stats.totalSubmissions" />
        </el-col>
        <el-col :span="8">
          <el-statistic title="正确率" :value="stats.accuracy" suffix="%">
            <template #suffix>
              <el-icon v-if="stats.accuracy >= 80"><CircleCheck /></el-icon>
              <el-icon v-else><Warning /></el-icon>
            </template>
          </el-statistic>
        </el-col>
        <el-col :span="8">
          <el-statistic title="最佳挑战成绩" :value="stats.bestScore" suffix="分" />
        </el-col>
      </el-row>
      
      <el-divider />
      
      <div class="charts">
        <h4>各难度掌握情况</h4>
        <div v-for="(data, difficulty) in stats.difficultyStats" :key="difficulty" class="stat-row">
          <span class="label">{{ getDifficultyLabel(difficulty) }}</span>
          <el-progress 
            :percentage="data.percentage" 
            :color="getDifficultyColor(difficulty)"
            :stroke-width="20"
          />
          <span class="value">{{ data.correct }}/{{ data.total }}</span>
        </div>
      </div>
      
      <el-divider />
      
      <div class="recommendations">
        <h4>推荐练习</h4>
        <p v-if="weakCategories.length === 0" class="text-muted">暂无推荐，继续保持！</p>
        <ul>
          <li v-for="cat in weakCategories" :key="cat.category">
            你的<el-tag size="small" :type="getDifficultyType(cat.difficulty)">{{ getDifficultyLabel(cat.difficulty) }}</el-tag> 
            {{ translateCategory(cat.category) }} 的正确率为 {{ cat.percentage }}%，建议加强练习。
          </li>
        </ul>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useAuthStore } from '@/stores/auth'
import api from '@/services/api'
import { CircleCheck, Warning } from '@element-plus/icons-vue'

const authStore = useAuthStore()
const stats = ref({
  totalSubmissions: 0,
  accuracy: 0,
  bestScore: 0,
  difficultyStats: {}
})
const weakCategories = ref([])

onMounted(async () => {
  await fetchStats()
})

const fetchStats = async () => {
  try {
    // Mock data for now - would come from API
    stats.value = {
      totalSubmissions: 12,
      accuracy: 75,
      bestScore: 90,
      difficultyStats: {
        easy: { correct: 8, total: 8, percentage: 100 },
        medium: { correct: 2, total: 3, percentage: 67 },
        hard: { correct: 1, total: 2, percentage: 50 }
      }
    }
    
    weakCategories.value = [
      { category: 'algorithms', difficulty: 'hard', percentage: '50%' },
      { category: 'data_structures', difficulty: 'medium', percentage: '67%' }
    ]
  } catch (error) {
    console.error('Failed to fetch stats:', error)
  }
}

const getDifficultyLabel = (difficulty) => {
  const labels = { easy: '初级', medium: '中级', hard: '高级' }
  return labels[difficulty] || difficulty
}

const getDifficultyType = (difficulty) => {
  const types = { easy: 'success', medium: 'warning', hard: 'danger' }
  return types[difficulty] || 'info'
}

const getDifficultyColor = (difficulty) => {
  const colors = { easy: '#67c23a', medium: '#e6a23c', hard: '#f56c6c' }
  return colors[difficulty] || '#409eff'
}

const translateCategory = (category) => {
  const translations = {
    basics: '基础语法',
    data_structures: '数据结构',
    oop: '面向对象',
    algorithms: '算法',
    stdlib: '标准库'
  }
  return translations[category] || category
}
</script>

<style scoped>
.stat-row {
  display: flex;
  align-items: center;
  gap: 15px;
  margin: 20px 0;
}
.stat-row .label {
  width: 80px;
  text-align: right;
  font-weight: bold;
}
.stat-row .value {
  width: 80px;
  font-weight: bold;
}
.stat-row .el-progress {
  flex: 1;
}
.recommendations ul {
  list-style: decimal;
  padding-left: 20px;
}
.recommendations li {
  margin: 10px 0;
  line-height: 1.8;
}
.text-muted {
  color: #999;
}
</style>
