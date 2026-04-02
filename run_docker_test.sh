#!/bin/bash
# ============================================
#  CSV Cleaner CLI — 一键构建 & 测试脚本
# ============================================

set -e

TASK_DIR="csv-cleaner-cli"
IMAGE_NAME="csv-cleaner-test"

echo "============================================"
echo "  Step 1: 构建 Docker 镜像"
echo "============================================"
docker build -f "csv-cleaner-cli/environment/Dockerfile" -t "csv-cleaner-test" "csv-cleaner-cli"
echo ""

echo "============================================"
echo "  Step 2: 在容器中运行评测"
echo "============================================"
docker run --rm "$IMAGE_NAME"
echo ""

echo "============================================"
echo "  Step 3: 清理镜像（可选）"
echo "============================================"
echo "如需清理镜像，请手动执行:"
echo "  docker rmi $IMAGE_NAME"
echo ""
echo "✅ 全部完成！"
