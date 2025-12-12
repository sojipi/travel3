# 银发族智能旅行助手 - 前后端分离版本

## 项目简介

这是一个专为中老年朋友设计的智能旅行助手，提供目的地推荐、行程规划和旅行清单生成功能。项目采用前后端分离架构，前端使用Vue.js 3 + Vite，后端使用Flask + Python。

## 功能特性

1. **目的地推荐**：根据季节、健康状况、预算和兴趣推荐适合的旅行目的地
2. **行程规划**：根据目的地、旅行时长、行动能力和健康关注点生成详细行程
3. **旅行清单**：根据出发地、目的地、旅行时长和特殊需求生成个性化旅行清单

## 技术栈

### 前端
- Vue.js 3
- Vite
- CSS3（响应式设计）

### 后端
- Flask
- Flask-CORS
- OpenAI API客户端

## 项目结构

```
travel-assistant/
├── backend/
│   └── app.py          # Flask后端API
├── frontend/
│   ├── src/
│   │   ├── App.vue     # 主应用组件
│   │   └── main.js     # 应用入口
│   ├── index.html      # HTML模板
│   ├── package.json    # 前端依赖
│   └── vite.config.js  # Vite配置
├── src/
│   ├── api/            # API客户端
│   ├── config/         # 配置文件
│   ├── core/           # 核心功能模块
│   └── utils/          # 工具函数
├── .env.example        # 环境变量示例
└── README.md           # 项目说明
```

## 安装和运行

### 1. 环境准备

- Python 3.8+
- Node.js 16+
- npm 7+

### 2. 安装依赖

#### 后端依赖

```bash
cd backend
pip install flask flask-cors
```

#### 前端依赖

```bash
cd frontend
npm install
```

### 3. 配置环境变量

复制`.env.example`文件并创建`.env`文件，设置API密钥：

```
MODEL_API_KEY=your_api_key_here
```

### 4. 启动服务

#### 启动后端服务

```bash
cd backend
python app.py
```

后端服务将在http://localhost:5000启动

#### 启动前端开发服务器

```bash
cd frontend
npm run dev
```

前端服务将在http://localhost:5173启动

## API接口

### 目的地推荐

**POST** `/api/destination-recommendation`

参数：
```json
{
  "season": "秋季",
  "health_status": "身体健康",
  "budget": "舒适型",
  "interests": ["避寒康养", "温泉养生"]
}
```

### 行程规划

**POST** `/api/itinerary-plan`

参数：
```json
{
  "destination": "三亚",
  "duration": "一周左右",
  "mobility": "行走自如",
  "health_focus": ["避免过度疲劳", "饮食清淡"]
}
```

### 旅行清单

**POST** `/api/checklist`

参数：
```json
{
  "origin": "北京",
  "destination": "三亚",
  "duration": "一周左右",
  "special_needs": "需要携带高血压药物",
  "itinerary_text": "行程规划内容"
}
```

## 响应式设计

项目支持以下设备：
- 手机（320px+）
- 平板（768px+）
- 桌面（1200px+）

## 注意事项

1. 请确保后端服务先启动，然后再启动前端
2. 需要设置有效的API密钥才能使用AI功能
3. 前端默认调用本地后端API（http://localhost:5000）
4. 如果后端部署在其他地址，请修改前端API调用地址

## 许可证

MIT License