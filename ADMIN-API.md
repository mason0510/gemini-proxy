# Gemini Proxy 管理接口文档

**版本**: v2.3
**日期**: 2025-12-11
**新增**: 供应商管理API接口

---

## 🎯 快速切换供应商

无需SSH登录服务器，直接通过HTTP API切换供应商！

```bash
# 1. 查看当前供应商和所有可用供应商
curl https://gemini3.aihang365.com/admin/providers | jq '.'

# 2. 切换到NexusAI
curl -X POST https://gemini3.aihang365.com/admin/switch \
  -H 'Content-Type: application/json' \
  -d '{"provider":"nexusai"}' | jq '.'

# 3. 重启服务使配置生效
ssh root@your-server "systemctl restart gemini-proxy"

# 4. 验证切换成功
curl https://gemini3.aihang365.com/health | jq '.provider'
```

---

## 📋 API端点

### 1. 查看所有供应商

**端点**: `GET /admin/providers`

**描述**: 列出所有已配置的供应商及其状态

**请求示例**:
```bash
curl https://gemini3.aihang365.com/admin/providers
```

**响应示例**:
```json
{
  "current_provider": "yunwu",
  "providers": [
    {
      "name": "yunwu",
      "base_url": "https://yunwu.ai",
      "configured": true,
      "active": true
    },
    {
      "name": "nexusai",
      "base_url": "https://nexusai.aihang365.com",
      "configured": true,
      "active": false
    },
    {
      "name": "packy",
      "base_url": "https://www.packyapi.com",
      "configured": true,
      "active": false
    },
    {
      "name": "custom",
      "base_url": "",
      "configured": false,
      "active": false
    }
  ]
}
```

**字段说明**:
- `current_provider`: 当前正在使用的供应商
- `providers[]`: 所有供应商列表
  - `name`: 供应商名称
  - `base_url`: 供应商API地址
  - `configured`: 是否已配置API密钥
  - `active`: 是否为当前激活的供应商

---

### 2. 切换供应商

**端点**: `POST /admin/switch`

**描述**: 切换到指定的供应商（需重启服务生效）

**请求示例**:
```bash
# 切换到NexusAI
curl -X POST https://gemini3.aihang365.com/admin/switch \
  -H 'Content-Type: application/json' \
  -d '{"provider":"nexusai"}'

# 切换到Packy
curl -X POST https://gemini3.aihang365.com/admin/switch \
  -H 'Content-Type: application/json' \
  -d '{"provider":"packy"}'

# 切换到Yunwu
curl -X POST https://gemini3.aihang365.com/admin/switch \
  -H 'Content-Type: application/json' \
  -d '{"provider":"yunwu"}'
```

**请求参数**:
```json
{
  "provider": "nexusai"  // 可选值: yunwu | nexusai | packy | custom
}
```

**成功响应**:
```json
{
  "success": true,
  "message": "Provider switched to 'nexusai'. Please restart the service to apply changes.",
  "old_provider": "yunwu",
  "new_provider": "nexusai",
  "restart_command": "systemctl restart gemini-proxy"
}
```

**错误响应**:
```json
// 供应商不存在
{
  "error": "Unknown provider: invalid_name"
}

// 供应商未配置
{
  "error": "Provider 'custom' is not configured"
}

// 缺少参数
{
  "error": "Missing 'provider' in request body"
}
```

---

## 🚀 完整切换流程

### 方式一: 手动重启（推荐）

```bash
# 1. 切换供应商
curl -X POST https://gemini3.aihang365.com/admin/switch \
  -H 'Content-Type: application/json' \
  -d '{"provider":"nexusai"}'

# 2. SSH重启服务
ssh root@your-server "systemctl restart gemini-proxy"

# 3. 验证
curl https://gemini3.aihang365.com/health | jq '.provider'
```

### 方式二: 一键脚本

创建本地脚本 `switch-provider.sh`:

