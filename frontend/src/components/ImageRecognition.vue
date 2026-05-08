<template>
  <div class="recognition-container">
    <div class="card">
      <div class="card-header">
        <h2 class="card-title">🔍 图片识别</h2>
        <p class="card-subtitle">上传图片并输入指令，AI 将为您分析图片内容</p>
      </div>

      <div class="card-body">
        <div class="form-group">
          <label class="form-label">上传图片</label>
          <ImageUploader @upload="handleImageUpload" />
        </div>

        <div class="form-group">
          <label class="form-label">识别指令</label>
          <textarea
            v-model="prompt"
            placeholder="请输入识别指令，例如：描述这张图片的内容"
            rows="3"
            class="text-input"
          ></textarea>
        </div>

        <div class="form-group">
          <span class="presets-label">快捷提示词:</span>
          <div class="preset-buttons">
            <button
              v-for="preset in presetPrompts"
              :key="preset"
              :class="['preset-btn', { active: prompt === preset }]"
              @click="prompt = preset"
            >
              {{ preset }}
            </button>
          </div>
        </div>

        <div class="form-actions">
          <button 
            class="btn btn-primary" 
            @click="startRecognition" 
            :disabled="!imageFile || isLoading"
          >
            <span v-if="isLoading" class="btn-loading">
              <span class="spinner"></span>
              识别中...
            </span>
            <span v-else>开始识别</span>
          </button>
          <button 
            v-if="result" 
            class="btn btn-secondary" 
            @click="clearResult"
          >
            清空结果
          </button>
        </div>

        <transition name="fade">
          <div v-if="result" class="result-panel">
            <div class="result-header">
              <h3 class="result-title">📋 识别结果</h3>
              <button class="copy-btn" @click="copyResult" title="复制结果">
                {{ copySuccess ? '✓ 已复制' : '📋' }}
              </button>
            </div>
            <div class="result-content">
              <p class="result-text">{{ result }}</p>
            </div>
          </div>
        </transition>

        <transition name="fade">
          <div v-if="error" class="error-panel">
            <span class="error-icon">⚠️</span>
            <span class="error-text">{{ error }}</span>
          </div>
        </transition>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import ImageUploader from './ImageUploader.vue'
import { analyzeImage } from '../services/api'
import { addHistory } from '../services/history'

const props = defineProps({
  showToast: {
    type: Function,
    default: (message, type = 'success', duration = 2000) => {
      console.log(message)
    }
  },
  historyData: {
    type: Object,
    default: null
  }
})

const emit = defineEmits(['addHistory'])

const prompt = ref('这张图片中有什么')
const imageFile = ref(null)
const isLoading = ref(false)
const result = ref('')
const error = ref('')
const copySuccess = ref(false)
const imagePreview = ref('')

const presetPrompts = [
  '描述这张图片的内容',
  '这张图片中有什么',
  '分析图片中的物体',
  '描述图片中的场景',
  '图片中有哪些人物',
  '解释这张图片'
]

const handleImageUpload = (file) => {
  imageFile.value = file
  result.value = ''
  error.value = ''
  
  const reader = new FileReader()
  reader.onload = (e) => {
    imagePreview.value = e.target.result
  }
  reader.readAsDataURL(file)
}

const startRecognition = async () => {
  if (!imageFile.value) return
  
  isLoading.value = true
  result.value = ''
  error.value = ''
  
  try {
    const response = await analyzeImage(imageFile.value, prompt.value)
    result.value = response.result || response.message || JSON.stringify(response)
    
    addHistory('recognition', {
      prompt: prompt.value,
      result: result.value,
      image: imagePreview.value
    })
    emit('addHistory')
    
    props.showToast('识别完成', 'success')
  } catch (err) {
    error.value = err.message || '识别失败，请重试'
    props.showToast(error.value, 'error')
  } finally {
    isLoading.value = false
  }
}

watch(() => props.historyData, (newData) => {
  if (newData && newData.type === 'recognition') {
    prompt.value = newData.item.prompt || prompt.value
    result.value = newData.item.result || ''
    imagePreview.value = newData.item.image || ''
  }
}, { immediate: true })

