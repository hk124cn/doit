<template>
  <div class="ai-config-page">
    <el-card>
      <template #header>
        <h2>AI 配置管理</h2>
      </template>
      
      <el-alert
        v-if="!hasActiveConfig"
        title="未检测到有效的AI配置"
        type="warning"
        description="请添加至少一个AI配置以启用AI点评功能。未配置AI时仍可使用基础规则分析。"
        show-icon
        :closable="false"
        style="margin-bottom: 20px"
      />
      
      <div class="config-list">
        <div v-if="configs.length === 0" class="empty-state">
          <p>暂无AI配置</p>
        </div>
        
        <el-row :gutter="20" v-else>
          <el-col :span="8" v-for="config in configs" :key="config.id">
            <el-card shadow="hover" class="config-card" :class="{ active: config.is_active }">
              <template #header>
                <div class="card-header">
                  <span class="config-name">{{ config.name }}</span>
                  <el-tag :type="config.is_active ? 'success' : 'info'" size="small">
                    {{ config.is_active ? '已激活' : '未激活' }}
                  </el-tag>
                </div>
              </template>
              
              <div class="config-details">
                <p><strong>提供商:</strong> {{ config.provider }}</p>
                <p><strong>模型:</strong> {{ config.model_name }}</p>
                <p><strong>地址:</strong> {{ config.base_url }}</p>
                <p><strong>创建时间:</strong> {{ formatDate(config.created_at) }}</p>
                <p v-if="config.last_tested_at">
                  <strong>最后测试:</strong> {{ formatDate(config.last_tested_at) }}
                  <el-tag :type="config.last_test_status === 'success' ? 'success' : 'danger'" size="small">
                    {{ config.last_test_status === 'success' ? '成功' : '失败' }}
                  </el-tag>
                </p>
              </div>
              
              <div class="card-actions">
                <el-button 
                  size="small" 
                  type="primary" 
                  @click="testConfig(config.id)"
                  :loading="testing[config.id]"
                >
                  测试连接
                </el-button>
                <el-button 
                  size="small" 
                  type="success" 
                  @click="activateConfig(config.id)"
                  :disabled="config.is_active"
                >
                  激活
                </el-button>
                <el-button 
                  size="small" 
                  type="danger" 
                  @click="deleteConfig(config.id)"
                >
                  删除
                </el-button>
              </div>
            </el-card>
          </el-col>
        </el-row>
      </div>
      
      <el-divider />
      
      <div class="add-config">
        <el-button type="primary" size="large" @click="showAddDialog = true">
          <el-icon><Plus /></el-icon>
          添加AI配置
        </el-button>
      </div>
    </el-card>
    
    <!-- Add Config Dialog -->
    <el-dialog
      v-model="showAddDialog"
      title="添加AI配置"
      width="500px"
      @close="resetForm"
    >
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="配置名称" prop="name">
          <el-input v-model="form.name" placeholder="如：我的GPT-4" />
        </el-form-item>
        
        <el-form-item label="AI提供商" prop="provider">
          <el-select v-model="form.provider" @change="onProviderChange" style="width: 100%">
            <el-option label="OpenAI" value="openai" />
            <el-option label="Anthropic Claude" value="claude" />
            <el-option label="DeepSeek" value="deepseek" />
            <el-option label="Ollama（本地）" value="ollama" />
            <el-option label="自定义（OpenAI兼容）" value="custom" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="API地址" prop="base_url" v-if="form.provider !== 'ollama'">
          <el-input v-model="form.base_url" placeholder="https://api.openai.com/v1" />
        </el-form-item>
        
        <el-form-item label="本地地址" prop="base_url" v-if="form.provider === 'ollama'">
          <el-input v-model="form.base_url" placeholder="http://localhost:11434" />
        </el-form-item>
        
        <el-form-item label="API密钥" prop="api_key" v-if="form.provider !== 'ollama'">
          <el-input v-model="form.api_key" type="password" show-password placeholder="sk-..." />
        </el-form-item>
        
        <el-form-item label="模型名称" prop="model_name">
          <el-select 
            v-model="form.model_name" 
            filterable 
            allow-create
            style="width: 100%"
            :placeholder="`常见模型：${availableModels.join(', ')}`"
          >
            <el-option v-for="model in availableModels" :key="model" :label="model" :value="model" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="温度" prop="temperature">
          <el-slider v-model="form.temperature" :min="0" :max="1" :step="0.1" />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showAddDialog = false">取消</el-button>
        <el-button type="primary" @click="handleAddConfig">添加</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import api from '@/services/api'

