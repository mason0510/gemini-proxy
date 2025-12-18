#!/bin/bash
# Gemini Proxy 供应商一键切换脚本
# 作者: Mason
# 日期: 2025-12-11

PROVIDER=$1
API_URL="https://gemini3.aihang365.com"
SERVER="root@your-server"  # Replace with your server SSH address

# 颜色定义
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

if [ -z "$PROVIDER" ]; then
  echo -e "${RED}❌ 错误: 缺少供应商参数${NC}"
  echo ""
  echo "用法: $0 <provider>"
  echo ""
  echo "可用供应商:"
  echo "  - yunwu              (默认，稳定可靠)"
  echo "  - nexusai            (支持gemini-3-pro-preview)"
  echo "  - packy              (详细元数据，含思考token)"
  echo "  - packy-gemini-cli   (为gemini-cli优化)"
  echo ""
  echo "示例:"
  echo "  $0 nexusai"
  echo "  $0 packy"
  echo "  $0 packy-gemini-cli"
  exit 1
fi

echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}   Gemini Proxy 供应商切换工具${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

# 1. 获取当前供应商
echo -e "${YELLOW}📊 当前状态:${NC}"
current_provider=$(curl -s $API_URL/health | jq -r '.provider')
echo -e "   供应商: ${GREEN}$current_provider${NC}"
echo ""

# 2. 调用切换API
echo -e "${YELLOW}🔄 切换到: $PROVIDER${NC}"
response=$(curl -s -X POST $API_URL/admin/switch \
  -H 'Content-Type: application/json' \
  -d "{\"provider\":\"$PROVIDER\"}")

# 检查是否成功
if echo "$response" | jq -e '.success' > /dev/null 2>&1; then
  echo -e "${GREEN}✅ API调用成功${NC}"
  echo ""

  # 3. 重启服务
  echo -e "${YELLOW}🔧 重启服务...${NC}"
  ssh $SERVER "systemctl restart gemini-proxy" 2>/dev/null

  if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ 服务已重启${NC}"
    sleep 2
    echo ""

    # 4. 验证结果
    echo -e "${YELLOW}✓ 验证切换结果:${NC}"
    new_status=$(curl -s $API_URL/health)
    new_provider=$(echo "$new_status" | jq -r '.provider')
    new_base_url=$(echo "$new_status" | jq -r '.base_url')

    if [ "$new_provider" = "$PROVIDER" ]; then
      echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
      echo -e "${GREEN}✅ 切换成功！${NC}"
      echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
      echo ""
      echo -e "   供应商: ${GREEN}$new_provider${NC}"
      echo -e "   地址:   ${BLUE}$new_base_url${NC}"
      echo ""

      # 5. 测试调用
      echo -e "${YELLOW}🧪 测试API调用...${NC}"
      test_response=$(curl -s "$API_URL/v1beta/models/gemini-3-pro-preview:generateContent" \
        -H 'x-goog-api-key: test' \
        -H 'Content-Type: application/json' \
        -d '{"contents":[{"parts":[{"text":"100+200=?"}]}]}')

      if echo "$test_response" | jq -e '.candidates[0].content.parts[0].text' > /dev/null 2>&1; then
        answer=$(echo "$test_response" | jq -r '.candidates[0].content.parts[0].text')
        echo -e "${GREEN}✅ API测试成功${NC}"
        echo -e "   答案: ${answer:0:50}..."
      else
        echo -e "${RED}⚠️  API测试失败${NC}"
        echo "$test_response" | jq '.' 2>/dev/null || echo "$test_response"
      fi

      echo ""
      echo -e "${GREEN}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
      exit 0
    else
      echo -e "${RED}❌ 验证失败: 供应商未切换${NC}"
      echo -e "   期望: $PROVIDER"
      echo -e "   实际: $new_provider"
      exit 1
    fi
  else
    echo -e "${RED}❌ 服务重启失败${NC}"
    echo "请手动执行: ssh $SERVER \"systemctl restart gemini-proxy\""
    exit 1
  fi
else
  echo -e "${RED}❌ 切换失败${NC}"
  echo ""
  error_msg=$(echo "$response" | jq -r '.error' 2>/dev/null)
  if [ "$error_msg" != "null" ] && [ -n "$error_msg" ]; then
    echo -e "错误信息: ${RED}$error_msg${NC}"
  else
    echo "$response"
  fi
  exit 1
fi
