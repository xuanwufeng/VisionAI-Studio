<template>
  <div class="toast-container">
    <transition-group name="toast">
      <div
        v-for="toast in toasts"
        :key="toast.id"
        :class="['toast', toast.type]"
        @mouseenter="clearTimer(toast)"
        @mouseleave="restartTimer(toast)"
      >
        <span class="toast-icon">{{ getIcon(toast.type) }}</span>
        <span class="toast-message">{{ toast.message }}</span>
        <button class="toast-close" @click="removeToast(toast.id)">×</button>
      </div>
    </transition-group>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const toasts = ref([])
let toastId = 0

const showToast = (message, type = 'success', duration = 2500) => {
  const id = ++toastId
  const timer = setTimeout(() => {
    removeToast(id)
  }, duration)
  
  toasts.value.push({ id, message, type, timer })
}

const removeToast = (id) => {
  const index = toasts.value.findIndex(t => t.id === id)
  if (index > -1) {
    const toast = toasts.value[index]
    if (toast.timer) {
      window.clearTimeout(toast.timer)
    }
    toasts.value.splice(index, 1)
  }
}

const clearTimer = (toast) => {
  if (toast.timer) {
    window.clearTimeout(toast.timer)
  }
}

const restartTimer = (toast) => {
  toast.timer = setTimeout(() => {
    removeToast(toast.id)
  }, 2500)
}

const getIcon = (type) => {
  const icons = {
    success: '✓',
    error: '✕',
    warning: '⚠',
    info: 'ℹ'
  }
  return icons[type] || icons.info
}

defineExpose({ showToast })
</script>

<style scoped>
.toast-container {
  position: fixed;
  top: 90px;
  right: 24px;
  z-index: 2000;
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.toast {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px 24px 16px 20px;
  border-radius: 12px;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.18);
  min-width: 300px;
  max-width: 420px;
  position: relative;
  backdrop-filter: blur(10px);
}

.toast-icon {
  width: 22px;
  height: 22px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  font-size: 13px;
  font-weight: bold;
  flex-shrink: 0;
}

.toast-message {
  font-size: 14px;
  color: #fff;
  flex: 1;
  font-weight: 500;
}

.toast-close {
  width: 24px;
  height: 24px;
  border: none;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.2);
  color: #fff;
  font-size: 16px;
  cursor: pointer;
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.toast-close:hover {
  background: rgba(255, 255, 255, 0.3);
}

.toast.success {
  background: linear-gradient(135deg, #10b981 0%, #059669 100%);
}

.toast.success .toast-icon {
  background: rgba(255, 255, 255, 0.2);
  color: #fff;
}

.toast.error {
  background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
}

.toast.error .toast-icon {
  background: rgba(255, 255, 255, 0.2);
  color: #fff;
}

.toast.warning {
  background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
}

.toast.warning .toast-icon {
  background: rgba(255, 255, 255, 0.2);
  color: #fff;
}

.toast.info {
  background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
}

.toast.info .toast-icon {
  background: rgba(255, 255, 255, 0.2);
  color: #fff;
}

.toast-enter-active,
.toast-leave-active {
  transition: all 0.35s ease;
}

.toast-enter-from {
  opacity: 0;
  transform: translateX(120%);
}

.toast-leave-to {
  opacity: 0;
  transform: translateX(120%);
}

.toast-move {
  transition: transform 0.35s ease;
}
</style>