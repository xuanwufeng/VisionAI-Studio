import base64
from ollama import generate

class ImageProcessor:
    def __init__(self, model: str = 'moondream', translate_model: str = 'qwen2:7b'):
        self.model = model
        self.translate_model = translate_model
    
    def analyze_image(self, image_path: str, prompt: str = '描述这张图片的内容', translate_to_chinese: bool = True) -> str:
        with open(image_path, 'rb') as img_file:
            image_data = base64.b64encode(img_file.read()).decode('utf-8')
        
        response = generate(
            model=self.model,
            prompt=prompt,
            images=[image_data],
            stream=False
        )
        
        result = response['response']
        
        if translate_to_chinese and not self._is_chinese(result):
            result = self._translate_to_chinese(result)
        
        return result
    
    def analyze_image_bytes(self, image_bytes: bytes, prompt: str = '描述这张图片的内容', translate_to_chinese: bool = True) -> str:
        image_data = base64.b64encode(image_bytes).decode('utf-8')
        
        response = generate(
            model=self.model,
            prompt=prompt,
            images=[image_data],
            stream=False
        )
        
        result = response['response']
        
        if translate_to_chinese and not self._is_chinese(result):
            result = self._translate_to_chinese(result)
        
        return result
    
    def generate_image(self, prompt: str, model: str = 'flux-schnell', width: int = 1024, height: int = 1024) -> str:
        response = generate(
            model=model,
            prompt=prompt,
            options={
                'num_ctx': 8192,
                'image_width': width,
                'image_height': height
            },
            stream=False
        )
        
        return response.get('image', '')
    
    def image_to_image(self, image_bytes: bytes, prompt: str, model: str = 'flux-schnell', 
                      width: int = 1024, height: int = 1024, strength: float = 0.7) -> str:
        image_data = base64.b64encode(image_bytes).decode('utf-8')
        
        response = generate(
            model=model,
            prompt=prompt,
            images=[image_data],
            options={
                'num_ctx': 8192,
                'image_width': width,
                'image_height': height,
                'strength': strength
            },
            stream=False
        )
        
        return response.get('image', '')
    
    def expand_text(self, text: str, model: str = 'qwen2:7b', max_tokens: int = 1000, ratio: int = 2) -> str:
        target_length = len(text) * ratio
        
        prompt = f"""
基于以下文本，将其扩写至大约 {target_length} 字，保持原意不变并增加丰富细节：

{text}

扩写结果：
"""
        
        response = generate(
            model=model,
            prompt=prompt,
            options={
                'num_ctx': 8192,
                'num_predict': max_tokens
            },
            stream=False
        )
        
        return response['response']
    
    def _is_chinese(self, text: str) -> bool:
        for char in text:
            if '\u4e00' <= char <= '\u9fff':
                return True
        return False
    
    def _translate_to_chinese(self, text: str) -> str:
        try:
            response = generate(
                model=self.translate_model,
                prompt=f'将以下英文翻译成中文：\n\n{text}\n\n中文翻译：',
                stream=False
            )
            return response['response']
        except Exception as e:
            print(f'翻译失败: {e}')
            return text