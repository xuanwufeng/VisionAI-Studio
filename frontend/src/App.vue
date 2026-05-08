<template>
  <div class="app-container">
    <header class="app-header">
      <div class="header-content">
        <div class="logo-section">
          <span class="logo-icon">🎨</span>
          <span class="logo-text">AI 图像服务平台</span>
        </div>
        <div class="header-actions">
          <button 
            class="status-btn" 
            :class="{ online: isOnline, offline: !isOnline }"
            @click="checkHealth"
          >
            <span class="status-dot"></span>
            <span>{{ isOnline ? '服务正常' : '服务离线' }}</span>
          </button>
          <button class="settings-btn" @click="showSettings = true" title="系统设置">
            <span class="settings-icon">⚙️</span>
          </button>
        </div>
      </div>
    </header>

    <div class="app-body">
      <aside class="sidebar">
        <nav class="nav-menu">
          <button
            v-for="item in menuItems"
            :key="item.id"
            :class="['nav-item', { active: activeTab === item.id }]"
            @click="activeTab = item.id"
          >
            <span class="nav-icon">{{ item.icon }}</span>
            <span class="nav-label">{{ item.name }}</span>
            <span v-if="activeTab === item.id" class="nav-indicator"></span>
          </button>
        </nav>
      </aside>

      <HistoryPanel :activeTab="activeTab" :refreshTrigger="refreshHistory" @select="handleHistorySelect" />

      <main class="main-content">
        <transition name="fade-slide" mode="out-in">
          <ImageRecognition 
            v-if="activeTab === 'recognition'" 
            :showToast="showToast"
            :historyData="historyData"
            @addHistory="handleAddHistory"
          />
          <TextToImage 
            v-else-if="activeTab === 'text2image'" 
            :showToast="showToast"
            :historyData="historyData"
            @addHistory="handleAddHistory"
          />
          <ImageToImage 
            v-else-if="activeTab === 'image2image'" 
            :showToast="showToast"
            :historyData="historyData"
            @addHistory="handleAddHistory"
          />
          <TextExpand 
            v-else-if="activeTab === 'expand'" 
            :showToast="showToast"
            :historyData="historyData"
            @addHistory="handleAddHistory"
          />
        </transition>
      </main>
    </div>

    <teleport to="body">
      <transition name="modal">
        <div v-if="showSettings" class="modal-overlay" @click.self="showSettings = false">
          <div class="modal-content">
            <div class="modal-header">
              <h3>系统设置</h3>
              <button class="close-btn" @click="showSettings = false">×</button>
            </div>
            <Settings @close="showSettings = false" :showToast="showToast" />
          </div>
        </div>
      </transition>
    </teleport>

    <Toast ref="toastRef" />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import ImageRecognition from './components/ImageRecognition.vue'
import TextToImage from './components/TextToImage.vue'
import ImageToImage from './components/ImageToImage.vue'
import TextExpand from './components/TextExpand.vue'
import Settings from './components/Settings.vue'
import Toast from './components/Toast.vue'
import HistoryPanel from './components/HistoryPanel.vue'
import { healthCheck, loadConfigFromServer } from './services/api'

const toastRef = ref(null)
const activeTab = ref('recognition')
const showSettings = ref(false)
const isOnline = ref(true)
const historyData = ref(null)
const refreshHistory = ref(0)

const menuItems = [
  { id: 'recognition', name: '图片识别', icon: '🔍' },
  { id: 'text2image', name: '文生图', icon: '✏️' },
  { id: 'image2image', name: '图生图', icon: '🖼️' },
  { id: 'expand', name: '文字扩写', icon: '📝' }
]

const showToast = (message, type = 'success', duration = 2000) => {
  if (toastRef.value) {
    toastRef.value.showToast(message, type, duration)
  }
}

const checkHealth = async () => {
  try {
    await healthCheck()
    isOnline.value = true
    showToast('服务连接正常', 'success')
  } catch {
    isOnline.value = false
    showToast('无法连接到服务', 'error')
  }
}

const handleHistorySelect = ({ type, item }) => {
  historyData.value = { type, item }
}

