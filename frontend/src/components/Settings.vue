<template>
  <div class="settings-container">
    <aside class="settings-sidebar">
      <button
        v-for="item in menuItems"
        :key="item.id"
        :class="['sidebar-item', { active: activeSection === item.id }]"
        @click="activeSection = item.id"
      >
        <span class="sidebar-icon">{{ item.icon }}</span>
        <span class="sidebar-label">{{ item.name }}</span>
        <span v-if="activeSection === item.id" class="sidebar-indicator"></span>
      </button>
    </aside>

    <main class="settings-content">
      <transition name="fade" mode="out-in">
        <div v-if="activeSection === 'platforms'" class="config-panel">
          <div class="panel-header">
            <h3 class="panel-title">🌐 AI 平台配置</h3>
            <button class="btn btn-primary btn-sm" @click="showAddPlatform = true">
              <span class="btn-icon">+</span>
              添加平台
            </button>
          </div>
          
          <div class="platform-table-wrapper">
            <table class="platform-table">
              <thead>
                <tr>
                  <th class="col-icon">平台</th>
                  <th class="col-name">名称</th>
                  <th class="col-model">模型名称</th>
                  <th class="col-actions">操作</th>
                </tr>
              </thead>
              <tbody>
                <tr 
                  v-for="platform in platforms" 
                  :key="platform.id"
                  :class="{ active: selectedPlatform === platform.id }"
                  @click="selectPlatform(platform.id)"
                >
                  <td class="col-icon">
                    <span class="platform-icon">{{ platform.icon }}</span>
                  </td>
                  <td class="col-name">{{ platform.name }}</td>
                  <td class="col-model">
                    <span class="model-name">{{ platform.model || '-' }}</span>
                  </td>
                  <td class="col-actions">
                    <div class="action-buttons">
                      <button 
                        class="action-btn edit-btn" 
                        @click.stop="editPlatform(platform)"
                        title="编辑"
                      >
                        ✏️
                      </button>
                      <button 
                        class="action-btn delete-btn" 
                        @click.stop="deletePlatform(platform.id)"
                        title="删除"
                      >
                        🗑️
                      </button>
                    </div>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>

          <div v-if="selectedPlatform" class="platform-detail">
            <div class="detail-header">
              <h4 class="detail-title">
                <span class="platform-icon">{{ getPlatform(selectedPlatform)?.icon }}</span>
                {{ getPlatform(selectedPlatform)?.name }} 详细配置
              </h4>
            </div>
            
            <div class="detail-content">
              <div class="form-row">
                <div class="form-group">
                  <label>API Key</label>
                  <div class="input-with-toggle">
                    <input 
                      :type="showApiKey ? 'text' : 'password'" 
                      :value="getPlatform(selectedPlatform)?.api_key || getPlatform(selectedPlatform)?.apiKey"
                      @input="updatePlatformField(selectedPlatform, 'api_key', $event.target.value)"
                      placeholder="您的 API Key"
                      class="api-key-input"
                    />
                    <button class="toggle-btn" @click="showApiKey = !showApiKey">
                      {{ showApiKey ? '隐藏' : '显示' }}
                    </button>
                  </div>
                </div>
                <div class="form-group">
                  <label>模型名称</label>
                  <input 
                    :value="getPlatform(selectedPlatform)?.model"
                    @input="updatePlatformField(selectedPlatform, 'model', $event.target.value)"
                    type="text" 
                    placeholder="模型名称"
                  />
                </div>
              </div>
              
              <div class="form-row">
                <div class="form-group">
                  <label>默认宽度</label>
                  <input 
                    :value="getPlatform(selectedPlatform)?.default_width || getPlatform(selectedPlatform)?.defaultWidth"
                    @input="updatePlatformField(selectedPlatform, 'default_width', parseInt($event.target.value) || 1024)"
                    type="number" 
                    min="256" 
                    max="2048"
                    placeholder="1024"
                  />
                </div>
                <div class="form-group">
                  <label>默认高度</label>
                  <input 
                    :value="getPlatform(selectedPlatform)?.default_height || getPlatform(selectedPlatform)?.defaultHeight"
                    @input="updatePlatformField(selectedPlatform, 'default_height', parseInt($event.target.value) || 1024)"
                    type="number" 
                    min="256" 
                    max="2048"
                    placeholder="1024"
                  />
                </div>
                <div class="form-group">
                  <label>生成强度</label>
                  <div class="range-wrapper">
                    <input 
                      :value="getPlatform(selectedPlatform)?.strength"
                      @input="updatePlatformField(selectedPlatform, 'strength', parseFloat($event.target.value))"
                      type="range" 
                      min="0" 
                      max="1" 
                      step="0.05" 
                    />
                    <span class="range-value">{{ (getPlatform(selectedPlatform)?.strength || 0.7).toFixed(2) }}</span>
                  </div>
                </div>
                <div class="form-group">
                  <label>最大长度</label>
                  <input 
                    :value="getPlatform(selectedPlatform)?.max_tokens || getPlatform(selectedPlatform)?.maxTokens"
                    @input="updatePlatformField(selectedPlatform, 'max_tokens', parseInt($event.target.value) || 2000)"
                    type="number" 
                    min="100" 
                    max="4000"
                    placeholder="2000"
                  />
                </div>
              </div>
            </div>
          </div>
        </div>

        <div v-else-if="activeSection === 'defaults'" class="config-panel">
          <h3 class="panel-title">⚙️ 默认设置</h3>
          
          <div class="config-section">
            <h4 class="section-title">默认平台</h4>
            <div class="defaults-grid">
              <div class="default-item">
                <label>图片识别</label>
                <select v-model="localDefaults.recognitionPlatform" class="select-input">
                  <option value="">请选择</option>
                  <option v-for="p in platforms" :key="p.id" :value="p.id">{{ p.name }}</option>
                </select>
              </div>
              <div class="default-item">
                <label>文生图</label>
                <select v-model="localDefaults.text2ImagePlatform" class="select-input">
                  <option value="">请选择</option>
                  <option v-for="p in platforms" :key="p.id" :value="p.id">{{ p.name }}</option>
                </select>
              </div>
              <div class="default-item">
                <label>图生图</label>
                <select v-model="localDefaults.image2ImagePlatform" class="select-input">
                  <option value="">请选择</option>
                  <option v-for="p in platforms" :key="p.id" :value="p.id">{{ p.name }}</option>
                </select>
              </div>
              <div class="default-item">
                <label>文字扩写</label>
                <select v-model="localDefaults.textExpandPlatform" class="select-input">
                  <option value="">请选择</option>
                  <option v-for="p in platforms" :key="p.id" :value="p.id">{{ p.name }}</option>
                </select>
              </div>
            </div>
          </div>

          <div class="config-section">
            <h4 class="section-title">其他设置</h4>
            <div class="form-row">
              <div class="form-group">
                <label>最大图片大小 (MB)</label>
                <input v-model.number="localDefaults.maxImageSize" type="number" min="1" max="50" />
              </div>
              <div class="form-group">
                <label>请求超时时间 (秒)</label>
                <input v-model.number="localDefaults.timeout" type="number" min="10" max="300" />
              </div>
            </div>
          </div>
        </div>

        <div v-else-if="activeSection === 'about'" class="config-panel">
          <h3 class="panel-title">ℹ️ 关于</h3>
          <div class="about-section">
            <div class="about-item">
              <span class="about-label">版本</span>
              <span class="about-value">1.0.0</span>
            </div>
            <div class="about-item">
              <span class="about-label">描述</span>
              <span class="about-value">AI 图像服务平台 - 支持多平台图片识别与生成</span>
            </div>
            <div class="about-item">
              <span class="about-label">支持平台</span>
              <span class="about-value">硅基流动、DeepSeek、火山引擎、自定义平台</span>
            </div>
          </div>
        </div>
      </transition>

      <div class="config-actions">
        <button class="btn btn-secondary" @click="resetConfig">
          <span class="btn-icon">↺</span>
          重置
        </button>
        <button class="btn btn-primary" @click="saveConfig">
          <span class="btn-icon">💾</span>
          保存配置
        </button>
      </div>
    </main>

    <teleport to="body">
      <transition name="modal">
        <div v-if="showAddPlatform" class="modal-overlay" @click.self="showAddPlatform = false">
          <div class="modal-content small">
            <div class="modal-header">
              <h3>{{ editingPlatform ? '编辑平台' : '添加新平台' }}</h3>
              <button class="close-btn" @click="closeModal">×</button>
            </div>
            <div class="modal-body">
              <div class="form-group">
                <label>平台名称</label>
                <input v-model="editForm.name" type="text" placeholder="例如：自定义平台" />
              </div>
              <div class="form-group">
                <label>平台标识</label>
                <input 
                  v-model="editForm.id" 
                  type="text" 
                  placeholder="例如：custom"
                  :disabled="editingPlatform"
                />
              </div>
              <div class="form-group">
                <label>平台图标</label>
                <div class="icon-picker">
                  <div class="icon-grid">
                    <button
                      v-for="icon in iconOptions"
                      :key="icon"
                      :class="['icon-btn', { active: editForm.icon === icon }]"
                      @click="editForm.icon = icon"
                      :title="icon"
                    >
                      {{ icon }}
                    </button>
                  </div>
                  <input 
                    v-model="editForm.icon" 
                    type="hidden" 
                  />
                </div>
              </div>
              <div class="form-group">
                <label>API 地址</label>
                <input v-model="editForm.api_url" type="text" placeholder="例如：https://api.example.com/v1" />
              </div>
              <div class="form-group">
                <label>API Key</label>
                <input v-model="editForm.api_key" type="text" placeholder="您的 API Key" />
              </div>
              <div class="form-group">
                <label>模型名称</label>
                <input v-model="editForm.model" type="text" placeholder="例如：gpt-4o-mini" />
              </div>
            </div>
            <div class="modal-footer">
              <button class="btn btn-secondary" @click="closeModal">取消</button>
              <button class="btn btn-primary" @click="savePlatform">
                {{ editingPlatform ? '保存' : '添加' }}
              </button>
            </div>
          </div>
        </div>
      </transition>
    </teleport>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { 
  savePlatform as apiSavePlatform, 
  deletePlatform as apiDeletePlatform, 
  saveDefault,
  loadConfigFromServer,
  getConfig 
} from '../services/api'

