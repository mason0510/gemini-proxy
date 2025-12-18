# Gemini Proxy

<div align="center">

**A flexible proxy server for Google Gemini API with multi-provider support**

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Flask](https://img.shields.io/badge/Flask-3.0+-lightgrey.svg)](https://flask.palletsprojects.com/)

[Features](#-features) •
[Quick Start](#-quick-start) •
[Usage](#-usage) •
[API](#-api-endpoints) •
[Contributing](#-contributing)

English | [简体中文](README_CN.md)

</div>

---

## 🎯 What is Gemini Proxy?

Gemini Proxy is a lightweight API gateway that allows you to:

- **Switch between multiple Gemini API providers** without changing your client code
- **Centralized API key management** - configure once, use everywhere
- **High availability** - auto-failover between providers
- **Cost optimization** - easily switch to cheaper providers

## ✨ Features

- 🔄 **Multi-Provider Support** - Seamlessly switch between different Gemini API providers
- 🚀 **Zero Client Changes** - Your apps/tools keep working with the same endpoint
- 🎛️ **Admin API** - Switch providers via HTTP API (no server SSH needed)
- 📊 **Health Monitoring** - Built-in health check endpoint
- 🔧 **Easy Configuration** - Simple `.env` file configuration
- 🛡️ **Production Ready** - Includes systemd service file and deployment scripts

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- pip

### Installation

```bash
# Clone the repository
git clone https://github.com/mason0510/gemini-proxy.git
cd gemini-proxy

# Install dependencies
pip install -r requirements.txt

# Copy example config
cp .env.example .env

# Edit .env and add your API keys
nano .env
```

### Configuration

Edit `.env` file:

```bash
# ==================== Service Configuration ====================
PORT=4000
LOG_LEVEL=info

# ==================== Provider Selection ====================
# Options: yunwu | nexusai | packy | packy-gemini-cli | custom
PROVIDER=yunwu

# ==================== Provider API Keys ====================
# Add your API keys for each provider you want to use

# YunWu.ai
YUNWU_BASE_URL=https://yunwu.ai
YUNWU_API_KEY=your-yunwu-api-key-here

# NexusAI
NEXUSAI_BASE_URL=https://nexusai.aihang365.com
NEXUSAI_API_KEY=your-nexusai-api-key-here

# Packy
PACKY_BASE_URL=https://www.packyapi.com
PACKY_API_KEY=your-packy-api-key-here

# Packy Gemini CLI (Enterprise)
PACKY_GEMINI_CLI_BASE_URL=https://www.packyapi.com
PACKY_GEMINI_CLI_API_KEY=your-packy-enterprise-key-here

# Custom Provider
CUSTOM_BASE_URL=
CUSTOM_API_KEY=
```

### Run

```bash
# Start the server
python3 gemini-proxy.py

# Or use the systemd service (production)
sudo systemctl start gemini-proxy
```

## 📖 Usage

### Basic API Call

```bash
curl -X POST http://localhost:4000/v1beta/models/gemini-3-pro-preview:generateContent \
  -H 'x-goog-api-key: any-key' \
  -H 'Content-Type: application/json' \
  -d '{
    "contents": [{
      "parts": [{
        "text": "Hello, explain quantum computing in simple terms"
      }]
    }]
  }'
```

### Health Check

```bash
curl http://localhost:4000/health
```

Response:
```json
{
  "status": "ok",
  "provider": "yunwu",
  "base_url": "https://yunwu.ai",
  "port": 4000,
  "version": "v2.3"
}
```

### Switch Provider (via Script)

```bash
./switch-provider.sh nexusai
```

### Switch Provider (via API)

```bash
# List all providers
curl http://localhost:4000/admin/providers

# Switch to a different provider
curl -X POST http://localhost:4000/admin/switch \
  -H 'Content-Type: application/json' \
  -d '{"provider": "nexusai"}'

# Restart service to apply changes
sudo systemctl restart gemini-proxy
```

## 🔌 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check and current provider info |
| `/admin/providers` | GET | List all configured providers |
| `/admin/switch` | POST | Switch to a different provider |
| `/v1beta/models/*` | GET/POST | Proxy to Gemini API (native format) |

### Admin API Examples

**List Providers:**
```bash
curl http://localhost:4000/admin/providers | jq '.'
```

**Switch Provider:**
```bash
curl -X POST http://localhost:4000/admin/switch \
  -H 'Content-Type: application/json' \
  -d '{"provider": "packy"}'
```

## 🏗️ Architecture

```
┌─────────────────┐
│  Your App/CLI   │
└────────┬────────┘
         │ HTTPS
         ↓
┌─────────────────────┐
│  Gemini Proxy       │
│  (localhost:4000)   │
│                     │
│  ┌──────────────┐  │
│  │ Provider     │  │
│  │ Router       │  │
│  └──────────────┘  │
└────────┬────────────┘
         │
    ┌────┴─────┬──────────┐
    ↓          ↓          ↓
┌────────┐ ┌────────┐ ┌────────┐
│ YunWu  │ │NexusAI │ │ Packy  │
└────────┘ └────────┘ └────────┘
```

## 🛠️ Production Deployment

### Using systemd

1. Copy service file:
```bash
sudo cp gemini-proxy.service /etc/systemd/system/
```

2. Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable gemini-proxy
sudo systemctl start gemini-proxy
```

3. Check status:
```bash
sudo systemctl status gemini-proxy
```

### With Reverse Proxy (Nginx/Caddy)

Example Caddy configuration:
```
gemini.yourdomain.com {
    reverse_proxy localhost:4000
}
```

## 📝 Configuration Files

- `.env` - Main configuration (gitignored)
- `.env.example` - Example configuration template
- `gemini-proxy.service` - systemd service file
- `switch-provider.sh` - Provider switching script
- `ADMIN-API.md` - Detailed admin API documentation

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Built with [Flask](https://flask.palletsprojects.com/)
- Inspired by the need for flexible API provider management
- Thanks to all contributors and users

## 📮 Support

If you have any questions or run into issues, please:
- Open an [Issue](https://github.com/mason0510/gemini-proxy/issues)
- Check existing issues for solutions
- Read the [Admin API Documentation](ADMIN-API.md)

---

<div align="center">
Made with ❤️ by Mason
</div>
