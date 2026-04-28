<template>
  <div class="problem-detail" v-if="problem">
    <el-card>
      <template #header>
        <div class="problem-header">
          <h2>{{ problem.title }}</h2>
          <div class="difficulty-tag">
            <el-tag :type="getDifficultyType(problem.difficulty)">
              {{ getDifficultyLabel(problem.difficulty) }}
            </el-tag>
            <el-tag style="margin-left: 8px">{{ problem.category }}</el-tag>
          </div>
        </div>
      </template>
      
      <div class="problem-content">
        <div class="description" v-html="renderMarkdown(problem.description)"></div>
        
        <el-divider />
        
        <div class="starter-code">
          <h4>初始代码</h4>
          <pre><code>{{ problem.starter_code || '# 在此编写代码' }}</code></pre>
        </div>
        
        <el-divider />
        
        <div class="code-editor">
          <h4>你的代码</h4>
          <textarea 
            v-model="userCode" 
            class="code-input"
            placeholder="在此输入你的Python代码..."
            spellcheck="false"
          ></textarea>
        </div>
        
        <el-divider />
        
        <div class="actions">
          <el-button type="primary" @click="submitCode" :loading="submitting">
            提交代码
          </el-button>
          <el-button @click="resetCode">重置</el-button>
        </div>
        
        <!-- Execution Results -->
        <div v-if="executionResult" class="execution-results">
          <h4>执行结果</h4>
          <el-table :data="executionResult.details" border style="width: 100%">
            <el-table-column prop="index" label="用例" width="80" />
            <el-table-column prop="input" label="输入" width="150">
              <template #default="{ row }">
                {{ JSON.stringify(row.input) }}
              </template>
            </el-table-column>
            <el-table-column prop="expected" label="期望" width="150">
              <template #default="{ row }">
                {{ JSON.stringify(row.expected) }}
              </template>
            </el-table-column>
            <el-table-column prop="actual" label="实际" width="150">
              <template #default="{ row }">
                {{ row.actual || (row.error ? row.error : '无输出') }}
              </template>
            </el-table-column>
            <el-table-column prop="passed" label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="row.passed ? 'success' : 'danger'">
                  {{ row.passed ? '通过' : '失败' }}
                </el-tag>
              </template>
            </el-table-column>
          </el-table>
          <div class="summary">
            总计: {{ executionResult.total }} | 
            通过: {{ executionResult.passed }} | 
            通过率: {{ Math.round((executionResult.passed / executionResult.total) * 100) }}%
          </div>
        </div>
        
        <!-- AI Feedback -->
        <div v-if="aiFeedback" class="ai-feedback">
          <h4>📝 AI 点评</h4>
          <div class="ai-status" :class="{ available: aiFeedback.ai_available }">
            <el-icon v-if="aiFeedback.ai_available"><Check /></el-icon>
            <el-icon v-else><Warning /></el-icon>
            <span>{{ aiFeedback.ai_available ? 'AI分析已完成' : aiFeedback.ai_feedback }}</span>
          </div>
          <div v-if="aiFeedback.ai_available && aiFeedback.ai_feedback" class="feedback-content" v-html="renderMarkdown(aiFeedback.ai_feedback)"></div>
          
          <div v-if="aiFeedback.rule_engine" class="rule-engine-feedback">
            <h5>🔍 规则引擎分析</h5>
            <div class="score-circle">
              <svg viewBox="0 0 100 100">
                <circle cx="50" cy="50" r="45" class="bg" />
                <circle cx="50" cy="50" r="45" class="progress" :style="{ strokeDashoffset: getScoreOffset(aiFeedback.rule_engine.score) }" />
              </svg>
              <div class="score-text">{{ aiFeedback.rule_engine.score }}分</div>
            </div>
            <ul v-if="aiFeedback.rule_engine.issues.length > 0">
              <li v-for="(issue, idx) in aiFeedback.rule_engine.issues" :key="idx">
                <el-tag :type="issue.severity === 'high' ? 'danger' : issue.severity === 'medium' ? 'warning' : 'info'" size="small">
                  {{ issue.type }}
                </el-tag>
                {{ issue.message }}
              </li>
            </ul>
            <p v-else class="no-issues">🎉 未发现问题！</p>
          </div>
        </div>
      </div>
    </el-card>
  </div>
  
  <el-skeleton v-else :rows="10" animated />
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import api from '@/services/api'
import { ElMessage } from 'element-plus'
import { Check, Warning } from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const problem = ref(null)
const userCode = ref('')
const submitting = ref(false)
const executionResult = ref(null)
const aiFeedback = ref(null)

