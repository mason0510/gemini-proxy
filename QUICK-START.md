# 快速开始指南

## ✅ 配置完成

你的 gemini-cli 已配置为使用本地 gemini-proxy，所有环境变量已自动注入。

## 🔧 每次打开新终端需要做的

**方法 1：重新加载配置（推荐）**
```bash
source ~/.zshrc
```

**方法 2：直接设置环境变量**
```bash
export GOOGLE_GEMINI_BASE_URL="http://localhost:4000"
export GEMINI_API_KEY="proxy"
```

**方法 3：什么都不做**
- 打开新的终端窗口，会自动加载 ~/.zshrc

## 📋 验证配置

```bash
# 1. 检查环境变量
echo $GOOGLE_GEMINI_BASE_URL  # 应该输出: http://localhost:4000
echo $GEMINI_API_KEY           # 应该输出: proxy

# 2. 检查 proxy 是否运行
gemini-status

# 3. 测试调用
gemini-test
```

## 🚀 使用 Gemini CLI

### 方式 1：单次查询（推荐用于简单问题）

```bash
gemini3 "什么是量子计算？"
```

### 方式 2：交互式对话

```bash
# Gemini 2.5 Flash（快速）
gemini-chat

# Gemini 3 Pro（带思维链）
gemini-chat-3
# 或简写
g3
```

### 方式 3：直接调用 gemini 命令

```bash
# 需要先设置环境变量（如果还没设置）
export GOOGLE_GEMINI_BASE_URL="http://localhost:4000"
export GEMINI_API_KEY="proxy"

# 然后调用
gemini -m gemini-2.5-flash
```

## 🔄 切换供应商

```bash
# 1. 查看当前供应商
gemini-status

# 2. 切换供应商
gemini-switch nexusai  # 或 yunwu, packy, packy-gemini-cli

# 3. 重启 proxy 使配置生效
gemini-restart

# 4. 测试
gemini-test
```

## 📊 可用命令总览

| 命令 | 功能 | 需要 source ~/.zshrc |
|------|------|---------------------|
| `gemini-status` | 查看当前供应商 | ✅ 是 |
| `gemini-providers` | 列出所有供应商 | ✅ 是 |
| `gemini-switch <名称>` | 切换供应商 | ✅ 是 |
| `gemini-restart` | 重启 proxy | ✅ 是 |
| `gemini-test` | 测试供应商 | ✅ 是 |
| `gemini3 "问题"` | 单次查询 | ✅ 是 |
| `gemini-chat` | 交互式对话 | ✅ 是 |
| `gemini-chat-3` / `g3` | 交互式对话（Pro） | ✅ 是 |

## 🐛 常见问题

### 问题 1: `command not found: gemini-switch`

**原因**：当前终端还没加载最新配置

**解决**：
```bash
source ~/.zshrc
```

### 问题 2: `GEMINI_API_KEY environment variable not found`

**原因**：环境变量没有设置

**解决**：
```bash
# 方法 1: 重新加载配置
source ~/.zshrc

# 方法 2: 手动设置
export GOOGLE_GEMINI_BASE_URL="http://localhost:4000"
export GEMINI_API_KEY="proxy"
```

### 问题 3: Proxy 没有运行

**现象**：`curl: (7) Failed to connect to localhost port 4000`

**解决**：
```bash
gemini-restart
```

### 问题 4: 切换供应商不生效

**原因**：切换后没有重启 proxy

**解决**：
```bash
gemini-switch nexusai
gemini-restart  # 必须执行这步
```

## 📝 ~/.zshrc 配置说明

已添加的配置：

```bash
# 1. 环境变量（自动注入）
export GOOGLE_GEMINI_BASE_URL="http://localhost:4000"
export GEMINI_API_KEY="proxy"

# 2. 快捷命令
alias gemini-chat='...'
alias gemini-chat-3='...'
alias g3='gemini-chat-3'

# 3. 管理函数
gemini-status()      # 查看状态
gemini-providers()   # 列出供应商
gemini-switch()      # 切换供应商
gemini-restart()     # 重启 proxy
gemini-test()        # 测试供应商
gemini3()            # 单次查询
```

## 🎯 完整工作流示例

```bash
# 第一次使用（打开新终端后）
source ~/.zshrc

# 检查状态
gemini-status

# 使用（单次查询）
gemini3 "解释什么是区块链"

# 使用（交互式）
gemini-chat

# 切换供应商
gemini-switch nexusai
gemini-restart

# 再次测试
gemini-test
```

## 🔗 相关文档

- **详细使用指南**: [LOCAL-USAGE.md](LOCAL-USAGE.md)
- **项目 README**: [README.md](README.md)
- **管理 API 文档**: [ADMIN-API.md](ADMIN-API.md)

---

**配置日期**: 2025-12-18
**Proxy 端口**: 4000
**配置文件**: ~/.zshrc
