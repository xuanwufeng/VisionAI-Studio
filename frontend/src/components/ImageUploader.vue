<template>
  <div class="image-uploader">
    <input
      ref="fileInput"
      type="file"
      :accept="accept"
      class="file-input"
      @change="handleFileChange"
    />
    
    <div 
      class="upload-area"
      :class="{ 'is-dragover': isDragover, 'has-image': imageUrl }"
      @click="triggerFileInput"
      @dragenter.prevent="isDragover = true"
      @dragleave.prevent="isDragover = false"
      @dragover.prevent
      @drop.prevent="handleDrop"
    >
      <div v-if="!imageUrl" class="upload-placeholder">
        <div class="upload-icon-wrapper">
          <span class="upload-icon">📤</span>
        </div>
        <div class="upload-text">点击或拖拽图片到此处</div>
        <div class="upload-hint">支持 {{ accept.replace(/\./g, '') }} 格式</div>
      </div>
      <div v-else class="image-preview">
        <img :src="imageUrl" class="preview-img" alt="预览" />
        <div class="preview-overlay">
          <button class="overlay-btn" @click.stop="clearImage">
            <span class="btn-icon">↻</span>
            <span>更换图片</span>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, onMounted, nextTick } from 'vue'

const props = defineProps({
  accept: {
    type: String,
    default: '.png,.jpg,.jpeg,.gif,.bmp'
  },
  modelValue: {
    type: File,
    default: null
  }
})

const emit = defineEmits(['update:modelValue', 'change', 'upload'])

const fileInput = ref(null)
const isDragover = ref(false)
const imageUrl = ref('')

const triggerFileInput = () => {
  fileInput.value?.click()
}

const handleFileChange = (event) => {
  const file = event.target.files?.[0]
  if (file) {
    processFile(file)
  }
}

const handleDrop = (event) => {
  isDragover.value = false
  const file = event.dataTransfer?.files?.[0]
  if (file && file.type.startsWith('image/')) {
    processFile(file)
  }
}

const processFile = (file) => {
  emit('update:modelValue', file)
  emit('change', file)
  emit('upload', file)
  imageUrl.value = URL.createObjectURL(file)
}

const clearImage = () => {
  imageUrl.value = ''
  emit('update:modelValue', null)
  emit('change', null)
  if (fileInput.value) {
    fileInput.value.value = ''
  }
}

watch(() => props.modelValue, (newVal) => {
  if (newVal) {
    imageUrl.value = URL.createObjectURL(newVal)
  } else {
    imageUrl.value = ''
  }
})

onMounted(() => {
  nextTick(() => {
    if (props.modelValue) {
      imageUrl.value = URL.createObjectURL(props.modelValue)
    }
  })
})
</script>

<style scoped>
.image-uploader {
  width: 100%;
}

.file-input {
  display: none;
}

.upload-area {
  position: relative;
  cursor: pointer;
  border: 2px dashed #cbd5e1;
  border-radius: 16px;
  background: #f8fafc;
  transition: all 0.35s ease;
  overflow: hidden;
  min-height: 200px;
}

.upload-area:hover {
  border-color: #667eea;
  background: #f1f5f9;
}

.is-dragover {
  border-color: #667eea;
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
  transform: scale(1.02);
}

.has-image {
  border-style: solid;
  border-color: #e2e8f0;
}

.upload-placeholder {
  padding: 48px 24px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
}

.upload-icon-wrapper {
  width: 72px;
  height: 72px;
  border-radius: 50%;
  background: linear-gradient(135deg, #e2e8f0 0%, #cbd5e1 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 16px;
  transition: all 0.3s ease;
}

.is-dragover .upload-icon-wrapper {
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.2) 0%, rgba(118, 75, 162, 0.2) 100%);
  transform: scale(1.1);
}

.upload-icon {
  font-size: 36px;
}

.upload-text {
  font-size: 16px;
  color: #475569;
  font-weight: 500;
  margin-bottom: 8px;
}

.upload-hint {
  font-size: 13px;
  color: #94a3b8;
}

.image-preview {
  position: relative;
  width: 100%;
}

.preview-img {
  width: 100%;
  max-height: 400px;
  object-fit: contain;
  display: block;
}

.preview-overlay {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  background: linear-gradient(transparent, rgba(0, 0, 0, 0.6));
  padding: 20px;
  display: flex;
  justify-content: center;
  opacity: 0;
  transition: opacity 0.3s ease;
}

.image-preview:hover .preview-overlay {
  opacity: 1;
}

.overlay-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  border: none;
  border-radius: 25px;
  background: rgba(255, 255, 255, 0.95);
  color: #667eea;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
}

.overlay-btn:hover {
  background: #fff;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.btn-icon {
  font-size: 16px;
}
</style>