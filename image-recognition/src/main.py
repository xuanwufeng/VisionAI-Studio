from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from .image_processor import ImageProcessor
from .config_manager import config_manager
import os

app = FastAPI(title="图片识别服务", description="使用 AI 模型进行图片识别和生成")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

processor = ImageProcessor(model='moondream')

class AnalysisRequest(BaseModel):
    prompt: str = '描述这张图片的内容'

class AnalysisResponse(BaseModel):
    result: str
    model: str = 'moondream'

class TextToImageRequest(BaseModel):
    prompt: str
    model: str = 'flux-schnell'
    width: int = 1024
    height: int = 1024

class TextToImageResponse(BaseModel):
    image: str = None
    url: str = None
    model: str

class ImageToImageRequest(BaseModel):
    prompt: str
    model: str = 'flux-schnell'
    width: int = 1024
    height: int = 1024
    strength: float = 0.7

class TextExpandRequest(BaseModel):
    text: str
    model: str = 'qwen2:7b'
    maxTokens: int = 1000
    ratio: int = 2

class TextExpandResponse(BaseModel):
    result: str
    model: str

class PlatformRequest(BaseModel):
    id: str
    name: str
    icon: str
    api_url: str = None
    api_key: str = None
    model: str = None
    default_width: int = 1024
    default_height: int = 1024
    strength: float = 0.7
    max_tokens: int = 2000

class DefaultRequest(BaseModel):
    key: str
    value: str

@app.post("/api/analyze", response_model=AnalysisResponse)
async def analyze_image(file: UploadFile = File(...), prompt: str = '描述这张图片的内容'):
    if not file.filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
        raise HTTPException(status_code=400, detail="不支持的图片格式")
    
    try:
        image_bytes = await file.read()
        result = processor.analyze_image_bytes(image_bytes, prompt)
        return {"result": result, "model": processor.model}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"分析失败: {str(e)}")

@app.post("/api/analyze/custom", response_model=AnalysisResponse)
async def analyze_image_custom(request: AnalysisRequest, file: UploadFile = File(...)):
    if not file.filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
        raise HTTPException(status_code=400, detail="不支持的图片格式")
    
    try:
        image_bytes = await file.read()
        result = processor.analyze_image_bytes(image_bytes, request.prompt)
        return {"result": result, "model": processor.model}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"分析失败: {str(e)}")

@app.post("/api/generate/text2image", response_model=TextToImageResponse)
async def text_to_image(request: TextToImageRequest):
    try:
        result = processor.generate_image(request.prompt, request.model, request.width, request.height)
        return {"image": result, "model": request.model}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"图片生成失败: {str(e)}")

@app.post("/api/generate/image2image", response_model=TextToImageResponse)
async def image_to_image(file: UploadFile = File(...), prompt: str = '', model: str = 'flux-schnell', 
                        width: int = 1024, height: int = 1024, strength: float = 0.7):
    if not file.filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp')):
        raise HTTPException(status_code=400, detail="不支持的图片格式")
    
    try:
        image_bytes = await file.read()
        result = processor.image_to_image(image_bytes, prompt, model, width, height, strength)
        return {"image": result, "model": model}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"图片生成失败: {str(e)}")

@app.post("/api/text/expand", response_model=TextExpandResponse)
async def expand_text(request: TextExpandRequest):
    try:
        result = processor.expand_text(request.text, request.model, request.maxTokens, request.ratio)
        return {"result": result, "model": request.model}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"文字扩写失败: {str(e)}")

@app.get("/api/config/platforms")
async def get_platforms():
    try:
        platforms = config_manager.get_all_platforms()
        return {"success": True, "data": platforms}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取平台配置失败: {str(e)}")

@app.get("/api/config/platforms/{platform_id}")
async def get_platform(platform_id: str):
    try:
        platform = config_manager.get_platform(platform_id)
        if platform:
            return {"success": True, "data": platform}
        else:
            raise HTTPException(status_code=404, detail="平台不存在")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取平台配置失败: {str(e)}")

@app.post("/api/config/platforms")
async def save_platform(request: PlatformRequest):
    try:
        platform_data = request.dict()
        config_manager.save_platform(platform_data)
        return {"success": True, "message": "平台配置保存成功"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"保存平台配置失败: {str(e)}")

@app.delete("/api/config/platforms/{platform_id}")
async def delete_platform(platform_id: str):
    try:
        config_manager.delete_platform(platform_id)
        return {"success": True, "message": "平台配置删除成功"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"删除平台配置失败: {str(e)}")

@app.get("/api/config/defaults")
async def get_defaults():
    try:
        defaults = config_manager.get_all_defaults()
        return {"success": True, "data": defaults}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取默认配置失败: {str(e)}")

@app.post("/api/config/defaults")
async def save_default(request: DefaultRequest):
    try:
        config_manager.set_default(request.key, request.value)
        return {"success": True, "message": "默认配置保存成功"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"保存默认配置失败: {str(e)}")

@app.get("/api/config/export")
async def export_config():
    try:
        config = config_manager.export_config()
        return {"success": True, "data": config}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"导出配置失败: {str(e)}")

@app.post("/api/config/import")
async def import_config(config: dict):
    try:
        config_manager.import_config(config)
        return {"success": True, "message": "配置导入成功"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"导入配置失败: {str(e)}")

@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "model": processor.model}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8081)