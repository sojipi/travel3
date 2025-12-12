# Flask Configuration
DEBUG = True
PORT = 5000
SECRET_KEY = 'your-secret-key-here'

# CORS Configuration
CORS_ORIGINS = [
    'http://localhost:5173',
    'http://127.0.0.1:5173',
    'http://localhost:3000',
    'http://127.0.0.1:3000'
]

# API Configuration
MODEL_API_KEY = 'your-api-key-here'
MODEL_API_URL = 'https://api.example.com/v1'
MODEL_NAME = 'qwen2-72b-inst'

# Model Parameters
TEMPERATURE = 0.7
MAX_TOKENS = 4096