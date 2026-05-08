<template>
  <div class="image2image-container">
    <div class="card">
      <div class="card-header">
        <h2 class="card-title">🖼️ 图生图</h2>
        <p class="card-subtitle">上传图片并输入修改指令，AI 将为您生成新的图片</p>
      </div>

      <div class="card-body">
        <div class="form-group">
          <label class="form-label">上传原图</label>
          <ImageUploader @upload="handleImageUpload" />
        </div>

        <div class="form-group">
          <label class="form-label">修改提示</label>
          <textarea
            v-model="prompt"
            placeholder="描述您想要的修改效果，例如：将风格转换为油画"
            rows="3"
            class="text-input"
          ></textarea>
        </div>

        <div class="form-group">
          <span class="presets-label">快捷模板:</span>
          <div class="preset-buttons">
            <button
              v-for="preset in promptPresets"
              :key="preset"
              :class="['preset-btn', { active: prompt === preset }]"
              @click="prompt = preset"
            >
              {{ preset }}
            </button>
          </div>
        </div>

        <div class="form-row">
          <div class="form-group">
            <label class="form-label">强度 (0-1)</label>
            <div class="range-control">
              <input 
                v-model.number="strength" 
                type="range" 
                min="0" 
                max="1" 
                step="0.1"
                class="range-input"
              />
              <span class="range-value">{{ strength.toFixed(1) }}</span>
            </div>
          </div>
        </div>

        <div class="form-actions">
          <button 
            class="btn btn-primary" 
            @click="handleGenerate" 
            :disabled="!imageFile || isLoading"
          >
            <span v-if="isLoading" class="btn-loading">
              <span class="spinner"></span>
              生成中...
            </span>
            <span v-else>生成图片</span>
          </button>
        </div>

        <transition name="fade">
          <div v-if="generatedImage" class="result-panel">
            <div class="result-header">
              <h3 class="result-title">✨ 生成结果</h3>
              <div class="result-actions">
                <button class="action-btn" @click="downloadImage" title="下载图片">
                  📥 下载
                </button>
                <button class="action-btn" @click="regenerate" title="重新生成">
                  🔄 重试
                </button>
              </div>
            </div>
            <div class="image-container">
              <img :src="generatedImage" class="generated-image" alt="生成的图片" />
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
import { imageToImage } from '../services/api'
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

const imageFile = ref(null)
const prompt = ref('')
const strength = ref(0.7)
const isLoading = ref(false)
const generatedImage = ref('')
const error = ref('')
const originalImage = ref('')

const promptPresets = [
  '将风格转换为油画',
  '添加更多细节',
  '改变颜色风格',
  '转换为卡通风格',
  '增强对比度',
  '添加艺术效果'
]

const handleImageUpload = (file) => {
  imageFile.value = file
  generatedImage.value = ''
  error.value = ''
  
  const reader = new FileReader()
  reader.onload = (e) => {
    originalImage.value = e.target.result
  }
  reader.readAsDataURL(file)
}

const handleGenerate = async () => {
  if (!imageFile.value) return
  
  isLoading.value = true
  generatedImage.value = ''
  error.value = ''
  
  try {
    const response = await imageToImage(imageFile.value, prompt.value, { strength: strength.value })
    let imageUrl = null
    
    if (response.image) {
      imageUrl = `data:image/png;base64,${response.image}`
    } else if (response.url) {
      imageUrl = response.url
    } else if (response.images && response.images.length > 0 && response.images[0].url) {
      imageUrl = response.images[0].url
    } else if (response.data && response.data.length > 0 && response.data[0].url) {
      imageUrl = response.data[0].url
    }
    
    if (!imageUrl) {
      throw new Error('未返回图片数据')
    }
    
    generatedImage.value = imageUrl
    
    addHistory('image2image', {
      prompt: prompt.value,
      image: imageUrl,
      originalImage: originalImage.value,
      strength: strength.value
    })
    emit('addHistory')
    
    props.showToast('图片生成完成', 'success')
  } catch (err) {
    error.value = err.message || '生成失败，请重试'
    props.showToast(error.value, 'error')
  } finally {
    isLoading.value = false
  }
}

watch(() => props.historyData, (newData) => {
  if (newData && newData.type === 'image2image') {
    prompt.value = newData.item.prompt || ''
    generatedImage.value = newData.item.image || ''
    originalImage.value = newData.item.originalImage || ''
    strength.value = newData.item.strength || 0.7
  }
}, { immediate: true })

const downloadImage = () => {
  if (!generatedImage.value) return
  
  const link = document.createElement('a')
  link.href = generatedImage.value
  link.download = `generated_${Date.now()}.png`
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  props.showToast('图片已下载', 'success')
}

const regenerate = () => {
  generatedImage.value = ''
  error.value = ''
  handleGenerate()
}
</script>

<style scoped>
.image2image-container {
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

.form-row {
  display: flex;
  gap: 16px;
}

.form-row .form-group {
  flex: 1;
}

.range-control {
  display: flex;
  align-items: center;
  gap: 12px;
}

.range-input {
  flex: 1;
  height: 6px;
  -webkit-appearance: none;
  appearance: none;
  background: #e2e8f0;
  border-radius: 3px;
  outline: none;
}

.range-input::-webkit-slider-thumb {
  -webkit-appearance: none;
  appearance: none;
  width: 20px;
  height: 20px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 50%;
  cursor: pointer;
  box-shadow: 0 2px 8px rgba(102, 126, 234, 0.4);
}

.range-value {
  min-width: 40px;
  text-align: center;
  padding: 6px 10px;
  background: #f1f5f9;
  border-radius: 6px;
  font-size: 13px;
  font-weight: 600;
  color: #64748b;
}

.form-actions {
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
  background: #f8fafc;
  border-radius: 16px;
  border: 1px solid #e2e8f0;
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
  background: #e2e8f0;
  color: #64748b;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
}

.action-btn:hover {
  background: #cbd5e1;
  color: #334155;
}

.image-container {
  display: flex;
  justify-content: center;
  padding: 20px;
  background: #fff;
  border-radius: 12px;
}

.generated-image {
  max-width: 100%;
  max-height: 600px;
  border-radius: 10px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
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