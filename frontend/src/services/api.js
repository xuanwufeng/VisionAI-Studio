import axios from 'axios'

let currentConfig = {
  platforms: [],
  defaults: {
    recognitionPlatform: '',
    text2ImagePlatform: '',
    image2ImagePlatform: '',
    textExpandPlatform: '',
    maxImageSize: 10,
    timeout: 300
  }
}

const localApi = axios.create({
  baseURL: '/api',
  timeout: 300000
})

localApi.interceptors.response.use(
  response => response,
  error => {
    console.error('API Error:', error)
    const message = error.response?.data?.message || error.message || '请求失败'
    return Promise.reject(new Error(message))
  }
)

export const loadConfigFromServer = async () => {
  try {
    const [platformsResponse, defaultsResponse] = await Promise.all([
      localApi.get('/config/platforms'),
      localApi.get('/config/defaults')
    ])
    
    if (platformsResponse.data.success) {
      currentConfig.platforms = platformsResponse.data.data || []
    }
    
    if (defaultsResponse.data.success) {
      currentConfig.defaults = { ...currentConfig.defaults, ...defaultsResponse.data.data }
    }
    
    console.log('Config loaded from server:', currentConfig)
    return currentConfig
  } catch (error) {
    console.warn('Failed to load config from server, using local storage:', error)
    loadConfigFromLocal()
    return currentConfig
  }
}

const loadConfigFromLocal = () => {
  try {
    const saved = localStorage.getItem('ai-image-config')
    if (saved) {
      const parsed = JSON.parse(saved)
      currentConfig.platforms = parsed.platforms || currentConfig.platforms
      currentConfig.defaults = { ...currentConfig.defaults, ...parsed.defaults }
    }
  } catch {
    console.warn('Failed to load config from local storage')
  }
}

export const getPlatformConfig = (platformId) => {
  return currentConfig.platforms.find(p => p.id === platformId)
}

export const getDefaultPlatform = (serviceType) => {
  const platformId = currentConfig.defaults[`${serviceType}Platform`]
  return getPlatformConfig(platformId)
}

const createApi = (platformConfig) => {
  if (!platformConfig) {
    console.warn('No platform config provided')
    return axios.create({ timeout: currentConfig.defaults.timeout * 1000 })
  }
  
  const headers = {}
  if (platformConfig.api_key) {
    headers['Authorization'] = `Bearer ${platformConfig.api_key}`
  }
  
  return axios.create({
    baseURL: platformConfig.api_url || '/api',
    timeout: (platformConfig.timeout || currentConfig.defaults.timeout) * 1000,
    headers
  })
}

export const analyzeImage = async (file, prompt = '描述这张图片的内容', platformId = null) => {
  const platformConfig = platformId ? getPlatformConfig(platformId) : getDefaultPlatform('recognition')
  const api = platformConfig ? createApi(platformConfig) : localApi
  
  const formData = new FormData()
  formData.append('file', file)
  formData.append('prompt', prompt)
  
  const response = await api.post('/analyze', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  })
  return response.data
}

export const textToImage = async (prompt, options = {}, platformId = null) => {
  const platformConfig = platformId ? getPlatformConfig(platformId) : getDefaultPlatform('text2Image')
  const api = platformConfig ? createApi(platformConfig) : localApi
  
  const defaultWidth = platformConfig?.default_width || platformConfig?.defaultWidth || 1024
  const defaultHeight = platformConfig?.default_height || platformConfig?.defaultHeight || 1024
  const model = platformConfig?.model || ''
  
  const url = platformConfig?.api_url ? '' : '/generate/text2image'
  
  const response = await api.post(url, {
    prompt,
    model,
    width: options.width || defaultWidth,
    height: options.height || defaultHeight,
    ...options
  })
  return response.data
}

