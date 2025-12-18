# Gemini Proxy

<div align="center">

**灵活的 Google Gemini API 代理服务器，支持多供应商切换**

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Flask](https://img.shields.io/badge/Flask-3.0+-lightgrey.svg)](https://flask.palletsprojects.com/)

[功能特性](#-功能特性) •
[快速开始](#-快速开始) •
[使用方法](#-使用方法) •
[API接口](#-api接口) •
[贡献指南](#-贡献指南)

简体中文 | [English](README_EN.md)

</div>

---

## 🎯 什么是 Gemini Proxy？

Gemini Proxy 是一个轻量级的 API 网关，可以让你：

- **在多个 Gemini API 供应商之间无缝切换**，无需修改客户端代码
- **集中管理 API 密钥** - 一次配置，到处使用
- **高可用性** - 供应商间自动故障切换
- **成本优化** - 轻松切换到更便宜的供应商

## ✨ 功能特性

- 🔄 **多供应商支持** - 在不同的 Gemini API 供应商之间无缝切换
- 🚀 **零客户端改动** - 你的应用/工具使用相同的端点继续工作
- 🎛️ **管理 API** - 通过 HTTP API 切换供应商（无需 SSH 登录服务器）
- 📊 **健康监控** - 内置健康检查端点
- 🔧 **简单配置** - 使用 `.env` 文件配置
- 🛡️ **生产就绪** - 包含 systemd 服务文件和部署脚本

## 🚀 快速开始

### 前置要求

- Python 3.8+
- pip

### 安装

```bash
# 克隆仓库
git clone https://github.com/mason0510/gemini-proxy.git
cd gemini-proxy

# 安装依赖
pip install -r requirements.txt

# 复制配置示例
cp .env.example .env

# 编辑 .env 文件并添加你的 API 密钥
nano .env
```

### 配置

编辑 `.env` 文件：

```bash
# ==================== 服务配置 ====================
PORT=4000
LOG_LEVEL=info

# ==================== 供应商选择 ====================
# 可选项: yunwu | nexusai | packy | packy-gemini-cli | custom
PROVIDER=yunwu

# ==================== 供应商 API 密钥 ====================
# 为你要使用的每个供应商添加 API 密钥

# YunWu.ai
YUNWU_BASE_URL=https://yunwu.ai
YUNWU_API_KEY=your-yunwu-api-key-here

# NexusAI
NEXUSAI_BASE_URL=https://nexusai.aihang365.com
NEXUSAI_API_KEY=your-nexusai-api-key-here

# Packy
PACKY_BASE_URL=https://www.packyapi.com
PACKY_API_KEY=your-packy-api-key-here

# Packy Gemini CLI（企业版）
PACKY_GEMINI_CLI_BASE_URL=https://www.packyapi.com
PACKY_GEMINI_CLI_API_KEY=your-packy-enterprise-key-here

# 自定义供应商
CUSTOM_BASE_URL=
CUSTOM_API_KEY=
```

### 运行

```bash
# 启动服务器
python3 gemini-proxy.py

# 或使用 systemd 服务（生产环境）
sudo systemctl start gemini-proxy
```

## 📖 使用方法

### 基本 API 调用

```bash
curl -X POST http://localhost:4000/v1beta/models/gemini-3-pro-preview:generateContent \
  -H 'x-goog-api-key: any-key' \
  -H 'Content-Type: application/json' \
  -d '{
    "contents": [{
      "parts": [{
        "text": "你好，用简单的话解释一下量子计算"
      }]
    }]
  }'
```

### 健康检查

```bash
curl http://localhost:4000/health
```

响应：
```json
{
  "status": "ok",
  "provider": "yunwu",
  "base_url": "https://yunwu.ai",
  "port": 4000,
  "version": "v2.3"
}
```

### 切换供应商（通过脚本）

```bash
./switch-provider.sh nexusai
```

### 切换供应商（通过 API）

```bash
# 列出所有供应商
curl http://localhost:4000/admin/providers

# 切换到其他供应商
curl -X POST http://localhost:4000/admin/switch \
  -H 'Content-Type: application/json' \
  -d '{"provider": "nexusai"}'

# 重启服务以应用更改
sudo systemctl restart gemini-proxy
```

## 🔌 API 接口

| 端点 | 方法 | 描述 |
|----------|--------|-------------|
| `/health` | GET | 健康检查和当前供应商信息 |
| `/admin/providers` | GET | 列出所有已配置的供应商 |
| `/admin/switch` | POST | 切换到其他供应商 |
| `/v1beta/models/*` | GET/POST | 代理到 Gemini API（原生格式） |

### 管理 API 示例

**列出供应商：**
```bash
curl http://localhost:4000/admin/providers | jq '.'
```

**切换供应商：**
```bash
curl -X POST http://localhost:4000/admin/switch \
  -H 'Content-Type: application/json' \
  -d '{"provider": "packy"}'
```

## 🏗️ 架构

```
┌─────────────────┐
│  你的应用/CLI   │
└────────┬────────┘
         │ HTTPS
         ↓
┌─────────────────────┐
│  Gemini Proxy       │
│  (localhost:4000)   │
│                     │
│  ┌──────────────┐  │
│  │ 供应商路由   │  │
│  └──────────────┘  │
└────────┬────────────┘
         │
    ┌────┴─────┬──────────┐
    ↓          ↓          ↓
┌────────┐ ┌────────┐ ┌────────┐
│ YunWu  │ │NexusAI │ │ Packy  │
└────────┘ └────────┘ └────────┘
```

## 🛠️ 生产环境部署

### 使用 systemd

1. 复制服务文件：
```bash
sudo cp gemini-proxy.service /etc/systemd/system/
```

2. 启用并启动：
```bash
sudo systemctl daemon-reload
sudo systemctl enable gemini-proxy
sudo systemctl start gemini-proxy
```

3. 检查状态：
```bash
sudo systemctl status gemini-proxy
```

### 使用反向代理（Nginx/Caddy）

Caddy 配置示例：
```
gemini.yourdomain.com {
    reverse_proxy localhost:4000
}
```

## 📝 配置文件

- `.env` - 主配置文件（已 gitignore）
- `.env.example` - 配置示例模板
- `gemini-proxy.service` - systemd 服务文件
- `switch-provider.sh` - 供应商切换脚本
- `ADMIN-API.md` - 详细的管理 API 文档

## 🤝 贡献指南

欢迎贡献！请随时提交 Pull Request。

1. Fork 本仓库
2. 创建你的特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交你的改动 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启一个 Pull Request

## 📄 开源协议

本项目采用 MIT 协议 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 🙏 致谢

- 基于 [Flask](https://flask.palletsprojects.com/) 构建
- 灵感来源于灵活管理 API 供应商的需求
- 感谢所有贡献者和用户

## 📮 支持

如果你有任何问题或遇到问题，请：
- 提交 [Issue](https://github.com/mason0510/gemini-proxy/issues)
- 查看现有 issues 寻找解决方案
- 阅读 [管理 API 文档](ADMIN-API.md)

---

<div align="center">
Made with ❤️ by Mason
</div>
