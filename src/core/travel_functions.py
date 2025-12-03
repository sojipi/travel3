"""
Core travel functions module for the travel assistant application.
Contains the main business logic for travel planning functionality.
"""

import json
import requests
import base64
import os
from typing import List, Dict, Any, Optional
try:
    from ..api.openai_client import get_client
    from ..utils.helpers import clean_response, validate_inputs, safe_json_parse, format_interests, format_health_focus, is_valid_chinese_location
    from ..config.config import QWEN_MODEL_NAME
except ImportError:
    import sys
    import os
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from api.openai_client import get_client
    from utils.helpers import clean_response, validate_inputs, safe_json_parse, format_interests, format_health_focus, is_valid_chinese_location


def generate_destination_recommendation(season: str, 
                                       health_status: str, 
                                       budget: str, 
                                       interests: List[str]) -> str:
    """
    Generate destination recommendations based on user preferences.
    
    Args:
        season: Travel season
        health_status: Health status
        budget: Budget range
        interests: List of interests
        
    Returns:
        Formatted destination recommendations
    """
    # Validate inputs
    inputs = {
        'season': season,
        'health_status': health_status,
        'budget': budget
    }
    
    errors = validate_inputs(inputs)
    if errors:
        return f"输入验证失败: {', '.join(errors.values())}"
    
    # Format interests
    interests_str = format_interests(interests)
    
    try:
        client = get_client()
        response = client.generate_destination_recommendations(
            season=season,
            health_status=health_status,
            budget=budget,
            interests=interests_str
        )
        
        return clean_response(response)
        
    except Exception as e:
        return f"抱歉，生成推荐时出现了错误: {str(e)}"


def generate_itinerary_plan(destination: str, 
                           duration: str, 
                           mobility: str, 
                           health_focus: List[str]) -> str:
    """
    Generate a detailed itinerary plan.
    
    Args:
        destination: Travel destination
        duration: Trip duration
        mobility: Mobility status
        health_focus: List of health concerns
        
    Returns:
        Formatted itinerary plan
    """
    # Validate inputs
    inputs = {
        'destination': destination,
        'duration': duration,
        'mobility': mobility
    }
    
    errors = validate_inputs(inputs)
    if errors:
        return f"输入验证失败: {', '.join(errors.values())}"
    
    # Validate destination
    if not is_valid_chinese_location(destination):
        return "请输入有效的中文地名"
    
    # Format health focus
    health_focus_str = format_health_focus(health_focus)
    
    try:
        client = get_client()
        response = client.generate_itinerary_plan(
            destination=destination,
            duration=duration,
            mobility=mobility,
            health_focus=health_focus_str
        )
        
        return clean_response(response)
        
    except Exception as e:
        return f"抱歉，制定行程时出现了错误: {str(e)}"


def generate_checklist(origin: str, 
                      destination: str, 
                      duration: str, 
                      special_needs: str,
                      itinerary_text: str = "") -> str:
    """
    Generate a comprehensive travel checklist.
    
    Args:
        origin: Departure location
        destination: Travel destination
        duration: Trip duration
        special_needs: Special requirements
        itinerary_text: Optional itinerary for context
        
    Returns:
        HTML formatted checklist
    """
    # Validate inputs
    inputs = {
        'origin': origin,
        'destination': destination,
        'duration': duration
    }
    
    errors = validate_inputs(inputs)
    if errors:
        return f"输入验证失败: {', '.join(errors.values())}"
    
    # Validate locations
    if not is_valid_chinese_location(origin):
        return "请输入有效的出发地名称"
    
    if not is_valid_chinese_location(destination):
        return "请输入有效的目的地名称"
    
    try:
        client = get_client()
        response = client.generate_checklist(
            origin=origin,
            destination=destination,
            duration=duration,
            special_needs=special_needs,
            itinerary_text=itinerary_text
        )
        
        # Parse JSON response and format as HTML
        checklist_data = safe_json_parse(response)
        if checklist_data:
            return format_checklist_html(checklist_data)
        else:
            # Fallback to text formatting
            return format_checklist_text(response)
        
    except Exception as e:
        return f"抱歉，生成清单时出现了错误: {str(e)}"


def get_user_location() -> Optional[Dict[str, Any]]:
    """
    获取用户的当前位置信息（经纬度）。
    
    Returns:
        包含经度和纬度的字典，如果获取失败则返回None。
    """
    try:
        # 使用IP geolocation服务获取用户位置
        response = requests.get("https://ipinfo.io/json")
        response.raise_for_status()
        data = response.json()
        
        # 解析经纬度
        if 'loc' in data:
            latitude, longitude = data['loc'].split(',')
            return {
                'latitude': float(latitude),
                'longitude': float(longitude),
                'city': data.get('city', ''),
                'region': data.get('region', ''),
                'country': data.get('country', '')
            }
        return None
    except Exception as e:
        return None


