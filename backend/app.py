from flask import Flask, request, jsonify
from flask_cors import CORS
import sys
import os

# 添加src目录到路径
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

# 导入后端配置文件
import backend_config as config
DEBUG = config.DEBUG
PORT = config.PORT
CORS_ORIGINS = config.CORS_ORIGINS

from core.travel_functions import generate_destination_recommendation, generate_itinerary_plan, generate_checklist
from core.video_editor import create_ai_video, create_video_from_images
import tempfile
import os
import base64

app = Flask(__name__)
CORS(app, origins=CORS_ORIGINS)

# 目的地推荐接口
@app.route('/api/destination-recommendation', methods=['POST'])
def destination_recommendation():
    try:
        data = request.get_json()
        season = data.get('season', '春季')
        health_status = data.get('health_status', '身体健康')
        budget = data.get('budget', '舒适型')
        interests = data.get('interests', [])

        result = generate_destination_recommendation(season, health_status, budget, interests)
        return jsonify({'result': result})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# 行程规划接口
@app.route('/api/itinerary-plan', methods=['POST'])
def itinerary_plan():
    try:
        data = request.get_json()
        destination = data.get('destination', '三亚')
        duration = data.get('duration', '一周左右')
        mobility = data.get('mobility', '行走自如')
        health_focus = data.get('health_focus', [])

        result = generate_itinerary_plan(destination, duration, mobility, health_focus)
        return jsonify({'result': result})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# 旅行清单接口
@app.route('/api/checklist', methods=['POST'])
def checklist():
    try:
        data = request.get_json()
        origin = data.get('origin', '北京')
        destination = data.get('destination', '三亚')
        duration = data.get('duration', '一周左右')
        special_needs = data.get('special_needs', '')
        itinerary_text = data.get('itinerary_text', '')

        result = generate_checklist(origin, destination, duration, special_needs, itinerary_text)
        return jsonify({'result': result})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# 视频生成接口
@app.route('/api/create-video', methods=['POST'])
def create_video():
    try:
        # 处理表单数据（支持文件上传）
        if 'images' not in request.files:
            return jsonify({'error': '请至少上传一张图片'}), 400
        
        # 保存上传的文件
        temp_dir = tempfile.mkdtemp()
        images = []
        
        # 处理多张图片
        if isinstance(request.files.getlist('images'), list):
            for file in request.files.getlist('images'):
                if file.filename != '':
                    file_path = os.path.join(temp_dir, file.filename)
                    file.save(file_path)
                    images.append(file_path)
        
        # 处理音频
        audio = None
        if 'audio' in request.files and request.files['audio'].filename != '':
            audio_file = request.files['audio']
            audio_path = os.path.join(temp_dir, audio_file.filename)
            audio_file.save(audio_path)
            audio = audio_path
        
        # 获取其他参数
        target_width = int(request.form.get('target_width', 720))
        target_height = int(request.form.get('target_height', 1280))
        
        # 调用AI视频生成
        result = create_ai_video(images, audio, target_width, target_height)
        
        # 返回视频路径和脚本
        return jsonify({
            'video_path': result['video_path'],
            'script': result['script'],
            'image_descriptions': result['image_descriptions']
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=DEBUG, host='0.0.0.0', port=PORT)