defineEmits(['close'])

const props = defineProps({
  showToast: {
    type: Function,
    default: (message, type = 'success', duration = 2000) => {
      console.log(message)
    }
  }
})

const activeSection = ref('platforms')
const selectedPlatform = ref('')
const showApiKey = ref(false)
const showAddPlatform = ref(false)
const editingPlatform = ref(null)
const isLoading = ref(false)

const editForm = reactive({
  name: '',
  id: '',
  icon: '✨',
  api_url: '',
  api_key: '',
  model: ''
})

const localDefaults = reactive({
  recognitionPlatform: '',
  text2ImagePlatform: '',
  image2ImagePlatform: '',
  textExpandPlatform: '',
  maxImageSize: 10,
  timeout: 60
})

const iconOptions = [
  '🤖', '🧬', '🌊', '🔥', '🖥️', '☁️', '⚡', '✨', 
  '🌟', '🚀', '💡', '🎨', '🖼️', '📷', '🔍', '🤯',
  '🦾', '💻', '📡', '🌐', '🔮', '🧪', '⚙️', '🔧'
]

const menuItems = [
  { id: 'platforms', name: '平台配置', icon: '🌐' },
  { id: 'defaults', name: '默认设置', icon: '⚙️' },
  { id: 'about', name: '关于', icon: 'ℹ️' }
]

