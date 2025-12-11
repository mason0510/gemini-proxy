# Packy API Keys 说明

**更新日期**: 2025-12-11

## 🔑 API Key 配置

| 用途 | 分组 | API Key | 状态 |
|------|------|---------|------|
| **通用Packy** | 默认 | sk-awzCromJLOfzNCanAMLL8MWzD6Ia1WYpSEsGX5hrhZBDsgyE | ✅ 可用 |
| **Gemini CLI** | gemini-cli | sk-33cKoqfVQpLMwPxx5te6cnO1Xs16LivkjvhBRM7EwAwpWJhp | ⚠️ 模型未配置 |
| **Gemini 企业** | 企业分组 | sk-0vIW0fUt3mj4Vi5w6fJmaP8tGD8zquXuJzqR2Gq2OZsUKQiT | ✅ **当前使用** |

## 📊 测试结果

### 通用Packy (默认分组)
```bash
API Key: sk-awzCromJLOfzNCanAMLL8MWzD6Ia1WYpSEsGX5hrhZBDsgyE
测试结果: ✅ 可用
模型支持: gemini-3-pro-preview
返回格式: 完整元数据 + 思考token
```

### Gemini CLI (gemini-cli分组)
```bash
API Key: sk-33cKoqfVQpLMwPxx5te6cnO1Xs16LivkjvhBRM7EwAwpWJhp
测试结果: ❌ 不可用
错误: "分组 gemini-cli 下模型 gemini-3-pro-preview 无可用渠道"
问题: 后台未配置gemini-3-pro-preview模型
```

### Gemini 企业 (企业分组) ⭐ 当前使用
```bash
API Key: sk-0vIW0fUt3mj4Vi5w6fJmaP8tGD8zquXuJzqR2Gq2OZsUKQiT
测试结果: ✅ 可用
模型支持: gemini-3-pro-preview
返回格式: 完整元数据 + 思考token (680 tokens)
响应质量: 优秀
```

## 🎯 当前配置

**生产环境** (`packy-gemini-cli` 供应商):
- Base URL: https://www.packyapi.com
- API Key: Gemini 企业版 (sk-0vIW...QiT)
- 模型: gemini-3-pro-preview
- 状态: ✅ 运行正常

## 🔄 切换方法

```bash
# 使用通用Packy（默认分组）
./switch-provider.sh packy

# 使用Gemini企业版（推荐）
./switch-provider.sh packy-gemini-cli
```

## 📝 配置文件位置

- 本地: `/Users/houzi/code/02-production/gemini-proxy/.env`
- 服务器: `/root/02-production/gemini-proxy/.env`

---

**维护者**: Mason
**最后更新**: 2025-12-11 23:15
