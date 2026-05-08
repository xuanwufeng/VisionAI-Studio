const HISTORY_KEY = 'ai-image-history'

const defaultHistory = {
  recognition: [],
  text2image: [],
  image2image: [],
  expand: []
}

export const getHistory = (type) => {
  try {
    const saved = localStorage.getItem(HISTORY_KEY)
    if (saved) {
      const parsed = JSON.parse(saved)
      return parsed[type] || []
    }
  } catch {
    console.warn('Failed to load history')
  }
  return defaultHistory[type] || []
}

export const addHistory = (type, item) => {
  try {
    const saved = localStorage.getItem(HISTORY_KEY)
    const history = saved ? JSON.parse(saved) : { ...defaultHistory }
    
    const newItem = {
      id: Date.now(),
      ...item,
      createdAt: new Date().toISOString()
    }
    
    history[type] = [newItem, ...history[type]].slice(0, 50)
    localStorage.setItem(HISTORY_KEY, JSON.stringify(history))
    
    return newItem
  } catch (error) {
    console.warn('Failed to save history:', error)
    return null
  }
}

export const clearHistory = (type) => {
  try {
    const saved = localStorage.getItem(HISTORY_KEY)
    const history = saved ? JSON.parse(saved) : { ...defaultHistory }
    
    history[type] = []
    localStorage.setItem(HISTORY_KEY, JSON.stringify(history))
    return true
  } catch (error) {
    console.warn('Failed to clear history:', error)
    return false
  }
}

export const removeHistoryItem = (type, id) => {
  try {
    const saved = localStorage.getItem(HISTORY_KEY)
    const history = saved ? JSON.parse(saved) : { ...defaultHistory }
    
    history[type] = history[type].filter(item => item.id !== id)
    localStorage.setItem(HISTORY_KEY, JSON.stringify(history))
    return true
  } catch (error) {
    console.warn('Failed to remove history item:', error)
    return false
  }
}