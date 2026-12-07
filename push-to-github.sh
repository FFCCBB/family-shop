#!/usr/bin/env bash
# 推送到 GitHub（HTTPS + Token）
# 用法：在 Git Bash 中运行  bash push-to-github.sh
# token 不写进脚本，由 Git 凭证管理器弹窗输入，只存系统凭证库。

set -euo pipefail

cd "$(dirname "$0")"

echo "=== 当前仓库状态 ==="
git status --short || true
echo

read -rp "GitHub 用户名: " GH_USER
read -rp "仓库名（建议 family-shop，需已在 GitHub 建好空仓库）: " GH_REPO

if [[ -z "$GH_USER" || -z "$GH_REPO" ]]; then
  echo "错误：用户名和仓库名不能为空"
  exit 1
fi

REMOTE_URL="https://github.com/${GH_USER}/${GH_REPO}.git"

# 已存在 origin 就更新，避免重复添加报错
if git remote get-url origin >/dev/null 2>&1; then
  echo "更新已有 origin -> $REMOTE_URL"
  git remote set-url origin "$REMOTE_URL"
else
  echo "添加 origin -> $REMOTE_URL"
  git remote add origin "$REMOTE_URL"
fi

echo
echo "=== 推送 ==="
echo "接下来会弹出 Git 凭证管理器："
echo "  用户名 = 你的 GitHub 账号"
echo "  密码   = Fine-grained PAT（只给这个仓库 Contents: read/write）"
echo
git push -u origin main

echo
echo "=== 完成 ==="
git remote -v
