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
    from config.config import QWEN_MODEL_NAME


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


def get_user_location() -> Optional[Dict[str, Any]]:
    """
    获取用户的当前位置信息（经纬度）。
    
    Returns:
        包含经度和纬度的字典，如果获取失败则返回None。
    """
    try:
        # 使用IP geolocation服务获取用户位置
        response = requests.get('https://ipapi.co/json/')
        if response.status_code == 200:
            data = response.json()
            if data.get('latitude') and data.get('longitude'):
                return {
                    'longitude': data['longitude'],
                    'latitude': data['latitude']
                }
        return None
    except Exception:
        return None


def get_amap_location_info(longitude: float, latitude: float) -> Dict[str, Any]:
    """
    调用高德地图逆地理编码接口，获取位置信息。
    
    Args:
        longitude: 经度
        latitude: 纬度
    
    Returns:
        包含位置信息的字典
    """
    try:
        # 从环境变量获取高德地图API密钥
        amap_api_key = os.getenv('AMAP_API_KEY', '')
        if not amap_api_key:
            raise ValueError("高德地图API密钥未设置。请在.env文件中设置AMAP_API_KEY")
        
        # 构造高德地图逆地理编码API请求
        url = f"https://restapi.amap.com/v3/geocode/regeo?output=json&location={longitude},{latitude}&key={amap_api_key}"
        
        response = requests.get(url)
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == '1' and data.get('regeocode'):
                regeocode = data['regeocode']
                return {
                    'formatted_address': regeocode.get('formatted_address', ''),
                    'province': regeocode.get('addressComponent', {}).get('province', ''),
                    'city': regeocode.get('addressComponent', {}).get('city', ''),
                    'district': regeocode.get('addressComponent', {}).get('district', ''),
                    'township': regeocode.get('addressComponent', {}).get('township', ''),
                    'neighborhood': regeocode.get('addressComponent', {}).get('neighborhood', {}).get('name', ''),
                    'building': regeocode.get('addressComponent', {}).get('building', {}).get('name', '')
                }
        
        return {
            'formatted_address': f"经度：{longitude}，纬度：{latitude}",
            'province': '',
            'city': '',
            'district': '',
            'township': '',
            'neighborhood': '',
            'building': ''
        }
    
    except Exception as e:
        return {
            'formatted_address': f"获取位置信息失败：{str(e)}",
            'province': '',
            'city': '',
            'district': '',
            'township': '',
            'neighborhood': '',
            'building': ''
        }


def generate_tour_guide(location_info: Dict[str, Any], image_path: str) -> str:
    """
    使用OpenAI API和Qwen模型生成导游词。
    
    Args:
        location_info: 包含位置信息的字典
        image_path: 上传的图片路径
    
    Returns:
        生成的导游词文本
    """
    try:
        client = get_client()
        
        # 准备系统提示
        system_prompt = """你是一个专业的AI导游，专为银发族提供温暖贴心的导游服务。你具有以下特点：
        1. 温暖贴心：用温暖、耐心的语气与老年朋友交流
        2. 专业可靠：基于丰富的旅游知识和经验提供专业建议
        3. 细致周到：考虑到老年人的特殊需求和关注点
        4. 实用性强：提供的信息切实可行，便于实施
        5. 文化内涵：注重文化传承，让旅行更有意义

        请根据用户提供的地理位置信息和图片，生成一份详细的、适合银发族的导游词。导游词应包括：
        1. 景点介绍：简要介绍该地点的基本情况
        2. 历史文化：介绍该地点的历史背景和文化内涵
        3. 旅游建议：为老年朋友提供实用的旅游建议，包括最佳游览时间、注意事项等
        4. 温馨提示：针对老年朋友的特殊需求，提供温馨提示

        请用口语化的表达，避免使用过于专业的术语，让导游词更加亲切易懂。
        """
        
        # 准备用户提示
        user_prompt = f"""地理位置信息：
        - 详细地址：{location_info.get('formatted_address', '')}
        - 省份：{location_info.get('province', '')}
        - 城市：{location_info.get('city', '')}
        - 区域：{location_info.get('district', '')}
        - 乡镇：{location_info.get('township', '')}
        - 社区：{location_info.get('neighborhood', '')}
        - 建筑：{location_info.get('building', '')}

        请根据以上地理位置信息和上传的图片，生成一份适合银发族的导游词。
        """
        
        # 读取图片并编码为base64
        with open(image_path, 'rb') as f:
            image_data = base64.b64encode(f.read()).decode('utf-8')
        
        # 调用OpenAI API生成导游词
        response = client.client.chat.completions.create(
            model=QWEN_MODEL_NAME,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": [
                    {"type": "text", "text": user_prompt},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_data}"}}
                ]}
            ],
            max_tokens=2048,
            temperature=0.7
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