const configs = ref([])
const showAddDialog = ref(false)
const testing = ref({})
const hasActiveConfig = computed(() => configs.value.some(c => c.is_active))

const form = reactive({
  name: '',
  provider: 'openai',
  base_url: 'https://api.openai.com/v1',
  api_key: '',
  model_name: '',
  max_tokens: 2000,
  temperature: 0.3
})

const availableModels = computed(() => {
  const models = {
    openai: ['gpt-4', 'gpt-4-turbo', 'gpt-3.5-turbo'],
    claude: ['claude-3-opus-20240229', 'claude-3-sonnet-20240229', 'claude-3-haiku-20240307'],
    deepseek: ['deepseek-chat', 'deepseek-coder'],
    ollama: ['llama2', 'mistral', 'codellama'],
    custom: []
  }
  return models[form.provider] || []
})

onMounted(() => {
  fetchConfigs()
})

const fetchConfigs = async () => {
  try {
    const response = await api.get('/ai/configs')
    configs.value = response.data
  } catch (error) {
    console.error('Failed to fetch configs:', error)
  }
}

const onProviderChange = () => {
  const defaults = {
    openai: { base_url: 'https://api.openai.com/v1', model_name: 'gpt-3.5-turbo' },
    claude: { base_url: 'https://api.anthropic.com/v1', model_name: 'claude-3-haiku-20240307' },
    deepseek: { base_url: 'https://api.deepseek.com/v1', model_name: 'deepseek-chat' },
    ollama: { base_url: 'http://localhost:11434', model_name: 'llama2' },
    custom: { base_url: '', model_name: '' }
  }
  form.base_url = defaults[form.provider].base_url
  form.model_name = defaults[form.provider].model_name
}

const handleAddConfig = async () => {
  try {
    await api.post('/ai/configs', form)
    ElMessage.success('配置添加成功')
    showAddDialog.value = false
    resetForm()
    fetchConfigs()
  } catch (error) {
    ElMessage.error('添加失败: ' + (error.response?.data?.detail || error.message))
  }
}

const testConfig = async (configId) => {
  testing.value[configId] = true
  try {
    const response = await api.post(`/ai/configs/${configId}/test`, { test_prompt: 'Hello' })
    if (response.data.success) {
      ElMessage.success(`连接成功！延迟: ${response.data.latency_ms}ms`)
    } else {
      ElMessage.error(`连接失败: ${response.data.message}`)
    }
    fetchConfigs()
  } catch (error) {
    ElMessage.error('测试失败')
  } finally {
    testing.value[configId] = false
  }
}

const activateConfig = async (configId) => {
  try {
    await api.post(`/ai/configs/${configId}/activate`)
    ElMessage.success('已激活此AI配置')
    fetchConfigs()
  } catch (error) {
    ElMessage.error('激活失败')
  }
}

const deleteConfig = async (configId) => {
  try {
    await ElMessageBox.confirm('确定要删除这个AI配置吗？', '确认删除', { type: 'warning' })
    await api.delete(`/ai/configs/${configId}`)
    ElMessage.success('删除成功')
    fetchConfigs()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

const resetForm = () => {
  form.name = ''
  form.provider = 'openai'
  form.base_url = 'https://api.openai.com/v1'
  form.api_key = ''
  form.model_name = 'gpt-3.5-turbo'
  form.temperature = 0.3
}

const formatDate = (dateStr) => {
  return new Date(dateStr).toLocaleString('zh-CN')
}
</script>

<style scoped>
.config-card {
  margin-bottom: 20px;
  transition: transform 0.2s;
}
.config-card.active {
  border: 2px solid #67c23a;
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.config-details p {
  margin: 8px 0;
  font-size: 14px;
}
.card-actions {
  margin-top: 15px;
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}
.add-config {
  text-align: center;
  padding: 20px 0;
}
.empty-state {
  text-align: center;
  padding: 40px;
  color: #999;
}
</style>
