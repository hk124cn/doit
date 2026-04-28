<template>
  <div class="problems-page">
    <el-card>
      <template #header>
        <div class="header-actions">
          <h2>题目列表</h2>
          <div class="filters">
            <el-select v-model="selectedDifficulty" placeholder="难度" clearable style="width: 120px">
              <el-option label="初级" value="easy" />
              <el-option label="中级" value="medium" />
              <el-option label="高级" value="hard" />
            </el-select>
            <el-input v-model="searchText" placeholder="搜索题目..." style="width: 200px" clearable />
          </div>
        </div>
      </template>
      
      <el-table :data="filteredProblems" stripe style="width: 100%">
        <el-table-column prop="id" label="ID" width="100" />
        <el-table-column prop="title" label="题目" min-width="200" />
        <el-table-column prop="category" label="分类" width="120">
          <template #default="{ row }">
            <el-tag size="small">{{ row.category }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="difficulty" label="难度" width="100">
          <template #default="{ row }">
            <el-tag :type="getDifficultyType(row.difficulty)" size="small">
              {{ getDifficultyLabel(row.difficulty) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="tags" label="标签" width="150">
          <template #default="{ row }">
            <el-tag v-for="tag in row.tags" :key="tag" size="small" style="margin-right: 4px">
              {{ tag }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="goToProblem(row.id)">
              开始答题
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import api from '@/services/api'

const router = useRouter()
const problems = ref([])
const selectedDifficulty = ref('')
const searchText = ref('')

onMounted(async () => {
  try {
    const response = await api.get('/problems')
    problems.value = response.data.problems || response.data
  } catch (error) {
    ElMessage.error('加载题目失败')
    console.error(error)
  }
})

const filteredProblems = computed(() => {
  let filtered = problems.value
  
  if (selectedDifficulty.value) {
    filtered = filtered.filter(p => p.difficulty === selectedDifficulty.value)
  }
  
  if (searchText.value) {
    const lower = searchText.value.toLowerCase()
    filtered = filtered.filter(p => 
      p.title.toLowerCase().includes(lower) ||
      p.description.toLowerCase().includes(lower)
    )
  }
  
  return filtered
})

const getDifficultyType = (difficulty) => {
  const types = { easy: 'success', medium: 'warning', hard: 'danger' }
  return types[difficulty] || 'info'
}

const getDifficultyLabel = (difficulty) => {
  const labels = { easy: '初级', medium: '中级', hard: '高级' }
  return labels[difficulty] || difficulty
}

const goToProblem = (id) => {
  router.push(`/problem/${id}`)
}
</script>

<style scoped>
.header-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.filters {
  display: flex;
  gap: 10px;
}
</style>
