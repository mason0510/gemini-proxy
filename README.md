# Gemini Proxy 供应商切换指南

**版本**: v2.0
**日期**: 2025-12-10
**特性**: 支持.env配置多供应商，生产级部署

---

## 🎯 快速切换供应商

### 方式1: 修改.env文件（推荐）

```bash
# 1. SSH到服务器
ssh root@82.29.54.80

# 2. 编辑配置文件
cd /root/02-production/gemini-proxy
vim .env

# 3. 修改 PROVIDER 行
PROVIDER=nexusai    # 切换到NexusAI
# 或
PROVIDER=yunwu      # 切换到YunWu.ai
# 或
PROVIDER=custom     # 使用自定义供应商

# 4. 重启服务
systemctl restart gemini-proxy

# 5. 验证
curl https://gemini3.aihang365.com/health
```

---

## 📋 可用供应商

| 供应商 | PROVIDER值 | 配置项 | 状态 |
|--------|-----------|--------|------|
| **YunWu.ai** | `yunwu` | YUNWU_BASE_URL<br>YUNWU_API_KEY | ✅ 已配置 |
| **NexusAI** | `nexusai` | NEXUSAI_BASE_URL<br>NEXUSAI_API_KEY | ✅ 已配置 |
| **自定义** | `custom` | CUSTOM_BASE_URL<br>CUSTOM_API_KEY | ⚠️ 需配置 |

---

## 🔧 添加新供应商

### 步骤1: 编辑.env文件

```bash
ssh root@82.29.54.80
vim /root/02-production/gemini-proxy/.env
```

添加或修改自定义供应商配置：

```bash
# ==================== 自定义供应商 ====================
CUSTOM_BASE_URL=https://your-provider.com
CUSTOM_API_KEY=your-api-key-here
```

### 步骤2: 切换到自定义供应商

```bash
# 修改PROVIDER行
PROVIDER=custom
```

### 步骤3: 重启服务

```bash
systemctl restart gemini-proxy
```

---

## ✅ 验证切换是否成功

### 1. 查看健康检查

```bash
curl https://gemini3.aihang365.com/health | jq '.'
```

输出示例：
```json
{
  "status": "ok",
  "provider": "yunwu",        # 当前供应商
  "base_url": "https://yunwu.ai",
  "port": 4000
}
```

### 2. 测试API调用

```bash
# 本地测试
gemini3 "100+200"

# 或直接curl测试
curl -s "https://gemini3.aihang365.com/v1beta/models/gemini-2.5-flash:generateContent" \
  -H "x-goog-api-key: test" \
  -H "Content-Type: application/json" \
  -d '{"contents":[{"parts":[{"text":"测试"}]}]}'
```

### 3. 查看服务日志

```bash
journalctl -u gemini-proxy -f
```

---

## 📊 .env 配置文件完整说明

```bash
# ==================== 服务配置 ====================
PORT=4000                    # 服务端口（默认4000）
LOG_LEVEL=info              # 日志级别: info | debug

# ==================== 供应商选择 ====================
PROVIDER=yunwu              # 当前使用的供应商

# ==================== YunWu.ai 配置 ====================
YUNWU_BASE_URL=https://yunwu.ai
YUNWU_API_KEY=sk-CpgM5ocN...

# ==================== NexusAI 配置 ====================
NEXUSAI_BASE_URL=https://nexusai.aihang365.com
NEXUSAI_API_KEY=sk-dG2j6wRn...

# ==================== 自定义供应商 ====================
CUSTOM_BASE_URL=
CUSTOM_API_KEY=
```

---

## 🚀 常见使用场景

### 场景1: 主供应商故障切换

```bash
# 1. YunWu.ai 故障，切换到NexusAI
vim /root/02-production/gemini-proxy/.env
# 修改: PROVIDER=nexusai

# 2. 重启
systemctl restart gemini-proxy

# 3. 验证
curl https://gemini3.aihang365.com/health
```

### 场景2: 临时测试新供应商

```bash
# 1. 配置自定义供应商
vim .env
CUSTOM_BASE_URL=https://new-provider.com
CUSTOM_API_KEY=test-key

# 2. 切换
PROVIDER=custom

# 3. 重启测试
systemctl restart gemini-proxy

# 4. 如果测试失败，快速回滚
PROVIDER=yunwu
systemctl restart gemini-proxy
```

### 场景3: 成本优化切换

```bash
# 根据不同供应商的价格策略，灵活切换
# 比如: YunWu.ai便宜 → 使用yunwu
#      NexusAI稳定 → 使用nexusai
```

---

## ⚠️ 注意事项

1. **修改.env后必须重启服务**
   ```bash
   systemctl restart gemini-proxy
   ```

2. **API Key保密**
   - .env文件权限: `chmod 600 .env`
   - 不要提交到Git仓库

3. **健康检查**
   - 切换后立即检查: `/health` 端点
   - 确认 `provider` 字段已更新

4. **日志监控**
   - 切换时查看日志: `journalctl -u gemini-proxy -f`
   - 确保没有错误信息

---

## 🔍 故障排查

### 问题1: 切换后服务无法启动

```bash
# 查看错误日志
journalctl -u gemini-proxy -n 50

# 常见原因:
# - API Key未配置或无效
# - BASE_URL格式错误
# - PROVIDER值拼写错误
```

### 问题2: API调用失败

```bash
# 1. 检查健康状态
curl https://gemini3.aihang365.com/health

# 2. 测试供应商连通性
curl -I https://yunwu.ai  # 或其他供应商URL

# 3. 验证API Key
# 直接调用供应商API测试
```

### 问题3: 配置未生效

```bash
# 确保重启服务
systemctl restart gemini-proxy

# 清除systemd缓存
systemctl daemon-reload
systemctl restart gemini-proxy
```

---

## 📚 参考架构

```
┌─────────────────┐
│   本地客户端     │
│   gemini3       │
└────────┬────────┘
         │ HTTPS
         ↓
┌─────────────────────────┐
│  Gemini Proxy Server    │
│  (82.29.54.80)         │
│  ┌──────────────────┐  │
│  │   .env配置       │  │
│  │  PROVIDER=yunwu  │  │
│  └──────────────────┘  │
│         ↓               │
│  ┌──────────────────┐  │
│  │  供应商路由       │  │
│  │  - yunwu         │  │
│  │  - nexusai       │  │
│  │  - custom        │  │
│  └──────────────────┘  │
└────────┬────────────────┘
         │
    根据PROVIDER选择
         │
    ┌────┴─────┬──────────┐
    ↓          ↓          ↓
┌────────┐ ┌────────┐ ┌────────┐
│YunWu.ai│ │NexusAI │ │ Custom │
└────────┘ └────────┘ └────────┘
```

---

**维护者**: Mason
**部署位置**: /root/02-production/gemini-proxy/
**文档更新**: 2025-12-10