def get_amap_location_info(latitude: float, longitude: float) -> Optional[Dict[str, Any]]:
    """
    调用高德地图逆地理编码API获取位置信息。
    
    Args:
        latitude: 纬度
        longitude: 经度
        
    Returns:
        包含详细位置信息的字典，如果获取失败则返回None。
    """
    try:
        from ..config.config import AMAP_API_KEY, AMAP_REVERSE_GEOCODE_URL
    except ImportError:
        from config.config import AMAP_API_KEY, AMAP_REVERSE_GEOCODE_URL
    
    if not AMAP_API_KEY:
        return None
    
    try:
        params = {
            'location': f'{longitude},{latitude}',
            'key': AMAP_API_KEY,
            'radius': '1000',
            'extensions': 'all',
            'batch': 'false',
            'roadlevel': '0'
        }
        
        response = requests.get(AMAP_REVERSE_GEOCODE_URL, params=params)
        response.raise_for_status()
        data = response.json()
        
        if data.get('status') == '1' and 'regeocode' in data:
            return data['regeocode']
        return None
    except Exception as e:
        return None


def generate_tour_guide(location_info: Dict[str, Any], image_path: str) -> str:
    """
    生成导游词。
    
    Args:
        location_info: 位置信息
        image_path: 图片路径
        
    Returns:
        生成的导游词。
    """
    try:
        client = get_client()
        
        # 构建用户提示
        user_prompt = f"""
请根据以下地理位置信息和图片，为银发族生成一份导游词：

地理位置信息：
- 详细地址：{location_info.get('formatted_address', '未提供')}
- 城市：{location_info.get('addressComponent', {}).get('city', '未提供')}
- 区：{location_info.get('addressComponent', {}).get('district', '未提供')}
- 街道：{location_info.get('addressComponent', {}).get('township', '未提供')}
- 兴趣点：{location_info.get('pois', [])[:5]}

请生成一份适合老年人的导游词，包含：
1. 景点的基本介绍
2. 历史文化背景
3. 参观建议（休息点、卫生间位置等）
4. 健康提示（休息、饮水等）
5. 有趣的故事或传说

语言要温暖、耐心，通俗易懂，避免专业术语。
"""
        
        # 读取并编码图片
        with open(image_path, "rb") as image_file:
            image_data = base64.b64encode(image_file.read()).decode('utf-8')
        
        # 准备消息
        messages = [
            {
                "role": "system",
                "content": "你是一个专为银发族设计的智能导游，温暖贴心、专业可靠、通俗易懂。"
            },
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": user_prompt
                    },
                    {
                        "type": "image_url",
                        "image_url": f"data:image/jpeg;base64,{image_data}"
                    }
                ]
            }
        ]
        
        # 使用ModelScope的Qwen3-VL-8B-Instruct模型
        response = client.client.chat.completions.create(
            model=QWEN_MODEL_NAME,
            messages=messages,
            max_tokens=2048,
            temperature=0.7,
            api_key=client.api_key,
            base_url="https://api-inference.modelscope.cn/v1/"
        )
        
        return clean_response(response.choices[0].message.content.strip())
        
    except Exception as e:
        return f"抱歉，生成导游词时出现了错误: {str(e)}"


def play_tts(text: str) -> str:
    """
    调用本地TTS服务播放导游词。
    
    Args:
        text: 要播放的文本
        
    Returns:
        播放状态信息
    """
    try:
        # 这里可以实现调用本地TTS服务的逻辑
        # 例如使用pyttsx3库
        import pyttsx3
        
        engine = pyttsx3.init()
        # 设置语速（较慢，适合老年人）
        engine.setProperty('rate', 150)
        # 设置音量
        engine.setProperty('volume', 1.0)
        
        # 播放文本
        engine.say(text)
        engine.runAndWait()
        
        return "导游词播放完成"
        
    except Exception as e:
        return f"播放导游词时出现错误: {str(e)}"


