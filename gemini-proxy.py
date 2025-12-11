#!/usr/bin/env python3
"""
Gemini API 代理服务 - 管理接口版
作者: Mason
日期: 2025-12-11
版本: v2.3
新增: 供应商管理接口 (/admin/providers, /admin/switch)
"""
from flask import Flask, request, Response, jsonify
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
    'packy-gemini-cli': {
        'base_url': os.getenv('PACKY_GEMINI_CLI_BASE_URL', 'https://www.packyapi.com'),
        'api_key': os.getenv('PACKY_GEMINI_CLI_API_KEY', '')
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
        "version": "v2.3"
    }

@app.route('/admin/providers', methods=['GET'])
def list_providers():
    """列出所有可用的供应商"""
    return {
        "current_provider": CURRENT_PROVIDER,
        "providers": [
            {
                "name": "yunwu",
                "base_url": PROVIDERS['yunwu']['base_url'],
                "configured": bool(PROVIDERS['yunwu']['api_key']),
                "active": CURRENT_PROVIDER == 'yunwu'
            },
            {
                "name": "nexusai",
                "base_url": PROVIDERS['nexusai']['base_url'],
                "configured": bool(PROVIDERS['nexusai']['api_key']),
                "active": CURRENT_PROVIDER == 'nexusai'
            },
            {
                "name": "packy",
                "base_url": PROVIDERS['packy']['base_url'],
                "configured": bool(PROVIDERS['packy']['api_key']),
                "active": CURRENT_PROVIDER == 'packy'
            },
            {
                "name": "packy-gemini-cli",
                "base_url": PROVIDERS['packy-gemini-cli']['base_url'],
                "configured": bool(PROVIDERS['packy-gemini-cli']['api_key']),
                "active": CURRENT_PROVIDER == 'packy-gemini-cli',
                "description": "Packy optimized for gemini-cli"
            },
            {
                "name": "custom",
                "base_url": PROVIDERS['custom']['base_url'],
                "configured": bool(PROVIDERS['custom']['api_key']),
                "active": CURRENT_PROVIDER == 'custom'
            }
        ]
    }

@app.route('/admin/switch', methods=['POST'])
def switch_provider():
    """切换供应商"""
    data = request.get_json()
    if not data or 'provider' not in data:
        return {"error": "Missing 'provider' in request body"}, 400

    new_provider = data['provider'].lower()

    if new_provider not in PROVIDERS:
        return {"error": f"Unknown provider: {new_provider}"}, 400

    # 检查供应商是否配置完整
    if not PROVIDERS[new_provider]['base_url'] or not PROVIDERS[new_provider]['api_key']:
        return {"error": f"Provider '{new_provider}' is not configured"}, 400

    # 更新.env文件
    env_file = Path(__file__).parent / '.env'
    if not env_file.exists():
        return {"error": ".env file not found"}, 500

    # 读取.env内容
    with open(env_file, 'r') as f:
        lines = f.readlines()

    # 更新PROVIDER行
    updated = False
    for i, line in enumerate(lines):
        if line.strip().startswith('PROVIDER='):
            lines[i] = f'PROVIDER={new_provider}\n'
            updated = True
            break

    if not updated:
        return {"error": "PROVIDER not found in .env file"}, 500

    # 写回.env文件
    with open(env_file, 'w') as f:
        f.writelines(lines)

    return {
        "success": True,
        "message": f"Provider switched to '{new_provider}'. Please restart the service to apply changes.",
        "old_provider": CURRENT_PROVIDER,
        "new_provider": new_provider,
        "restart_command": "systemctl restart gemini-proxy"
    }

if __name__ == '__main__':
    print(f"🚀 Gemini Proxy Server v2.3")
    print(f"📡 供应商: {CURRENT_PROVIDER}")
    print(f"📡 上游: {UPSTREAM_BASE}")
    print(f"🔧 端口: {PORT}")
    print(f"🔧 管理接口: /admin/providers (GET), /admin/switch (POST)")
    app.run(host='0.0.0.0', port=PORT, debug=False, threaded=True)