const platforms = computed(() => {
  const config = getConfig()
  return config.platforms || []
})

const getPlatform = (platformId) => {
  return platforms.value.find(p => p.id === platformId)
}

const updatePlatformField = (platformId, field, value) => {
  const config = getConfig()
  const platform = config.platforms.find(p => p.id === platformId)
  if (platform) {
    platform[field] = value
  }
}

const selectPlatform = (platformId) => {
  selectedPlatform.value = platformId
  showApiKey.value = false
}

const editPlatform = (platform) => {
  editingPlatform.value = platform
  editForm.name = platform.name
  editForm.id = platform.id
  editForm.icon = platform.icon
  editForm.api_url = platform.api_url || platform.apiUrl || ''
  editForm.api_key = platform.api_key || platform.apiKey || ''
  editForm.model = platform.model || ''
  showAddPlatform.value = true
}

const closeModal = () => {
  showAddPlatform.value = false
  editingPlatform.value = null
  editForm.name = ''
  editForm.id = ''
  editForm.icon = '✨'
  editForm.api_url = ''
  editForm.api_key = ''
  editForm.model = ''
}

const savePlatform = async () => {
  if (!editForm.name) {
    props.showToast('请填写平台名称', 'warning')
    return
  }
  
  if (!editingPlatform.value && !editForm.id) {
    props.showToast('请填写平台标识', 'warning')
    return
  }
  
  isLoading.value = true
  try {
    const platformData = {
      id: editForm.id,
      name: editForm.name,
      icon: editForm.icon,
      api_url: editForm.api_url || '',
      api_key: editForm.api_key || '',
      model: editForm.model || '',
      default_width: 1024,
      default_height: 1024,
      strength: 0.7,
      max_tokens: 2000
    }

    if (editingPlatform.value) {
      Object.assign(platformData, {
        default_width: editingPlatform.value.default_width || editingPlatform.value.defaultWidth || 1024,
        default_height: editingPlatform.value.default_height || editingPlatform.value.defaultHeight || 1024,
        strength: editingPlatform.value.strength || 0.7,
        max_tokens: editingPlatform.value.max_tokens || editingPlatform.value.maxTokens || 2000
      })
    }

    const response = await apiSavePlatform(platformData)
    if (response.success) {
      await loadConfigFromServer()
      selectedPlatform.value = editForm.id
      props.showToast(editingPlatform.value ? '平台已更新' : '平台已添加', 'success')
    } else {
      props.showToast('保存失败', 'error')
    }
  } catch (error) {
    props.showToast('保存失败: ' + error.message, 'error')
  } finally {
    isLoading.value = false
    closeModal()
  }
}

