# 慧眼识图 - VisionAI Studio

基于 AI 的图片识别与生成平台，支持图片描述、文本生成图片、图片风格转换等功能。

## ✨ 功能特性

- **图片识别** - 使用 AI 模型分析图片内容，生成详细描述
- **文本生成图片** - 根据文字描述生成高质量图片
- **图生图** - 基于现有图片进行风格转换或创意修改
- **文字扩写** - 将简短文本扩展为丰富内容
- **多平台支持** - 支持本地 Ollama 模型和外部 API

## 🛠️ 技术栈

### 后端

- Python 3.11+
- FastAPI
- Uvicorn
- Ollama Python SDK
- SQLite

### 前端

- Vue 3
- Vite
- Element Plus
- Axios

## 🚀 快速开始

### 环境要求

- Python 3.11+
- Node.js 20+
- Ollama（本地模型支持）

### 一键启动

1. **首次使用**，运行环境搭建脚本：
   ```bash
   # Windows
   setup.bat
   ```
2. **启动服务**：
   ```bash
   # Windows
   start.bat
   ```
3. **访问应用**：
   - 前端：<http://localhost:5173>
   - 后端 API：<http://localhost:8081>
4. **停止服务**：
   ```bash
   # Windows
   stop.bat
   ```

### 手动启动（可选）

**后端启动：**

```bash
cd image-recognition
.venv\Scripts\python.exe -m uvicorn src.main:app --host 0.0.0.0 --port 8081
```

**前端启动：**

```bash
cd frontend
npm run dev
```

## 📁 项目结构

```
agent-image/
├── image-recognition/          # 后端服务
│   ├── src/                    # 源代码
│   │   ├── main.py             # 主入口
│   │   ├── image_processor.py  # 图片处理核心
│   │   └── config_manager.py   # 配置管理
│   ├── config.db               # SQLite 数据库
│   └── requirements.txt        # 依赖清单
├── frontend/                   # 前端应用
│   ├── src/                    # 源代码
│   │   ├── components/         # Vue 组件
│   │   ├── services/           # API 服务
│   │   ├── App.vue             # 主应用组件
│   │   └── main.js             # 入口文件
│   ├── dist/                   # 构建产物
│   ├── index.html              # HTML 模板
│   ├── package.json            # 依赖配置
│   └── vite.config.js          # Vite 配置
├── start.bat                   # 一键启动脚本
├── stop.bat                    # 一键停止脚本
├── setup.bat                   # 环境搭建脚本
└── README.md                   # 项目文档
```

## 🔌 API 接口

### 图片识别

```
POST /api/analyze
Content-Type: multipart/form-data

参数：
- file: 图片文件
- prompt: 提示词（可选，默认：描述这张图片的内容）
```

### 文本生成图片

```
POST /api/generate/text2image
Content-Type: application/json

参数：
{
  "prompt": "图片描述",
  "model": "模型名称",
  "width": 1024,
  "height": 1024
}
```

### 图生图

```
POST /api/generate/image2image
Content-Type: multipart/form-data

参数：
- file: 原始图片
- prompt: 风格描述
- model: 模型名称
- width/height: 输出尺寸
- strength: 风格强度 (0-1)
```

### 文字扩写

```
POST /api/text/expand
Content-Type: application/json

参数：
{
  "text": "原始文本",
  "model": "模型名称",
  "maxTokens": 1000,
  "ratio": 2
}
```

### 健康检查

```
GET /api/health
```

## ⚙️ 配置说明

### 默认模型

项目默认使用 Ollama 本地模型：

- **图片识别**: moondream
- **图片生成**: flux-schnell
- **文字扩写**: qwen2:7b

### 添加外部平台

在前端设置页面可以添加外部 API 平台（如 OpenAI、Stability AI 等），需要配置：

- API 地址
- API Key（如需要）
- 默认模型名称

## 📝 开发说明

### 安装依赖

**后端：**

```bash
pip install -r image-recognition/requirements.txt
```

**前端：**

```bash
cd frontend
npm install
```

### 构建生产版本

```bash
cd frontend
npm run build
```

## 📄 许可证

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

***

**项目名称**: 慧眼识图 (VisionAI Studio)
**版本**: 1.0.0
