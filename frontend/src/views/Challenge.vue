<template>
  <div class="challenge-page">
    <el-card>
      <template #header>
        <h2>挑战模式</h2>
      </template>
      
      <el-row :gutter="20">
        <el-col :span="8">
          <el-card shadow="hover" class="challenge-card" @click="startChallenge('easy')">
            <h3>初级挑战</h3>
            <p>适合初学者，涵盖基础语法</p>
            <el-button type="success">开始初级挑战</el-button>
          </el-card>
        </el-col>
        <el-col :span="8">
          <el-card shadow="hover" class="challenge-card" @click="startChallenge('medium')">
            <h3>中级挑战</h3>
            <p>包含数据结构和函数</p>
            <el-button type="warning">开始中级挑战</el-button>
          </el-card>
        </el-col>
        <el-col :span="8">
          <el-card shadow="hover" class="challenge-card" @click="startChallenge('hard')">
            <h3>高级挑战</h3>
            <p>算法和综合应用</p>
            <el-button type="danger">开始高级挑战</el-button>
          </el-card>
        </el-col>
      </el-row>
      
      <el-divider />
      
      <div v-if="currentChallenge">
        <h3>进行中的挑战</h3>
        <p>难度: {{ getDifficultyLabel(currentChallenge.difficulty) }}</p>
        <p>进度: {{ currentChallenge.answers?.length || 0 }}/{{ currentChallenge.problems?.length || 10 }}</p>
        
        <div v-for="(problem, index) in currentChallenge.problems" :key="index" class="challenge-problem">
          <h4>题目 {{ index + 1 }}: {{ problem.title }}</h4>
          <div class="problem-description" v-html="renderMarkdown(problem.description)"></div>
          <textarea v-model="currentChallenge.answers[index]?.code" class="code-input" placeholder="输入你的答案..."></textarea>
        </div>
        
        <el-button type="primary" @click="submitChallenge" :loading="submitting">
          提交挑战
        </el-button>
      </div>
      
      <el-divider v-if="records.length > 0" />
      
      <div v-if="records.length > 0">
        <h3>挑战记录</h3>
        <el-table :data="records" stripe style="width: 100%">
          <el-table-column prop="difficulty" label="难度" width="120">
            <template #default="{ row }">
              <el-tag :type="getDifficultyType(row.difficulty)">
                {{ getDifficultyLabel(row.difficulty) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="score" label="得分" width="100">
            <template #default="{ row }">
              <el-tag :type="row.score >= 80 ? 'success' : row.score >= 60 ? 'warning' : 'danger'">
                {{ row.score }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="correct_count" label="正确数" width="100" />
          <el-table-column prop="total_count" label="总题数" width="100" />
          <el-table-column prop="started_at" label="开始时间" />
        </el-table>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import api from '@/services/api'

const currentChallenge = ref(null)
const records = ref([])
const submitting = ref(false)

onMounted(async () => {
  await fetchRecords()
})

const startChallenge = async (difficulty) => {
  try {
    const response = await api.post('/challenges/start', {
      difficulty,
      count: 10
    })
    currentChallenge.value = {
      ...response.data,
      answers: response.data.problems.map(() => ({ code: '' }))
    }
    ElMessage.success('挑战已开始，加油！')
  } catch (error) {
    ElMessage.error('获取题目失败')
  }
}

const submitChallenge = async () => {
  submitting.value = true
  try {
    const answers = currentChallenge.value.answers.map((a, i) => ({
      problem_id: currentChallenge.value.problems[i].id,
      code: a.code
    }))
    
    const response = await api.post('/challenges/submit', {
      difficulty: currentChallenge.value.difficulty,
      answers
    })
    
    ElMessage.success(`挑战完成！得分：${response.data.score} 分（${response.data.correct_count}/${response.data.total}）`)
    currentChallenge.value = null
    await fetchRecords()
  } catch (error) {
    ElMessage.error('提交失败')
  } finally {
    submitting.value = false
  }
}

const fetchRecords = async () => {
  try {
    const response = await api.get('/challenges/records')
    records.value = response.data
  } catch (error) {
    console.error('Failed to fetch records:', error)
  }
}

const getDifficultyType = (difficulty) => {
  const types = { easy: 'success', medium: 'warning', hard: 'danger' }
  return types[difficulty] || 'info'
}

const getDifficultyLabel = (difficulty) => {
  const labels = { easy: '初级', medium: '中级', hard: '高级' }
  return labels[difficulty] || difficulty
}

const renderMarkdown = (text) => {
  if (!text) return ''
  return text
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/`(.*?)`/g, '<code>$1</code>')
    .replace(/\n/gim, '<br>')
}
</script>

<style scoped>
.challenge-card {
  text-align: center;
  cursor: pointer;
  padding: 20px;
  transition: transform 0.2s;
}
.challenge-card:hover {
  transform: translateY(-5px);
}
.challenge-card h3 {
  margin: 0 0 10px;
}
.challenge-card p {
  color: #666;
  margin-bottom: 20px;
}
.challenge-problem {
  margin: 20px 0;
  padding: 15px;
  border: 1px solid #e4e7ed;
  border-radius: 4px;
}
.code-input {
  width: 100%;
  height: 150px;
  font-family: monospace;
  padding: 10px;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  resize: vertical;
}
</style>