const deletePlatform = async (platformId) => {
  isLoading.value = true
  try {
    const response = await apiDeletePlatform(platformId)
    if (response.success) {
      if (selectedPlatform.value === platformId) {
        const config = getConfig()
        selectedPlatform.value = config.platforms[0]?.id || ''
      }
      props.showToast('平台已删除', 'info')
    } else {
      props.showToast('删除失败', 'error')
    }
  } catch (error) {
    props.showToast('删除失败: ' + error.message, 'error')
  } finally {
    isLoading.value = false
  }
}

const resetConfig = async () => {
  isLoading.value = true
  try {
    await loadConfigFromServer()
    const config = getConfig()
    selectedPlatform.value = config.platforms[0]?.id || ''
    loadDefaults()
    props.showToast('配置已重置', 'info')
  } catch (error) {
    props.showToast('重置失败: ' + error.message, 'error')
  } finally {
    isLoading.value = false
  }
}

const loadDefaults = () => {
  const config = getConfig()
  Object.assign(localDefaults, config.defaults)
}

const saveConfig = async () => {
  isLoading.value = true
  try {
    const savePromises = Object.entries(localDefaults).map(([key, value]) => {
      return saveDefault(key, String(value))
    })
    
    await Promise.all(savePromises)
    await loadConfigFromServer()
    props.showToast('配置已保存', 'success')
  } catch (error) {
    props.showToast('保存失败: ' + error.message, 'error')
  } finally {
    isLoading.value = false
  }
}

