#!/usr/bin/env bash
# ==============================================================================
# Webeye Client Demo Generator - 本地与云端环境自检及双模式启动脚本
# 吸收自 gcloud-agents-cli-setup 探针能力，支持：
#   1. --check       : 检查本地 Web 运行环境 (Python3/Node) 与 GCP Cloud Run 部署凭证
#   2. --serve <dir> : 零依赖秒级拉起本地高保真 Demo 网站 (默认端口 8080)
#   3. --deploy <dir>: 一键将生成的静态/全栈 Demo 网站部署至 Google Cloud Run (热实例保活)
# ==============================================================================
set -euo pipefail

MODE="${1:---check}"
TARGET_DIR="${2:-.}"
PORT="${DEMO_PORT:-8080}"

# 自动兼容 macOS 常见工具路径（使用 $HOME 动态变量，杜绝硬编码个人路径）
for bin_dir in /Library/Frameworks/Python.framework/Versions/*/bin "$HOME/.local/bin" "$HOME/Downloads/google-cloud-sdk/bin" "$HOME/google-cloud-sdk/bin" "/opt/homebrew/bin"; do
  if [ -d "$bin_dir" ] && [[ ":$PATH:" != *":$bin_dir:"* ]]; then
    export PATH="$bin_dir:$PATH"
  fi
done

echo "[Trace: Guyue/DemoEnvProbe] 启动演示环境与云端工具链探针 (Mode: $MODE)..."

check_local_runtime() {
  echo "============================================================"
  echo " 1. 本地零依赖 Web 演示运行时检查 (Local Web Runtime)"
  echo "============================================================"
  if command -v python3 >/dev/null 2>&1; then
    echo "✅ Python3 已就绪: $(command -v python3) ($(python3 --version 2>&1))"
  else
    echo "❌ 未检测到 Python3，请先安装 Python 3.9+。"
    return 1
  fi

  if command -v node >/dev/null 2>&1; then
    echo "✅ Node.js 已就绪: $(command -v node) ($(node --version 2>&1))"
  else
    echo "ℹ️  未检测到 Node.js（纯 Web 零依赖模式可直接使用 Python3 HTTP Server 运行）"
  fi
}

check_gcloud_env() {
  echo ""
  echo "============================================================"
  echo " 2. Google Cloud CLI (gcloud) & Agents CLI 状态检查 (可选云端部署)"
  echo "============================================================"
  if command -v gcloud >/dev/null 2>&1; then
    echo "✅ gcloud 已安装: $(command -v gcloud)"
    gcloud --version | head -n 1
  else
    echo "ℹ️  gcloud 未安装（仅影响 Cloud Run 云端一键部署，不影响本地零依赖演示）"
    return 0
  fi

  # 检查 ~/.zshrc 中的 GOOGLE_APPLICATION_CREDENTIALS 悬空文件陷阱
  if [ -f "$HOME/.zshrc" ]; then
    GAC_LINE=$(grep -E "^export GOOGLE_APPLICATION_CREDENTIALS=" "$HOME/.zshrc" || true)
    if [ -n "$GAC_LINE" ]; then
      GAC_PATH=$(echo "$GAC_LINE" | sed -E 's/^export GOOGLE_APPLICATION_CREDENTIALS=["'\'']?([^"'\'']+)["'\'']?.*$/\1/')
      if [ -f "$GAC_PATH" ]; then
        echo "✅ GOOGLE_APPLICATION_CREDENTIALS 凭证文件有效"
      else
        echo "⚠️  警告: ~/.zshrc 中的 GOOGLE_APPLICATION_CREDENTIALS 指向不存在的文件，可能导致云端鉴权失败！"
      fi
    fi
  fi

  ACTIVE_ACCOUNT=$(gcloud auth list --filter=status:ACTIVE --format="value(account)" 2>/dev/null || true)
  ACTIVE_PROJECT=$(gcloud config get-value project 2>/dev/null || true)
  echo "▸ 当前活跃账号: ${ACTIVE_ACCOUNT:-未登录}"
  echo "▸ 当前绑定项目: ${ACTIVE_PROJECT:-未设置}"

  if command -v agents-cli >/dev/null 2>&1; then
    echo "✅ Google Agents CLI (agents-cli) 已就绪: $(agents-cli --version 2>/dev/null || echo 'installed')"
  else
    echo "ℹ️  agents-cli 未安装（如需扩展 ADK 智能体可使用 python3 -m pip install -U google-agents-cli 安装）"
  fi
}

serve_local_demo() {
  local dir="$1"
  if [ ! -f "$dir/index.html" ]; then
    echo "❌ 错误: 目标目录 '$dir' 下未找到 index.html，请先生成 Demo 站点！"
    exit 1
  fi
  echo "🚀 [Local Mode] 正在启动零依赖客户演示站点: http://127.0.0.1:${PORT}"
  echo "💡 按 Ctrl+C 停止服务。"
  python3 -m http.server "$PORT" --bind 127.0.0.1 --directory "$dir"
}

deploy_cloud_run() {
  local dir="$1"
  local service_name="${CLOUD_RUN_SERVICE_NAME:-webeye-client-demo}"
  local region="${GCP_REGION:-asia-northeast1}"
  local min_instances="${MIN_INSTANCES:-1}"

  if ! command -v gcloud >/dev/null 2>&1; then
    echo "❌ 错误: 未找到 gcloud CLI，无法执行 Cloud Run 部署。请先运行 --check 检查环境。"
    exit 1
  fi

  if [ ! -f "$dir/index.html" ]; then
    echo "❌ 错误: 目标目录 '$dir' 下未找到 index.html。"
    exit 1
  fi

  # 若目标目录无 Dockerfile，自动生成轻量级 Nginx 容器配置用于静态高保真站点托管
  if [ ! -f "$dir/Dockerfile" ]; then
    cat << 'EOF' > "$dir/Dockerfile"
FROM nginx:alpine
COPY . /usr/share/nginx/html
EXPOSE 8080
RUN sed -i 's/listen  *80;/listen 8080;/g' /etc/nginx/conf.d/default.conf
CMD ["nginx", "-g", "daemon off;"]
EOF
    echo "✅ 已自动生成 Cloud Run 专用轻量 Dockerfile (端口 8080)"
  fi

  echo "🚀 [Cloud Mode] 正在部署至 Cloud Run (服务: $service_name, 区域: $region, 保活实例: $min_instances)..."
  gcloud run deploy "$service_name" \
    --source "$dir" \
    --region "$region" \
    --allow-unauthenticated \
    --min-instances "$min_instances" \
    --port 8080
}

case "$MODE" in
  --check)
    check_local_runtime
    check_gcloud_env
    ;;
  --serve)
    serve_local_demo "$TARGET_DIR"
    ;;
  --deploy)
    deploy_cloud_run "$TARGET_DIR"
    ;;
  *)
    echo "用法: bash check_and_serve.sh [--check | --serve <demo_dir> | --deploy <demo_dir>]"
    exit 1
    ;;
esac
