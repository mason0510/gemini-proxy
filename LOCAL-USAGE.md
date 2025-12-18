# 本地使用指南

本地 gemini-cli 已配置为使用 gemini-proxy，可以轻松切换供应商。

## 🚀 快速开始

### 1. 查看当前状态

```bash
gemini-status
```

输出示例：
```json
{
  "base_url": "https://yunwu.ai",
  "port": 4000,
  "provider": "yunwu",
  "status": "ok",
  "version": "v2.3"
}
```

### 2. 列出所有供应商

```bash
gemini-providers
```

### 3. 切换供应商

```bash
# 切换到 NexusAI
gemini-switch nexusai

# 切换到 Packy
gemini-switch packy

# 切换到 Packy Gemini CLI（优化版）
gemini-switch packy-gemini-cli

# 切换回 Yunwu
gemini-switch yunwu
```

### 4. 重启本地 Proxy

切换供应商后需要重启：

```bash
gemini-restart
```

### 5. 测试当前供应商

```bash
gemini-test
```

## 💬 使用 Gemini CLI

### 单次查询

```bash
# 使用 gemini-3-pro-preview
gemini3 "什么是量子计算？"

# 使用 gemini-2.5-flash（更快）
gemini-chat "你好"
```

### 交互式对话

```bash
# Gemini 2.5 Flash（推荐，快速稳定）
gemini-chat

# Gemini 3 Pro Preview（带思维链）
gemini-chat-3
# 或简写
g3
```

## 🔄 完整工作流示例

### 示例 1：切换供应商并测试

```bash
# 1. 查看当前供应商
gemini-status

# 2. 切换到 NexusAI
gemini-switch nexusai

# 3. 重启 proxy
gemini-restart

# 4. 测试
gemini-test

# 5. 使用
gemini3 "解释一下什么是区块链"
```

### 示例 2：对比不同供应商

```bash
# 测试 Yunwu
gemini-switch yunwu && gemini-restart
gemini3 "100+200=?"

# 测试 NexusAI
gemini-switch nexusai && gemini-restart
gemini3 "100+200=?"

# 测试 Packy
gemini-switch packy && gemini-restart
gemini3 "100+200=?"
```

## 📋 可用命令总览

| 命令 | 功能 | 示例 |
|------|------|------|
| `gemini-status` | 查看当前供应商状态 | `gemini-status` |
| `gemini-providers` | 列出所有可用供应商 | `gemini-providers` |
| `gemini-switch` | 切换供应商 | `gemini-switch nexusai` |
| `gemini-restart` | 重启本地 proxy | `gemini-restart` |
| `gemini-test` | 测试当前供应商 | `gemini-test` |
| `gemini3` | 单次查询（3-pro-preview） | `gemini3 "你好"` |
| `gemini-chat` | 交互式（2.5-flash） | `gemini-chat` |
| `gemini-chat-3` / `g3` | 交互式（3-pro-preview） | `g3` |

## 🎯 供应商选择建议

| 供应商 | 特点 | 适用场景 |
|--------|------|---------|
| **yunwu** | 稳定可靠，默认 | 日常使用 |
| **nexusai** | 支持最新模型 | 需要 gemini-3-pro-preview |
| **packy** | 详细元数据 | 需要 token 统计 |
| **packy-gemini-cli** | 为 CLI 优化 | gemini-cli 专用 |

## 🔧 故障排查

### 问题 1：命令不存在

```bash
# 重新加载配置
source ~/.zshrc
```

### 问题 2：端口占用

```bash
# 查看占用端口的进程
lsof -i :4000

# 强制杀死
kill -9 $(lsof -t -i:4000)

# 重启 proxy
gemini-restart
```

### 问题 3：切换供应商不生效

```bash
# 切换后一定要重启
gemini-switch nexusai
gemini-restart  # 必须执行
```

### 问题 4：API 返回错误

```bash
# 查看 proxy 日志
tail -f /tmp/gemini-proxy.log

# 检查 .env 配置
cat /Users/houzi/code/02-production/gemini-proxy/.env | grep PROVIDER
```

## 📝 配置文件位置

- **Proxy 配置**: `/Users/houzi/code/02-production/gemini-proxy/.env`
- **Shell 配置**: `~/.zshrc`
- **Proxy 日志**: `/tmp/gemini-proxy.log`
- **Proxy PID**: `/tmp/gemini-proxy.pid`

## 🚀 高级用法

### 自动启动本地 Proxy

添加到 `~/.zshrc`：

```bash
# 启动时自动启动 proxy（如果未运行）
if ! lsof -i :4000 > /dev/null 2>&1; then
    (cd /Users/houzi/code/02-production/gemini-proxy && \
     python3 gemini-proxy.py > /tmp/gemini-proxy.log 2>&1 &)
fi
```

### 查看实时日志

```bash
tail -f /tmp/gemini-proxy.log
```

### 直接调用 Gemini API

```bash
# 使用 proxy
curl -X POST http://localhost:4000/v1beta/models/gemini-3-pro-preview:generateContent \
  -H 'x-goog-api-key: proxy' \
  -H 'Content-Type: application/json' \
  -d '{"contents":[{"parts":[{"text":"你好"}]}]}' | jq -r '.candidates[0].content.parts[0].text'
```

---

**配置完成日期**: 2025-12-18
**最后更新**: 2025-12-18
