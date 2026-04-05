#!/bin/bash
# 增量索引更新脚本
# 每小时第10分执行，仅对新增数据构建索引，避免全量重建消耗资源

WORKSPACE="/home/kk/.openclaw/workspace"
LOG="$WORKSPACE/logs/index.log"

echo "[$(date '+%Y-%m-%d %H:%M:%S')] Running incremental index update..." >> "$LOG"

# 更新 QMD collection
export HF_ENDPOINT=https://hf-mirror.com && qmd update >> "$LOG" 2>&1

# 更新 BM25 索引（仅增量）
python3 "$WORKSPACE/scripts/bm25_indexer.py" --build >> "$LOG" 2>&1

echo "[$(date '+%Y-%m-%d %H:%M:%S')] Index update complete" >> "$LOG"
