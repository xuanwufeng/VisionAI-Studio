<template>
  <div class="text-expand-container">
    <div class="card">
      <div class="card-header">
        <h2 class="card-title">📝 文字扩写</h2>
        <p class="card-subtitle">输入文字，AI 将为您扩写内容</p>
      </div>

      <div class="card-body">
        <div class="form-group">
          <label class="form-label">原始文字</label>
          <textarea
            v-model="text"
            placeholder="请输入需要扩写的文字"
            rows="4"
            class="text-input"
          ></textarea>
        </div>

        <div class="form-row">
          <div class="form-group">
            <label class="form-label">扩写倍数</label>
            <select v-model="expandRatio" class="select-input">
              <option :value="2">2倍</option>
              <option :value="3">3倍</option>
              <option :value="5">5倍</option>
              <option :value="10">10倍</option>
            </select>
          </div>
          <div class="form-group">
            <label class="form-label">最大长度</label>
            <select v-model="maxLength" class="select-input">
              <option :value="500">500字</option>
              <option :value="1000">1000字</option>
              <option :value="2000">2000字</option>
              <option :value="4000">4000字</option>
            </select>
          </div>
        </div>

        <div class="form-actions">
          <button 
            class="btn btn-primary" 
            @click="handleExpand" 
            :disabled="!text.trim() || isLoading"
          >
            <span v-if="isLoading" class="btn-loading">
              <span class="spinner"></span>
              扩写中...
            </span>
            <span v-else>扩写文字</span>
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
              <h3 class="result-title">📄 扩写结果</h3>
              <div class="result-actions">
                <button class="action-btn" @click="copyResult" title="复制结果">
                  {{ copySuccess ? '✓ 已复制' : '📋 复制' }}
                </button>
              </div>
            </div>
            <div class="result-content">
              <p class="result-text">{{ result }}</p>
            </div>
            <div class="result-footer">
              <span class="word-count">字数统计: {{ result.length }} 字</span>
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
import { expandText } from '../services/api'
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

const text = ref('')
const expandRatio = ref(2)
const maxLength = ref(1000)
const isLoading = ref(false)
const result = ref('')
const error = ref('')
const copySuccess = ref(false)

const handleExpand = async () => {
  if (!text.value.trim()) return
  
  isLoading.value = true
  result.value = ''
  error.value = ''
  
  try {
    const response = await expandText(text.value, { 
      ratio: expandRatio.value, 
      maxLength: maxLength.value 
    })
    
    let expandedText = null
    
    if (response.result) {
      expandedText = response.result
    } else if (response.message) {
      expandedText = response.message
    } else if (response.choices && response.choices.length > 0 && response.choices[0].message?.content) {
      expandedText = response.choices[0].message.content
    } else if (response.content) {
      expandedText = response.content
    }
    
    if (!expandedText) {
      expandedText = JSON.stringify(response)
    }
    
    result.value = expandedText
    
    addHistory('expand', {
      text: text.value,
      result: expandedText,
      ratio: expandRatio.value,
      maxLength: maxLength.value
    })
    emit('addHistory')
    
    props.showToast('扩写完成', 'success')
  } catch (err) {
    error.value = err.message || '扩写失败，请重试'
    props.showToast(error.value, 'error')
  } finally {
    isLoading.value = false
  }
}

watch(() => props.historyData, (newData) => {
  if (newData && newData.type === 'expand') {
    text.value = newData.item.text || ''
    result.value = newData.item.result || ''
    expandRatio.value = newData.item.ratio || 2
    maxLength.value = newData.item.maxLength || 1000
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
.text-expand-container {
  max-width: 700px;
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
  margin-bottom: 20px;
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

.form-row {
  display: flex;
  gap: 16px;
}

.form-row .form-group {
  flex: 1;
}

.select-input {
  width: 100%;
  padding: 12px 16px;
  border: 2px solid #e2e8f0;
  border-radius: 12px;
  font-size: 14px;
  background: #f8fafc;
  cursor: pointer;
  transition: all 0.3s ease;
}

.select-input:focus {
  outline: none;
  border-color: #667eea;
  background: #fff;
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

.result-actions {
  display: flex;
  gap: 8px;
}

.action-btn {
  padding: 8px 16px;
  border: none;
  border-radius: 8px;
  background: rgba(16, 185, 129, 0.15);
  color: #10b981;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
}

.action-btn:hover {
  background: rgba(16, 185, 129, 0.25);
}

.result-content {
  max-height: 500px;
  overflow-y: auto;
  padding-right: 8px;
}

.result-text {
  font-size: 15px;
  line-height: 1.8;
  color: #334155;
  margin: 0;
  white-space: pre-wrap;
  word-break: break-word;
}

.result-footer {
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid rgba(16, 185, 129, 0.2);
}

.word-count {
  font-size: 13px;
  color: #64748b;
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