const clearResult = () => {
  result.value = ''
  error.value = ''
}

const copyResult = async () => {
  try {
    await navigator.clipboard.writeText(result.value)
    copySuccess.value = true
    props.showToast('已复制到剪贴板', 'success')
    setTimeout(() => {
      copySuccess.value = false
    }, 2000)
  } catch {
    props.showToast('复制失败', 'error')
  }
}
</script>

<style scoped>
.recognition-container {
  max-width: 650px;
  margin: 0 auto;
}

.card {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  border-radius: 20px;
  box-shadow: 0 8px 32px rgba(102, 126, 234, 0.15);
  overflow: hidden;
}

.card-header {
  padding: 24px;
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.08) 0%, rgba(118, 75, 162, 0.08) 100%);
  border-bottom: 1px solid rgba(102, 126, 234, 0.1);
}

.card-title {
  font-size: 22px;
  font-weight: 700;
  color: #1e293b;
  margin: 0 0 8px;
}

.card-subtitle {
  font-size: 14px;
  color: #64748b;
  margin: 0;
}

.card-body {
  padding: 24px;
}

.form-group {
  margin-bottom: 24px;
}

.form-label {
  display: block;
  font-size: 14px;
  font-weight: 600;
  color: #334155;
  margin-bottom: 10px;
}

.text-input {
  width: 100%;
  padding: 14px 16px;
  border: 2px solid #e2e8f0;
  border-radius: 12px;
  font-size: 14px;
  resize: none;
  transition: all 0.3s ease;
  background: #f8fafc;
}

.text-input:focus {
  outline: none;
  border-color: #667eea;
  background: #fff;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.text-input::placeholder {
  color: #94a3b8;
}

.presets-label {
  font-size: 14px;
  font-weight: 600;
  color: #334155;
  margin-right: 12px;
}

.preset-buttons {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 12px;
}

.preset-btn {
  padding: 8px 18px;
  border: 2px solid #e2e8f0;
  border-radius: 25px;
  background: #fff;
  color: #64748b;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
}

.preset-btn:hover {
  border-color: #667eea;
  color: #667eea;
  background: rgba(102, 126, 234, 0.05);
}

.preset-btn.active {
  border-color: #667eea;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
}

.form-actions {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
}

.btn {
  padding: 14px 32px;
  border: none;
  border-radius: 12px;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
}

.btn-primary:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(102, 126, 234, 0.5);
}

.btn-primary:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.btn-secondary {
  background: #f1f5f9;
  color: #64748b;
}

.btn-secondary:hover {
  background: #e2e8f0;
}

.btn-loading {
  display: flex;
  align-items: center;
  gap: 8px;
}

.spinner {
  width: 18px;
  height: 18px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top-color: #fff;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.result-panel {
  margin-top: 24px;
  padding: 20px;
  background: linear-gradient(135deg, #f0fdf4 0%, #dcfce7 100%);
  border-radius: 16px;
  border: 1px solid rgba(16, 185, 129, 0.2);
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.result-title {
  font-size: 16px;
  font-weight: 600;
  color: #1e293b;
  margin: 0;
}

.copy-btn {
  padding: 8px 12px;
  border: none;
  border-radius: 8px;
  background: rgba(16, 185, 129, 0.15);
  color: #10b981;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
}

.copy-btn:hover {
  background: rgba(16, 185, 129, 0.25);
}

.result-content {
  max-height: 400px;
  overflow-y: auto;
}

.result-text {
  font-size: 15px;
  line-height: 1.8;
  color: #334155;
  margin: 0;
  white-space: pre-wrap;
  word-break: break-word;
}

.error-panel {
  margin-top: 24px;
  padding: 16px 20px;
  background: linear-gradient(135deg, #fef2f2 0%, #fee2e2 100%);
  border-radius: 12px;
  border: 1px solid rgba(239, 68, 68, 0.2);
  display: flex;
  align-items: center;
  gap: 10px;
}

.error-icon {
  font-size: 20px;
}

.error-text {
  font-size: 14px;
  color: #dc2626;
  font-weight: 500;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>