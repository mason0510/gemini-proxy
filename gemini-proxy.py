#!/usr/bin/env python3
"""
Gemini API 代理服务 - SSE流式响应修复版
作者: Mason
日期: 2025-12-10
版本: v2.2
修复: Flask 3.x SSE流式响应
"""
from flask import Flask, request, Response
import requests
import os
import sys
from pathlib import Path

app = Flask(__name__)

# 加载.env配置
def load_env():
    env_file = Path(__file__).parent / '.env'
    if env_file.exists():
        with open(env_file) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    os.environ[key.strip()] = value.strip()

load_env()

PROVIDERS = {
    'yunwu': {
        'base_url': os.getenv('YUNWU_BASE_URL', 'https://yunwu.ai'),
        'api_key': os.getenv('YUNWU_API_KEY', '')
    },
    'nexusai': {
        'base_url': os.getenv('NEXUSAI_BASE_URL', 'https://nexusai.aihang365.com'),
        'api_key': os.getenv('NEXUSAI_API_KEY', '')
    },
    'packy': {
        'base_url': os.getenv('PACKY_BASE_URL', 'https://www.packyapi.com'),
        'api_key': os.getenv('PACKY_API_KEY', '')
    },
    'custom': {
        'base_url': os.getenv('CUSTOM_BASE_URL', ''),
        'api_key': os.getenv('CUSTOM_API_KEY', '')
    }
}

CURRENT_PROVIDER = os.getenv('PROVIDER', 'yunwu').lower()
PORT = int(os.getenv('PORT', '4000'))
LOG_LEVEL = os.getenv('LOG_LEVEL', 'info')

def get_provider_config():
    if CURRENT_PROVIDER not in PROVIDERS:
        print(f"❌ 错误: 未知供应商 '{CURRENT_PROVIDER}'")
        sys.exit(1)
    config = PROVIDERS[CURRENT_PROVIDER]
    if not config['base_url'] or not config['api_key']:
        print(f"❌ 错误: 供应商 '{CURRENT_PROVIDER}' 配置不完整")
        sys.exit(1)
    return config

provider_config = get_provider_config()
UPSTREAM_BASE = provider_config['base_url']
API_KEY = provider_config['api_key']

@app.route('/v1beta/models/<path:model_path>', methods=['GET', 'POST'])
def proxy_gemini(model_path):
    upstream_url = f"{UPSTREAM_BASE}/v1beta/models/{model_path}"
    if request.args:
        upstream_url += f"?{request.query_string.decode()}"
    
    headers = {
        'x-goog-api-key': API_KEY,
        'Content-Type': 'application/json'
    }
    
    if LOG_LEVEL == 'debug':
        print(f"[DEBUG] {request.method} {upstream_url}")
    
    try:
        # 使用 stream=True 启用流式传输
        resp = requests.request(
            method=request.method,
            url=upstream_url,
            headers=headers,
            data=request.data,
            stream=True
        )
        
        # 直接迭代响应内容（不缓冲）
        def generate():
            for chunk in resp.iter_content(chunk_size=8192):
                if chunk:
                    yield chunk
        
        # 复制响应头
        response_headers = [(k, v) for k, v in resp.headers.items() if k.lower() not in ['content-encoding', 'content-length', 'transfer-encoding', 'connection']]
        
        return Response(generate(), status=resp.status_code, headers=response_headers)
        
    except Exception as e:
        print(f"❌ 代理错误: {e}")
        return {"error": str(e)}, 500

@app.route('/health', methods=['GET'])
def health_check():
    return {
        "status": "ok",
        "provider": CURRENT_PROVIDER,
        "base_url": UPSTREAM_BASE,
        "port": PORT,
        "version": "v2.2"
    }

if __name__ == '__main__':
    print(f"🚀 Gemini Proxy Server v2.2")
    print(f"📡 供应商: {CURRENT_PROVIDER}")
    print(f"📡 上游: {UPSTREAM_BASE}")
    print(f"🔧 端口: {PORT}")
    app.run(host='0.0.0.0', port=PORT, debug=False, threaded=True)