onMounted(async () => {
  isLoading.value = true
  try {
    await loadConfigFromServer()
    const config = getConfig()
    selectedPlatform.value = config.platforms[0]?.id || ''
    loadDefaults()
  } catch (error) {
    console.warn('Failed to load config:', error)
  } finally {
    isLoading.value = false
  }
})
</script>

<style scoped>
.settings-container {
  flex: 1;
  display: flex;
  overflow: hidden;
}

.settings-sidebar {
  width: 190px;
  background: linear-gradient(180deg, #f8fafc 0%, #f1f5f9 100%);
  border-right: 1px solid #e2e8f0;
  padding: 20px 0;
}

.sidebar-item {
  display: flex;
  align-items: center;
  gap: 10px;
  width: 100%;
  padding: 14px 20px;
  border: none;
  background: transparent;
  cursor: pointer;
  color: #64748b;
  font-size: 14px;
  font-weight: 500;
  transition: all 0.3s ease;
  text-align: left;
  position: relative;
}

.sidebar-item:hover {
  background: #e2e8f0;
  color: #334155;
}

.sidebar-item.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.sidebar-icon {
  font-size: 18px;
}

.sidebar-label {
  flex: 1;
}

.sidebar-indicator {
  position: absolute;
  right: 0;
  top: 50%;
  transform: translateY(-50%);
  width: 3px;
  height: 20px;
  background: #fff;
  border-radius: 3px 0 0 3px;
}

.settings-content {
  flex: 1;
  padding: 30px;
  overflow-y: auto;
  background: #f8fafc;
}

.config-panel {
  background: white;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.panel-title {
  font-size: 18px;
  font-weight: 600;
  color: #1e293b;
  margin: 0;
}

.btn {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.btn-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}

.btn-secondary {
  background: #e2e8f0;
  color: #64748b;
}

.btn-secondary:hover {
  background: #cbd5e1;
}

.btn-sm {
  padding: 6px 14px;
  font-size: 13px;
}

.btn-icon {
  font-size: 14px;
}

.platform-table-wrapper {
  overflow-x: auto;
  margin-bottom: 20px;
}

.platform-table {
  width: 100%;
  border-collapse: collapse;
}

.platform-table th,
.platform-table td {
  padding: 12px 16px;
  text-align: left;
  border-bottom: 1px solid #e2e8f0;
}

.platform-table th {
  background: #f8fafc;
  font-weight: 600;
  color: #64748b;
  font-size: 13px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.platform-table tbody tr {
  transition: background 0.2s ease;
}

.platform-table tbody tr:hover {
  background: #f8fafc;
}

.platform-table tbody tr.active {
  background: #eef2ff;
}

.col-icon {
  width: 60px;
}

.platform-icon {
  font-size: 24px;
}

.col-name {
  min-width: 120px;
}

.col-model {
  min-width: 180px;
}

.model-name {
  display: inline-block;
  padding: 4px 10px;
  background: #f1f5f9;
  border-radius: 4px;
  font-size: 12px;
  color: #475569;
}

.col-actions {
  width: 100px;
}

.action-buttons {
  display: flex;
  gap: 8px;
}

.action-btn {
  width: 32px;
  height: 32px;
  border: none;
  border-radius: 6px;
  background: #f1f5f9;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
  justify-content: center;
}

.action-btn:hover {
  background: #e2e8f0;
}

.delete-btn:hover {
  background: #fee2e2;
  color: #dc2626;
}

.platform-detail {
  background: #f8fafc;
  border-radius: 8px;
  padding: 20px;
  margin-top: 20px;
}

.detail-header {
  margin-bottom: 16px;
}

.detail-title {
  font-size: 16px;
  font-weight: 600;
  color: #1e293b;
  margin: 0;
  display: flex;
  align-items: center;
  gap: 8px;
}

.detail-content {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.form-row {
  display: flex;
  gap: 16px;
  flex-wrap: wrap;
}

.form-group {
  flex: 1;
  min-width: 200px;
}

.form-group label {
  display: block;
  font-size: 13px;
  font-weight: 500;
  color: #475569;
  margin-bottom: 6px;
}

.form-group input {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #e2e8f0;
  border-radius: 6px;
  font-size: 14px;
  transition: border-color 0.2s ease;
}

.form-group input:focus {
  outline: none;
  border-color: #667eea;
}

.form-group input:disabled {
  background: #f1f5f9;
  color: #94a3b8;
}

.input-with-toggle {
  display: flex;
  gap: 8px;
}

.input-with-toggle input {
  flex: 1;
}

.toggle-btn {
  padding: 10px 16px;
  border: 1px solid #e2e8f0;
  border-radius: 6px;
  background: white;
  color: #64748b;
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.toggle-btn:hover {
  background: #f8fafc;
}

.api-key-input {
  font-family: monospace;
}

.range-wrapper {
  display: flex;
  align-items: center;
  gap: 12px;
}

.range-wrapper input[type="range"] {
  flex: 1;
  height: 6px;
}

.range-value {
  width: 50px;
  text-align: right;
  font-size: 14px;
  color: #64748b;
  font-family: monospace;
}

.config-section {
  margin-bottom: 24px;
}

.section-title {
  font-size: 14px;
  font-weight: 600;
  color: #334155;
  margin: 0 0 16px 0;
}

.defaults-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 16px;
}

.default-item {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.default-item label {
  font-size: 13px;
  font-weight: 500;
  color: #475569;
}

.select-input {
  padding: 10px 12px;
  border: 1px solid #e2e8f0;
  border-radius: 6px;
  font-size: 14px;
  background: white;
  cursor: pointer;
  transition: border-color 0.2s ease;
}

.select-input:focus {
  outline: none;
  border-color: #667eea;
}

.about-section {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.about-item {
  display: flex;
  gap: 16px;
}

.about-label {
  width: 100px;
  font-size: 14px;
  color: #64748b;
  font-weight: 500;
}

.about-value {
  flex: 1;
  font-size: 14px;
  color: #334155;
}

.config-actions {
  display: flex;
  gap: 12px;
  margin-top: 24px;
  justify-content: flex-end;
}

.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  border-radius: 12px;
  width: 90%;
  max-width: 500px;
  max-height: 85vh;
  overflow: hidden;
}

.modal-content.small {
  max-width: 450px;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  border-bottom: 1px solid #e2e8f0;
}

.modal-header h3 {
  margin: 0;
  font-size: 16px;
  font-weight: 600;
  color: #1e293b;
}

.close-btn {
  width: 28px;
  height: 28px;
  border: none;
  background: #f1f5f9;
  border-radius: 6px;
  font-size: 18px;
  cursor: pointer;
  color: #64748b;
  display: flex;
  align-items: center;
  justify-content: center;
}

.close-btn:hover {
  background: #e2e8f0;
}

.modal-body {
  padding: 20px;
  max-height: 60vh;
  overflow-y: auto;
}

.modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  padding: 16px 20px;
  border-top: 1px solid #e2e8f0;
}

.icon-picker {
  margin-top: 8px;
}

.icon-grid {
  display: grid;
  grid-template-columns: repeat(8, 1fr);
  gap: 8px;
}

.icon-btn {
  width: 36px;
  height: 36px;
  border: 2px solid #e2e8f0;
  border-radius: 6px;
  background: white;
  font-size: 18px;
  cursor: pointer;
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
  justify-content: center;
}

.icon-btn:hover {
  border-color: #667eea;
  background: #f8fafc;
}

.icon-btn.active {
  border-color: #667eea;
  background: #eef2ff;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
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

@media (max-width: 768px) {
  .settings-container {
    flex-direction: column;
  }
  
  .settings-sidebar {
    width: 100%;
    border-right: none;
    border-bottom: 1px solid #e2e8f0;
  }
  
  .sidebar-item {
    justify-content: center;
  }
  
  .settings-content {
    padding: 20px;
  }
  
  .platform-table-wrapper {
    overflow-x: auto;
  }
  
  .form-row {
    flex-direction: column;
  }
  
  .defaults-grid {
    grid-template-columns: 1fr;
  }
}
</style>