onMounted(async () => {
  try {
    const response = await api.get(`/problems/${route.params.id}`)
    problem.value = response.data
    userCode.value = problem.value.starter_code || ''
  } catch (error) {
    ElMessage.error('加载题目失败')
    router.push('/problems')
  }
})

const resetCode = () => {
  userCode.value = problem.value.starter_code || ''
  executionResult.value = null
  aiFeedback.value = null
}

const submitCode = async () => {
  submitting.value = true
  executionResult.value = null
  aiFeedback.value = null
  
  try {
    const response = await api.post('/submit', {
      problem_id: problem.value.id,
      code: userCode.value,
      language: 'python'
    })
    
    executionResult.value = response.data.execution
    aiFeedback.value = response.data.review
    
    if (response.data.execution.all_passed) {
      ElMessage.success('恭喜你，全部通过！🎉')
    } else {
      ElMessage.warning(`通过了 ${response.data.execution.passed}/${response.data.execution.total} 个测试用例`)
    }
  } catch (error) {
    ElMessage.error('提交失败: ' + (error.response?.data?.detail || error.message))
  } finally {
    submitting.value = false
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

const getScoreOffset = (score) => {
  return 2 * Math.PI * 45 * (1 - score / 100)
}

const renderMarkdown = (text) => {
  if (!text) return ''
  // Simple markdown rendering (bold, code blocks, headers)
  return text
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/`(.*?)`/g, '<code>$1</code>')
    .replace(/^### (.*$)/gim, '<h3>$1</h3>')
    .replace(/^## (.*$)/gim, '<h2>$1</h2>')
    .replace(/^# (.*$)/gim, '<h1>$1</h1>')
    .replace(/\n/gim, '<br>')
}
</script>

<style scoped>
.problem-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.difficulty-tag {
  display: flex;
  gap: 8px;
}
.code-input {
  width: 100%;
  height: 300px;
  font-family: 'Courier New', monospace;
  font-size: 14px;
  padding: 12px;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  resize: vertical;
}
.actions {
  margin: 20px 0;
  display: flex;
  gap: 10px;
}
.summary {
  margin-top: 10px;
  padding: 10px;
  background-color: #f5f5f5;
  border-radius: 4px;
  font-weight: bold;
}
.ai-feedback {
  margin-top: 20px;
  padding: 15px;
  background-color: #e8f5e9;
  border-radius: 4px;
}
.ai-status {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 10px;
  font-weight: bold;
}
.ai-status.available {
  color: #67c23a;
}
.feedback-content {
  white-space: pre-wrap;
  line-height: 1.6;
}
.rule-engine-feedback {
  margin-top: 15px;
  padding: 15px;
  background-color: #f0f9ff;
  border-radius: 4px;
}
.score-circle {
  position: relative;
  width: 120px;
  height: 120px;
  margin: 20px auto;
}
.score-circle svg {
  transform: rotate(-90deg);
}
.score-circle .bg {
  fill: none;
  stroke: #dcdfe6;
  stroke-width: 8;
}
.score-circle .progress {
  fill: none;
  stroke: #67c23a;
  stroke-width: 8;
  stroke-linecap: round;
  stroke-dasharray: 283;
  stroke-dashoffset: 0;
  transition: stroke-dashoffset 0.3s ease;
}
.score-text {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  font-size: 24px;
  font-weight: bold;
  color: #333;
}
.no-issues {
  color: #67c23a;
  font-weight: bold;
}
ul {
  padding-left: 20px;
}
li {
  margin: 8px 0;
  display: flex;
  align-items: center;
  gap: 8px;
}
</style>
