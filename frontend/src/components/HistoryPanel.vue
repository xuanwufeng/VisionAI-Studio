<template>
  <aside class="history-panel">
    <div class="history-header">
      <h3 class="history-title">📋 历史记录</h3>
      <button 
        v-if="currentHistory.length > 0"
        class="clear-btn" 
        @click="handleClear"
        title="清空历史"
      >
        ✕
      </button>
    </div>
    
    <div class="history-tabs">
      <div
        v-for="tab in historyTabs"
        :key="tab.id"
        :class="['history-tab', { active: activeHistoryTab === tab.id }]"
      >
        <span class="tab-icon">{{ tab.icon }}</span>
        <span class="tab-count">{{ getHistoryCount(tab.id) }}</span>
      </div>
    </div>
    
    <div class="history-list">
      <div v-if="currentHistory.length === 0" class="empty-state">
        <span class="empty-icon">📭</span>
        <p class="empty-text">暂无历史记录</p>
      </div>
      
      <div
        v-for="item in currentHistory"
        :key="item.id"
        class="history-item"
        @click="handleSelect(item)"
      >
        <div v-if="item.image" class="history-preview">
          <img :src="item.image" class="preview-image" />
        </div>
        <div v-else class="history-preview placeholder">
          <span class="preview-icon">{{ getPreviewIcon(activeHistoryTab) }}</span>
        </div>
        
        <div class="history-content">
          <div class="history-title-text">
            {{ getPreviewTitle(item) }}
          </div>
          <div class="history-time">
            {{ formatTime(item.createdAt) }}
          </div>
        </div>
        
        <button 
          class="delete-item-btn" 
          @click.stop="handleDelete(item.id)"
          title="删除此记录"
        >
          ✕
        </button>
      </div>
    </div>
  </aside>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { getHistory, clearHistory, removeHistoryItem } from '../services/history'

const props = defineProps({
  activeTab: {
    type: String,
    default: 'recognition'
  },
  refreshTrigger: {
    type: Number,
    default: 0
  }
})

const emit = defineEmits(['select'])

const activeHistoryTab = ref(props.activeTab)

const historyTabs = [
  { id: 'recognition', icon: '🔍' },
  { id: 'text2image', icon: '✏️' },
  { id: 'image2image', icon: '🖼️' },
  { id: 'expand', icon: '📝' }
]

const historyData = ref({
  recognition: [],
  text2image: [],
  image2image: [],
  expand: []
})

const loadHistory = () => {
  historyTabs.forEach(tab => {
    historyData.value[tab.id] = getHistory(tab.id)
  })
}

const currentHistory = computed(() => {
  return historyData.value[activeHistoryTab.value] || []
})

const getHistoryCount = (type) => {
  return historyData.value[type]?.length || 0
}

const getPreviewIcon = (type) => {
  const icons = {
    recognition: '🔍',
    text2image: '🖼️',
    image2image: '🔄',
    expand: '📝'
  }
  return icons[type] || '📄'
}

const getPreviewTitle = (item) => {
  if (item.prompt) {
    return item.prompt.length > 30 ? item.prompt.substring(0, 30) + '...' : item.prompt
  }
  if (item.text) {
    return item.text.length > 30 ? item.text.substring(0, 30) + '...' : item.text
  }
  if (item.result) {
    return item.result.length > 30 ? item.result.substring(0, 30) + '...' : item.result
  }
  return '历史记录'
}

const formatTime = (isoString) => {
  const date = new Date(isoString)
  const now = new Date()
  const diff = now - date
  
  if (diff < 60000) {
    return '刚刚'
  } else if (diff < 3600000) {
    return `${Math.floor(diff / 60000)} 分钟前`
  } else if (diff < 86400000) {
    return `${Math.floor(diff / 3600000)} 小时前`
  } else {
    return date.toLocaleDateString('zh-CN')
  }
}

const handleSelect = (item) => {
  emit('select', { type: activeHistoryTab.value, item })
}

const handleDelete = (id) => {
  removeHistoryItem(activeHistoryTab.value, id)
  loadHistory()
}

const handleClear = () => {
  if (confirm('确定要清空所有历史记录吗？')) {
    clearHistory(activeHistoryTab.value)
    loadHistory()
  }
}

watch(() => props.activeTab, (newTab) => {
  activeHistoryTab.value = newTab
  loadHistory()
})

watch(() => props.refreshTrigger, () => {
  loadHistory()
})

loadHistory()
</script>

<style scoped>
.history-panel {
  width: 280px;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  border-right: 1px solid rgba(0, 0, 0, 0.05);
  display: flex;
  flex-direction: column;
}

.history-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  border-bottom: 1px solid #f1f5f9;
}

.history-title {
  font-size: 15px;
  font-weight: 600;
  color: #1e293b;
  margin: 0;
}

.clear-btn {
  width: 20px;
  height: 20px;
  border: none;
  border-radius: 6px;
  background: #f1f5f9;
  color: #64748b;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.clear-btn:hover {
  background: #e2e8f0;
  color: #dc2626;
}

.history-tabs {
  display: flex;
  gap: 4px;
  padding: 12px 12px;
  border-bottom: 1px solid #f1f5f9;
}

.history-tab {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  padding: 10px 8px;
  border-radius: 10px;
  background: transparent;
  font-size: 16px;
}

.history-tab.active {
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
}

.tab-icon {
  font-size: 18px;
}

.tab-count {
  font-size: 11px;
  color: #64748b;
  background: #f1f5f9;
  padding: 2px 8px;
  border-radius: 10px;
}

.history-tab.active .tab-count {
  background: rgba(102, 126, 234, 0.2);
  color: #667eea;
}

.history-list {
  flex: 1;
  overflow-y: auto;
  padding: 12px;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px 20px;
}

.empty-icon {
  font-size: 48px;
  margin-bottom: 12px;
}

.empty-text {
  color: #94a3b8;
  font-size: 14px;
}

.history-item {
  display: flex;
  gap: 12px;
  padding: 12px;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.2s ease;
  margin-bottom: 8px;
  position: relative;
  background: #fafafa;
}

.history-item:hover {
  background: #f1f5f9;
  transform: translateX(4px);
}

.history-preview {
  width: 56px;
  height: 56px;
  border-radius: 8px;
  overflow: hidden;
  flex-shrink: 0;
  background: #e2e8f0;
}

.history-preview.placeholder {
  display: flex;
  align-items: center;
  justify-content: center;
}

.preview-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.preview-icon {
  font-size: 24px;
}

.history-content {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.history-title-text {
  font-size: 13px;
  font-weight: 500;
  color: #1e293b;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.history-time {
  font-size: 11px;
  color: #94a3b8;
  margin-top: 4px;
}

.delete-item-btn {
  position: absolute;
  right: 8px;
  top: 8px;
  width: 22px;
  height: 22px;
  border: none;
  border-radius: 4px;
  background: transparent;
  color: #cbd5e1;
  font-size: 12px;
  cursor: pointer;
  opacity: 0;
  transition: all 0.2s ease;
}

.history-item:hover .delete-item-btn {
  opacity: 1;
}

.delete-item-btn:hover {
  background: #ef4444;
  color: white;
}
</style>