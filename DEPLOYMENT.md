# Gemini Proxy 部署文档

**版本**: v2.2
**日期**: 2025-12-10
**部署位置**: 美国服务器 82.29.54.80

---

## 服务架构

```
本地客户端 (gemini-cli)
    ↓ HTTPS
gemini3.aihang365.com (Caddy, 自动HTTPS)
    ↓ HTTP
gemini-proxy (Flask, localhost:4000)
    ↓ HTTPS
上游供应商 (yunwu.ai / nexusai / custom)
```

---

## 生产环境配置

### 服务器信息
- **IP**: 82.29.54.80
- **域名**: gemini3.aihang365.com
- **DNS**: Cloudflare (DNS only, 不开橙色云)
- **SSL**: Let's Encrypt (Caddy自动管理)

### 服务管理

#### systemd 服务配置
**文件**: `/etc/systemd/system/gemini-proxy.service`

```ini
[Unit]
Description=Gemini Proxy Service
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/root/02-production/gemini-proxy
ExecStart=/usr/bin/python3 /root/02-production/gemini-proxy/gemini-proxy.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

#### 常用命令
```bash
# 重启服务
systemctl restart gemini-proxy

# 查看状态
systemctl status gemini-proxy

# 查看日志
journalctl -u gemini-proxy -f

# 查看最近50行日志
journalctl -u gemini-proxy -n 50 --no-pager
```

### Caddy 反向代理配置

**文件**: `/etc/caddy/Caddyfile`

```caddyfile
# ========== Gemini Proxy 服务 ==========
gemini3.aihang365.com {
    reverse_proxy localhost:4000 {
        flush_interval -1
        transport http {
            read_timeout 600s
            write_timeout 600s
            dial_timeout 30s
            response_header_timeout 600s
        }
    }
}
```

**重载配置**:
```bash
systemctl reload caddy
```

---

## 本地配置

### 环境变量 (~/.zshrc)

```bash
# Gemini API Keys
export YUNWU_BASE_URL="https://yunwu.ai"
export YUNWU_API_KEY="sk-CpgM5ocN80FAThgLn7dEQH59WzGcKhKZTuGZNxrXjWeXdMD2"

# Gemini交互模式（使用远程服务器）
alias gemini-chat='export GOOGLE_GEMINI_BASE_URL="https://gemini3.aihang365.com" && export GEMINI_API_KEY="test" && /Users/houzi/.npm-temp/bin/gemini -m gemini-2.5-flash'
alias gemini-chat-3='export GOOGLE_GEMINI_BASE_URL="https://gemini3.aihang365.com" && export GEMINI_API_KEY="test" && /Users/houzi/.npm-temp/bin/gemini -m gemini-3-pro-preview'
alias g3='gemini-chat-3'

# Gemini-3直接调用
gemini3() {
    local prompt="$1"
    curl -s "https://gemini3.aihang365.com/v1beta/models/gemini-3-pro-preview:generateContent" \
        -H "x-goog-api-key: ${YUNWU_API_KEY}" \
        -H "Content-Type: application/json" \
        -d "{\"contents\":[{\"parts\":[{\"text\":\"${prompt}\"}]}]}" \
        | jq -r '.candidates[0].content.parts[-1].text'
}
```

---

## 故障排查

### 1. 服务无法启动

```bash
# 查看详细错误
journalctl -u gemini-proxy -n 50

# 检查配置文件
cat /root/02-production/gemini-proxy/.env

# 手动测试
cd /root/02-production/gemini-proxy
python3 gemini-proxy.py
```

### 2. SSL 证书问题

```bash
# 查看 Caddy 日志
journalctl -u caddy -f

# 手动触发证书获取
caddy reload --config /etc/caddy/Caddyfile
```

### 3. 502 Bad Gateway

```bash
# 检查 gemini-proxy 是否运行
systemctl status gemini-proxy

# 检查端口监听
netstat -tlnp | grep 4000

# 测试本地连接
curl http://localhost:4000/health
```

---

## 版本历史

### v2.2 (2025-12-10)
- ✅ 修复 SSE 流式响应问题
- ✅ 简化响应头处理
- ✅ 兼容 Flask 3.x

### v2.0 (2025-12-10)
- ✅ 多供应商支持（yunwu / nexusai / custom）
- ✅ .env 配置文件
- ✅ 健康检查端点

---

**维护者**: Mason
**最后更新**: 2025-12-10