const handleAddHistory = () => {
  historyData.value = null
  refreshHistory.value++
}

onMounted(async () => {
  await loadConfigFromServer()
  checkHealth()
})
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

html, body, #app {
  height: 100%;
  overflow: hidden;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
}

.app-container {
  height: 100%;
  display: flex;
  flex-direction: column;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
}

.app-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  box-shadow: 0 4px 20px rgba(102, 126, 234, 0.3);
  padding: 14px 24px;
  position: relative;
  z-index: 100;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.logo-section {
  display: flex;
  align-items: center;
  gap: 12px;
}

.logo-icon {
  font-size: 28px;
}

.logo-text {
  font-size: 20px;
  font-weight: 700;
  color: #fff;
  letter-spacing: 0.5px;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 16px;
}

.status-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 16px;
  border: none;
  border-radius: 20px;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
}

.status-btn.online {
  background: rgba(16, 185, 129, 0.2);
  color: #10b981;
}

.status-btn.offline {
  background: rgba(239, 68, 68, 0.2);
  color: #ef4444;
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}

.status-btn.online .status-dot {
  background: #10b981;
  box-shadow: 0 0 8px rgba(16, 185, 129, 0.6);
}

.status-btn.offline .status-dot {
  background: #ef4444;
  box-shadow: 0 0 8px rgba(239, 68, 68, 0.6);
}

.settings-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
  border: none;
  border-radius: 10px;
  background: rgba(255, 255, 255, 0.15);
  cursor: pointer;
  transition: all 0.3s ease;
}

.settings-btn:hover {
  background: rgba(255, 255, 255, 0.25);
  transform: scale(1.05);
}

.settings-icon {
  font-size: 20px;
}

.app-body {
  flex: 1;
  display: flex;
  overflow: hidden;
}

.sidebar {
  width: 190px;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  border-right: 1px solid rgba(0, 0, 0, 0.05);
  padding: 20px 0;
}

.nav-menu {
  display: flex;
  flex-direction: column;
  gap: 4px;
  padding: 0 12px;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 16px;
  border: none;
  border-radius: 12px;
  background: transparent;
  cursor: pointer;
  color: #555;
  font-size: 14px;
  font-weight: 500;
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
}

.nav-item:hover {
  background: rgba(102, 126, 234, 0.08);
  color: #667eea;
}

.nav-item.active {
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.15) 0%, rgba(118, 75, 162, 0.15) 100%);
  color: #667eea;
}

.nav-icon {
  font-size: 18px;
}

.nav-label {
  flex: 1;
  text-align: left;
}

.nav-indicator {
  position: absolute;
  left: 0;
  top: 50%;
  transform: translateY(-50%);
  width: 3px;
  height: 24px;
  background: linear-gradient(180deg, #667eea 0%, #764ba2 100%);
  border-radius: 0 3px 3px 0;
}

.main-content {
  flex: 1;
  overflow-y: auto;
  padding: 24px;
}

.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  backdrop-filter: blur(4px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  width: 85vw;
  max-width: 1000px;
  height: 85vh;
  background: #fff;
  border-radius: 20px;
  box-shadow: 0 25px 80px rgba(0, 0, 0, 0.25);
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 28px;
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
  border-bottom: 1px solid #e2e8f0;
}

.modal-header h3 {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  color: #1e293b;
}

.close-btn {
  width: 36px;
  height: 36px;
  border: none;
  border-radius: 50%;
  background: #e2e8f0;
  cursor: pointer;
  font-size: 22px;
  color: #64748b;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
}

.close-btn:hover {
  background: #cbd5e1;
  color: #334155;
}

.fade-slide-enter-active,
.fade-slide-leave-active {
  transition: all 0.35s ease;
}

.fade-slide-enter-from {
  opacity: 0;
  transform: translateX(20px);
}

.fade-slide-leave-to {
  opacity: 0;
  transform: translateX(-20px);
}

.modal-enter-active,
.modal-leave-active {
  transition: all 0.3s ease;
}

.modal-enter-from,
.modal-leave-to {
  opacity: 0;
  transform: scale(0.95);
}
</style>