```bash
#!/bin/bash

PROVIDER=$1

if [ -z "$PROVIDER" ]; then
  echo "Usage: $0 <provider>"
  echo "Available providers: yunwu, nexusai, packy"
  exit 1
fi

echo "🔄 Switching to provider: $PROVIDER"

# 调用切换API
response=$(curl -s -X POST https://gemini3.aihang365.com/admin/switch \
  -H 'Content-Type: application/json' \
  -d "{\"provider\":\"$PROVIDER\"}")

echo "$response" | jq '.'

# 检查是否成功
if echo "$response" | jq -e '.success' > /dev/null; then
  echo ""
  echo "✅ Provider switched successfully!"
  echo "🔧 Restarting service..."

  ssh root@your-server "systemctl restart gemini-proxy"
  sleep 2

  echo "✅ Service restarted"
  echo ""
  echo "📊 Current status:"
  curl -s https://gemini3.aihang365.com/health | jq '.'
else
  echo ""
  echo "❌ Failed to switch provider"
  exit 1
fi
```

使用方法:
```bash
chmod +x switch-provider.sh

# 切换到NexusAI
./switch-provider.sh nexusai

# 切换到Packy
./switch-provider.sh packy

# 切换到Yunwu
./switch-provider.sh yunwu
```

---

## 📊 供应商对比

| 供应商 | Base URL | 测试状态 | 特点 |
|--------|----------|---------|------|
| **Yunwu** | https://yunwu.ai | ✅ 可用 | 默认供应商，稳定可靠 |
| **NexusAI** | https://nexusai.aihang365.com | ✅ 可用 | 支持gemini-3-pro-preview |
| **Packy** | https://www.packyapi.com | ✅ 可用 | 返回详细元数据，含思考token |

---

## ⚠️ 注意事项

1. **切换后必须重启服务**
   API只更新`.env`文件，不会自动重启服务。需要手动执行：
   ```bash
   systemctl restart gemini-proxy
   ```

2. **验证切换成功**
   重启后通过`/health`端点验证：
   ```bash
   curl https://gemini3.aihang365.com/health | jq '.provider'
   ```

3. **供应商必须已配置**
   切换前确保目标供应商的API密钥已在`.env`文件中配置。

4. **Custom供应商**
   需要先在`.env`中配置`CUSTOM_BASE_URL`和`CUSTOM_API_KEY`才能使用。

---

## 🔒 安全建议

目前管理接口无认证保护，生产环境建议：

1. **使用防火墙限制访问**
   ```bash
   # 只允许特定IP访问
   ufw allow from 103.114.161.204 to any port 4000
   ```

2. **使用Nginx反向代理添加认证**
   ```nginx
   location /admin/ {
       auth_basic "Admin Area";
       auth_basic_user_file /etc/nginx/.htpasswd;
       proxy_pass http://localhost:4000;
   }
   ```

3. **添加API Key认证**（未来版本）

---

## 🧪 测试场景

### 场景1: 主供应商故障快速切换

```bash
# Yunwu故障，切换到NexusAI
curl -X POST https://gemini3.aihang365.com/admin/switch \
  -H 'Content-Type: application/json' \
  -d '{"provider":"nexusai"}'

ssh root@your-server "systemctl restart gemini-proxy"
```

### 场景2: 成本优化切换

```bash
# 切换到成本更低的Packy
curl -X POST https://gemini3.aihang365.com/admin/switch \
  -H 'Content-Type: application/json' \
  -d '{"provider":"packy"}'

ssh root@your-server "systemctl restart gemini-proxy"
```

### 场景3: 功能测试不同供应商

```bash
# 测试NexusAI
./switch-provider.sh nexusai
curl https://gemini3.aihang365.com/v1beta/models/gemini-3-pro-preview:generateContent \
  -H 'x-goog-api-key: test' \
  -H 'Content-Type: application/json' \
  -d '{"contents":[{"parts":[{"text":"测试"}]}]}'

# 测试Packy
./switch-provider.sh packy
curl https://gemini3.aihang365.com/v1beta/models/gemini-3-pro-preview:generateContent \
  -H 'x-goog-api-key: test' \
  -H 'Content-Type: application/json' \
  -d '{"contents":[{"parts":[{"text":"测试"}]}]}'
```

---

## 📚 相关文档

- **README.md** - 主要使用文档
- **DEPLOYMENT.md** - 部署指南
- **.env.example** - 配置示例

---

**维护者**: Mason
**部署位置**: /root/02-production/gemini-proxy/
**文档更新**: 2025-12-11