export const imageToImage = async (file, prompt, options = {}, platformId = null) => {
  const platformConfig = platformId ? getPlatformConfig(platformId) : getDefaultPlatform('image2Image')
  const api = platformConfig ? createApi(platformConfig) : localApi
  
  const defaultWidth = platformConfig?.default_width || platformConfig?.defaultWidth || 1024
  const defaultHeight = platformConfig?.default_height || platformConfig?.defaultHeight || 1024
  const strength = platformConfig?.strength || 0.7
  const model = platformConfig?.model || ''
  
  const width = options.width || defaultWidth
  const height = options.height || defaultHeight
  
  if (platformConfig?.api_url) {
    const imageBase64 = await fileToBase64(file)
    const mimeType = file.type || 'image/png'
    
    const requestBody = {
      model,
      prompt: prompt || 'image variation',
      image: `data:${mimeType};base64,${imageBase64}`,
      image_size: `${width}x${height}`,
      num_inference_steps: options.steps || 20,
      guidance_scale: options.guidanceScale || 7.5,
      strength: options.strength ?? strength
    }
    
    const response = await api.post('', requestBody)
    return response.data
  } else {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('prompt', prompt)
    formData.append('model', model)
    formData.append('width', width)
    formData.append('height', height)
    formData.append('strength', options.strength ?? strength)
    
    Object.entries(options).forEach(([key, value]) => {
      if (!['width', 'height', 'strength'].includes(key)) {
        formData.append(key, value)
      }
    })
    
    const response = await api.post('/generate/image2image', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    return response.data
  }
}

const fileToBase64 = (file) => {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.onload = () => {
      const result = reader.result
      const base64 = result.split(',')[1]
      resolve(base64)
    }
    reader.onerror = reject
    reader.readAsDataURL(file)
  })
}

export const expandText = async (text, options = {}, platformId = null) => {
  const platformConfig = platformId ? getPlatformConfig(platformId) : getDefaultPlatform('textExpand')
  const api = platformConfig ? createApi(platformConfig) : localApi
  
  const model = platformConfig?.model || ''
  const maxTokens = platformConfig?.max_tokens || platformConfig?.maxTokens || 1000
  
  const ratio = options.ratio || 2
  const targetLength = Math.floor(text.length * ratio)
  
  let url = ''
  let requestBody = null
  
  if (platformConfig?.api_url) {
    const expandPrompt = `基于以下文本，将其扩写至大约 ${targetLength} 字，保持原意不变并增加丰富细节：\n\n${text}\n\n扩写结果：`
    
    requestBody = {
      model,
      messages: [
        {
          role: 'user',
          content: expandPrompt
        }
      ],
      max_tokens: options.maxLength || maxTokens,
      temperature: 0.7
    }
  } else {
    url = '/text/expand'
    requestBody = {
      text,
      model,
      maxTokens: options.maxLength || maxTokens,
      ratio: ratio,
      ...options
    }
  }
  
  const response = await api.post(url, requestBody)
  return response.data
}

export const healthCheck = async (platformId = null) => {
  const platformConfig = platformId ? getPlatformConfig(platformId) : null
  const api = platformConfig ? createApi(platformConfig) : localApi
  
  const response = await api.get('/health')
  return response.data
}

export const savePlatform = async (platform) => {
  const response = await localApi.post('/config/platforms', platform)
  if (response.data.success) {
    await loadConfigFromServer()
  }
  return response.data
}

export const deletePlatform = async (platformId) => {
  const response = await localApi.delete(`/config/platforms/${platformId}`)
  if (response.data.success) {
    await loadConfigFromServer()
  }
  return response.data
}

export const saveDefault = async (key, value) => {
  const response = await localApi.post('/config/defaults', { key, value })
  if (response.data.success) {
    await loadConfigFromServer()
  }
  return response.data
}

export const exportConfig = async () => {
  const response = await localApi.get('/config/export')
  return response.data
}

export const importConfig = async (config) => {
  const response = await localApi.post('/config/import', config)
  if (response.data.success) {
    await loadConfigFromServer()
  }
  return response.data
}

export const getConfig = () => ({ ...currentConfig })

export default localApi