def format_checklist_html(data: Dict[str, Any]) -> str:
    """
    Format checklist data as HTML.
    
    Args:
        data: Parsed checklist data
        
    Returns:
        HTML formatted checklist
    """
    html = """
    <div style="font-family: 'Segoe UI', 'Microsoft YaHei', sans-serif; max-width: 800px; margin: 0 auto; background: #fafafa; padding: 20px; border-radius: 15px;">
        <div style="text-align: center; margin-bottom: 30px;">
            <h1 style="color: #2c3e50; font-size: 32px; margin-bottom: 10px;">🎁 专属旅行清单</h1>
            <p style="color: #7f8c8d; font-size: 16px;">为您的旅行做好充分准备</p>
        </div>
    """
    
    # Document checklist
    documents = data.get("documents", [])
    if documents:
        html += create_checklist_section("📄 证件类", documents, "#e8f4fd", "#2980b9")
    
    # Clothing checklist
    clothing = data.get("clothing", [])
    if clothing:
        html += create_checklist_section("👕 衣物类", clothing, "#fef9e7", "#f39c12")
    
    # Medications checklist
    medications = data.get("medications", [])
    if medications:
        html += create_checklist_section("💊 药品类", medications, "#ffe6e6", "#e74c3c")
    
    # Daily items checklist
    daily_items = data.get("daily_items", [])
    if daily_items:
        html += create_checklist_section("🧴 生活用品类", daily_items, "#e8f8f5", "#27ae60")
    
    # Electronics checklist
    electronics = data.get("electronics", [])
    if electronics:
        html += create_checklist_section("📱 电子设备类", electronics, "#f0f3f4", "#95a5a6")
    
    # Financial checklist
    financial = data.get("financial", [])
    if financial:
        html += create_checklist_section("💰 财务准备", financial, "#eafaf1", "#2ecc71")
    
    # Safety checklist
    safety = data.get("safety", [])
    if safety:
        html += create_checklist_section("🛡️ 安全用品", safety, "#fadbd8", "#c0392b")
    
    # Entertainment checklist
    entertainment = data.get("entertainment", [])
    if entertainment:
        html += create_checklist_section("🎮 娱乐用品", entertainment, "#e8daef", "#8e44ad")
    
    # Special items checklist
    special_items = data.get("special_items", [])
    if special_items:
        html += create_checklist_section("⭐ 特殊用品", special_items, "#fdedec", "#e91e63")
    
    # Booking guides
    booking_guides = data.get("booking_guides", {})
    if booking_guides:
        html += create_booking_guides_section(booking_guides)
    
    # Tips
    tips = data.get("tips", [])
    if tips:
        html += create_tips_section(tips)
    
    # Footer
    html += """
        <div style="background: #f5f5f5; padding: 15px; border-radius: 8px; text-align: center; color: #666; font-size: 13px; margin-top: 20px;">
            <p style="margin: 5px 0;">💡 此清单仅供参考，请根据实际情况调整</p>
        </div>
    </div>
    """
    
    return html


def create_checklist_section(title: str, items: List[str], bg_color: str, title_color: str) -> str:
    """Create a checklist section HTML."""
    html = f"""
    <div style="background: {bg_color}; padding: 20px; border-radius: 10px; margin-bottom: 15px; border-left: 5px solid {title_color};">
        <h3 style="margin: 0 0 15px 0; color: {title_color}; font-size: 20px;">{title}</h3>
        <ul style="margin: 0; padding-left: 20px; color: #555;">
    """
    
    for item in items:
        html += f'<li style="margin-bottom: 8px; line-height: 1.6;">{item}</li>'
    
    html += """
        </ul>
    </div>
    """
    
    return html


def create_booking_guides_section(booking_guides: Dict[str, Any]) -> str:
    """Create booking guides section HTML."""
    html = """
    <div style="background: #fff3e0; padding: 20px; border-radius: 10px; margin-bottom: 15px; border-left: 5px solid #e65100;">
        <h3 style="margin: 0 0 15px 0; color: #e65100; font-size: 20px;">🎫 预订指南</h3>
    """
    
    for category, info in booking_guides.items():
        if isinstance(info, dict):
            html += f'<h4 style="color: #f57c00; margin: 10px 0 5px 0;">{info.get("title", category)}</h4>'
            
            platforms = info.get('platforms', [])
            if platforms:
                html += '<ul style="margin: 5px 0; padding-left: 20px; color: #555;">'
                for platform in platforms:
                    html += f'<li style="margin-bottom: 5px;">{platform}</li>'
                html += '</ul>'
    
    html += """
    </div>
    """
    
    return html


def create_tips_section(tips: List[str]) -> str:
    """Create tips section HTML."""
    html = """
    <div style="background: #fff3e0; padding: 20px; border-radius: 10px; margin-bottom: 15px; border-left: 5px solid #e65100;">
        <h3 style="margin: 0 0 15px 0; color: #e65100; font-size: 20px;">💡 温馨提示</h3>
    """
    
    for tip in tips:
        html += f'<p style="margin: 8px 0; color: #555; line-height: 1.6;">• {tip}</p>'
    
    html += """
    </div>
    """
    
    return html


def format_checklist_text(response: str) -> str:
    """
    Fallback text formatting for checklist.
    
    Args:
        response: Raw response text
        
    Returns:
        Basic HTML formatted text
    """
    return f"""
    <div style="font-family: 'Segoe UI', 'Microsoft YaHei', sans-serif; max-width: 800px; margin: 0 auto; background: #fafafa; padding: 20px; border-radius: 15px;">
        <div style="text-align: center; margin-bottom: 30px;">
            <h1 style="color: #2c3e50; font-size: 32px; margin-bottom: 10px;">🎁 旅行清单</h1>
            <p style="color: #7f8c8d; font-size: 16px;">为您的旅行做好充分准备</p>
        </div>
        
        <div style="background: white; padding: 20px; border-radius: 10px; margin-bottom: 15px; border: 1px solid #ddd;">
            <pre style="white-space: pre-wrap; font-family: inherit; margin: 0; color: #555; line-height: 1.6;">{clean_response(response)}</pre>
        </div>
        
        <div style="background: #f5f5f5; padding: 15px; border-radius: 8px; text-align: center; color: #666; font-size: 13px; margin-top: 20px;">
            <p style="margin: 5px 0;">💡 此清单仅供参考，请根据实际情况调整</p>
        </div>
    </div>
    """