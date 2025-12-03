"""
AI Guide module for travel assistant application.
Handles Amap reverse geocoding, Qwen-VL model inference and TTS synthesis.
"""

import requests
import base64
import io
from typing import Optional, Dict, Any
from PIL import Image
import edge_tts
import asyncio

try:
    from ..config.config import (
        AMAP_SERVER_API_KEY, AMAP_REGEOCODE_URL,
        QWEN_MODEL_NAME, MAX_TOKENS, TEMPERATURE
    )
    from ..api.openai_client import OpenAIClient
except ImportError:
    import sys
    import os
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from config.config import (
        AMAP_SERVER_API_KEY, AMAP_REGEOCODE_URL,
        QWEN_MODEL_NAME, MAX_TOKENS, TEMPERATURE
    )
    from api.openai_client import OpenAIClient


def reverse_geocode(lat: float, lng: float) -> Dict[str, Any]:
    """
    Use Amap reverse geocoding API to get location information from coordinates.
    
    Args:
        lat: Latitude
        lng: Longitude
        
    Returns:
        Location information dictionary
    """
    if not AMAP_SERVER_API_KEY:
        raise ValueError("高德地图服务端API密钥未设置")
    
    params = {
        "location": f"{lng},{lat}",
        "key": AMAP_SERVER_API_KEY,
        "radius": 1000,
        "extensions": "all",
        "batch": False,
        "roadlevel": 0
    }
    
    try:
        response = requests.get(AMAP_REGEOCODE_URL, params=params)
        response.raise_for_status()
        result = response.json()
        
        if result.get("status") == "1":
            return result
        else:
            raise Exception(f"逆地理编码失败: {result.get('info', '未知错误')}")
    except Exception as e:
        raise Exception(f"调用高德地图API失败: {str(e)}")


def get_location_description(geo_result: Dict[str, Any]) -> str:
    """
    Format location information into natural language description.
    
    Args:
        geo_result: Reverse geocoding result
        
    Returns:
        Formatted location description
    """
    regeocode = geo_result.get("regeocode", {})
    address_component = regeocode.get("addressComponent", {})
    
    province = address_component.get("province", "")
    city = address_component.get("city", "")
    district = address_component.get("district", "")
    township = address_component.get("township", "")
    neighborhood = address_component.get("neighborhood", {}).get("name", "")
    building = address_component.get("building", {}).get("name", "")
    formatted_address = regeocode.get("formatted_address", "")
    
    pois = regeocode.get("pois", [])[:3]  # Get top 3 points of interest
    
    description = f"当前位置：{formatted_address}\n"
    if neighborhood:
        description += f"小区：{neighborhood}\n"
    if building:
        description += f"建筑：{building}\n"
    
    if pois:
        description += "周边景点/场所：\n"
        for poi in pois:
            description += f"- {poi.get('name', '')}：{poi.get('type', '')}\n"
    
    return description


def image_to_base64(image) -> str:
    """
    Convert PIL Image to base64 encoded string.
    
    Args:
        image: PIL Image object
        
    Returns:
        Base64 encoded string
    """
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    img_str = base64.b64encode(buffer.getvalue()).decode()
    return f"data:image/png;base64,{img_str}"


class AIGuideService:
    """AI Guide Service to generate tour guide content and audio."""
    
    def __init__(self):
        self.openai_client = OpenAIClient()
        self.system_prompt = """
你是一位专业的智能导游，专为中老年游客提供贴心、细致的讲解服务。请根据以下要求生成导游词：
1. 语气要温暖、亲切，像和长辈聊天一样
2. 内容要通俗易懂，避免使用过于专业的术语
3. 结合地理位置信息和实景图片，生动地介绍当前地点
4. 重点介绍周边的景点、历史文化、特色美食等
5. 提供实用的旅行建议，如最佳游览路线、休息场所等
6. 控制讲解时长在3-5分钟左右，语言简洁流畅
        """
    
    def generate_guide_content(self, location_desc: str, image=None) -> str:
        """
        Generate tour guide content using Qwen-VL model.
        
        Args:
            location_desc: Location description
            image: Optional PIL Image object
            
        Returns:
            Generated tour guide text
        """
        user_prompt = f"""
请根据以下位置信息为老年游客生成生动的导游词：

{location_desc}

请用温暖亲切的语气，详细介绍这个地方的特色和周边值得游览的景点，提供实用的旅行建议。
        """
        
        messages = [
            {"role": "system", "content": self.system_prompt.strip()},
        ]
        
        if image:
            # Convert image to base64
            img_base64 = image_to_base64(image)
            messages.append({
                "role": "user", "content": [
                    {"type": "text", "text": user_prompt.strip()},
                    {"type": "image_url", "image_url": {"url": img_base64}}
                ]
            })
        else:
            messages.append({"role": "user", "content": user_prompt.strip()})
        
        try:
            # Use ModelScope Qwen-VL model
            response = self.openai_client.client.chat.completions.create(
                model=QWEN_MODEL_NAME,
                messages=messages,
                max_tokens=MAX_TOKENS,
                temperature=TEMPERATURE
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            raise Exception(f"生成导游词失败: {str(e)}")
    
    async def text_to_speech(self, text: str, voice_style: str = "温暖女声", speed: float = 1.0) -> bytes:
        """
        Convert text to speech using Edge TTS.
        
        Args:
            text: Text to convert
            voice_style: Voice style
            speed: Speech speed
            
        Returns:
            Audio bytes in MP3 format
        """
        # Map voice styles to Edge TTS voices
        voice_map = {
            "标准男声": "zh-CN-YunxiNeural",
            "温暖女声": "zh-CN-XiaoyunNeural",
            "亲切男声": "zh-CN-YunyangNeural",
            "甜美女声": "zh-CN-XiaohanNeural"
        }
        
        voice = voice_map.get(voice_style, "zh-CN-XiaoyunNeural")
        communicate = edge_tts.Communicate(text, voice, rate=f"{speed*100}%")
        
        audio_bytes = b""
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_bytes += chunk["data"]
        
        return audio_bytes
    
    def run_guide(self, lat: float, lng: float, image=None, voice_style: str = "温暖女声", speed: float = 1.0) -> tuple[str, bytes]:
        """
        Run the complete AI guide workflow.
        
        Args:
            lat: Latitude
            lng: Longitude
            image: Optional PIL Image object
            voice_style: Voice style for TTS
            speed: Speech speed
            
        Returns:
            Tuple of (guide_text, audio_bytes)
        """
        # Step 1: Reverse geocoding
        geo_result = reverse_geocode(lat, lng)
        location_desc = get_location_description(geo_result)
        
        # Step 2: Generate guide content
        guide_text = self.generate_guide_content(location_desc, image)
        
        # Step 3: Convert to speech
        audio_bytes = asyncio.run(self.text_to_speech(guide_text, voice_style, speed))
        
        return guide_text, audio_bytes
