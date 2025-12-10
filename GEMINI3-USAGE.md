# Gemini CLI 使用指南

**日期**: 2025-12-10
**API**: yunwu.ai
**支持模型**: gemini-3-pro-preview, gemini-2.5-flash
**远程服务**: https://gemini3.aihang365.com（美国服务器，稳定可靠）

---

## 🚀 快速开始

### 方式1: gemini3 单次查询（推荐）⭐

```bash
# 简单快速查询（gemini-3-pro-preview）
gemini3 "What is 100+200?"
# 输出: 100 + 200 = **300**

# 复杂推理
gemini3 "Explain quantum computing in simple terms"

# 代码生成
gemini3 "Write a Python function to calculate fibonacci numbers"
```

---

## 📊 功能对比

| 方式 | 速度 | 稳定性 | 交互 | 模型 | 部署位置 |
|------|------|--------|------|------|---------|
| **gemini3命令** ⭐ | ⚡快 | ✅稳定 | ❌单次 | gemini-3-pro-preview | 🌐 远程 |
| **gemini-chat** | ⚡快 | ⚠️CLI限制 | ✅交互式 | gemini-2.5-flash | 🌐 远程 |
| **gemini-chat-3 (g3)** | 🐌慢 | ⚠️CLI超时 | ✅交互式 | gemini-3-pro-preview | 🌐 远程 |
| **curl直接调用** | ⚡快 | ✅稳定 | ❌单次 | 任意 | 🌐 远程 |

## 🌐 远程服务架构

```
本地 Mac (你的电脑)
  ↓ gemini3 命令
  ↓ HTTPS加密传输
美国服务器 (82.29.54.80)
  ├─ 域名: gemini3.aihang365.com
  ├─ Caddy反向代理 (自动HTTPS)
  ├─ Gemini Proxy服务 (systemd管理)
  └─ 开机自启动、故障自动重启
  ↓
yunwu.ai API
  └─ Gemini 3 Pro / Gemini 2.5 Flash

优势:
✅ 不依赖本地服务，更稳定
✅ HTTPS加密，安全可靠
✅ 7x24小时运行
✅ 自动重启和故障恢复
```

## 🛠️ 服务管理（服务器端）

```bash
# SSH到美国服务器
ssh root@82.29.54.80

# 查看服务状态
systemctl status gemini-proxy

# 重启服务
systemctl restart gemini-proxy

# 查看日志
journalctl -u gemini-proxy -f
```

---

## 🔑 配置说明

### 环境变量（已配置在~/.zshrc）

```bash
export YUNWU_BASE_URL="https://yunwu.ai"
export YUNWU_API_KEY="sk-CpgM5ocN80FAThgLn7dEQH59WzGcKhKZTuGZNxrXjWeXdMD2"
```

### API密钥管理

```bash
# 查看当前配置
echo $YUNWU_API_KEY

# 临时更换（当前会话）
export YUNWU_API_KEY="new-key"

# 永久更换（编辑~/.zshrc）
vim ~/.zshrc  # 找到YUNWU_API_KEY那行修改
source ~/.zshrc
```

---

## 💡 使用示例

### 数学计算

```bash
$ gemini3 "Calculate 777+888"
777 + 888 = **1665**

$ gemini3 "What is the square root of 144?"
The square root of 144 is **12**.
```

### 代码生成

```bash
$ gemini3 "Write a Python function to reverse a string"
```python
def reverse_string(text):
    """Reverses a given string."""
    return text[::-1]

# Example usage
original = "Hello, World!"
reversed_text = reverse_string(original)
print(reversed_text)  # Output: !dlroW ,olleH
```
```

### 知识问答

```bash
$ gemini3 "What is the difference between AI and ML?"
[完整解释输出...]
```

### 文本处理

```bash
$ gemini3 "Summarize this: [长文本]"
$ gemini3 "Translate to Chinese: Hello world"
$ gemini3 "Fix grammar: me goes to store yesterday"
```

---

## 🎯 Gemini-3特性

### 思维链（Thought Signature）

Gemini-3会显示思考过程：

```json
{
  "thought": true,
  "text": "**分析问题** 我正在思考如何解答..."
},
{
  "text": "最终答案：...",
  "thoughtSignature": "加密的思维过程签名"
}
```

### Token统计

```json
{
  "promptTokenCount": 10,
  "candidatesTokenCount": 50,
  "thoughtsTokenCount": 120,  // Gemini-3特有
  "totalTokenCount": 180
}
```

---

## 🔧 高级用法

### 完整响应查看

```bash
# 查看完整JSON（包括思维过程）
curl -s "https://yunwu.ai/v1beta/models/gemini-3-pro-preview:generateContent" \
  -H "x-goog-api-key: ${YUNWU_API_KEY}" \
  -H "Content-Type: application/json" \
  -d '{"contents":[{"parts":[{"text":"你的问题"}]}]}' \
  | jq '.'
```

### 流式响应

```bash
curl -s "https://yunwu.ai/v1beta/models/gemini-3-pro-preview:streamGenerateContent?alt=sse" \
  -H "x-goog-api-key: ${YUNWU_API_KEY}" \
  -H "Content-Type: application/json" \
  -d '{"contents":[{"parts":[{"text":"你的问题"}]}]}'
```

### 多轮对话

```bash
# 保存对话历史
curl -s "https://yunwu.ai/v1beta/models/gemini-3-pro-preview:generateContent" \
  -H "x-goog-api-key: ${YUNWU_API_KEY}" \
  -H "Content-Type: application/json" \
  -d '{
    "contents": [
      {"role":"user","parts":[{"text":"Tell me about cats"}]},
      {"role":"model","parts":[{"text":"Cats are..."}]},
      {"role":"user","parts":[{"text":"What about dogs?"}]}
    ]
  }' | jq -r '.candidates[0].content.parts[-1].text'
```

---

## 🐛 故障排查

### 问题1: 命令不存在

```bash
# 重新加载配置
source ~/.zshrc

# 验证函数已加载
type gemini3
```

### 问题2: API密钥失效

```bash
# 测试API连接
curl -s "https://yunwu.ai/v1beta/models/gemini-2.5-flash:generateContent" \
  -H "x-goog-api-key: ${YUNWU_API_KEY}" \
  -H "Content-Type: application/json" \
  -d '{"contents":[{"parts":[{"text":"test"}]}]}' \
  | jq '.error // "OK"'
```

### 问题3: 输出格式问题

```bash
# 确保jq已安装
brew install jq

# 不使用jq（查看原始JSON）
curl -s "https://yunwu.ai/v1beta/models/gemini-3-pro-preview:generateContent" \
  -H "x-goog-api-key: ${YUNWU_API_KEY}" \
  -H "Content-Type: application/json" \
  -d '{"contents":[{"parts":[{"text":"test"}]}]}'
```

---

## 📚 相关资源

- **API文档**: https://yunwu.ai
- **配置文件**: `~/.zshrc` (行376-384)
- **测试报告**: `~/bin/GEMINI-PROXY-TEST-RESULT.md`
- **代理脚本**: `~/bin/gemini-proxy.py`

---

## ✅ 验证结果

**测试时间**: 2025-12-10
**测试模型**: gemini-3-pro-preview
**测试结果**: ✅ 完全可用

```bash
$ gemini3 "777+888"
777 + 888 = **1665** ✅

$ gemini3 "100+200"
100 + 200 = **300** ✅
```

**推荐**: 日常使用直接用 `gemini3` 命令，快速稳定！
