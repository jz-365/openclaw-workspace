#!/bin/bash
# OpenClaw 本地备份脚本
# 每日凌晨2点执行，保留7份历史备份

WORKSPACE="/home/kk/.openclaw/workspace"
BACKUP_DIR="$WORKSPACE/backups"
DATE=$(date +%Y-%m-%d)
LOG="$WORKSPACE/logs/backup.log"

mkdir -p "$BACKUP_DIR"

# 创建备份
tar -czf "$BACKUP_DIR/workspace-$DATE.tar.gz" \
    -C "$WORKSPACE" \
    --exclude='.git' \
    --exclude='backups' \
    --exclude='logs/*.log' \
    --exclude='*.tar.gz' \
    .

echo "[$(date '+%Y-%m-%d %H:%M:%S')] Backup created: workspace-$DATE.tar.gz" >> "$LOG"

# 保留7份，超出删除最旧的
cd "$BACKUP_DIR" && ls -t workspace-*.tar.gz 2>/dev/null | tail -n +8 | xargs -r rm -f

echo "[$(date '+%Y-%m-%d %H:%M:%S')] Old backups cleaned" >> "$LOG"
