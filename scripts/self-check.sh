#!/bin/bash
# OpenClaw 健康自检脚本
# 每小时整点自动运行

LOG="/home/kk/.openclaw/workspace/logs/heartbeat.log"
DATE=$(date '+%Y-%m-%d %H:%M:%S')

check_disk() {
    USAGE=$(df /home | tail -1 | awk '{print $5}' | sed 's/%//')
    if [ "$USAGE" -gt 90 ]; then
        echo "[$DATE] WARN: Disk usage high: ${USAGE}%" >> "$LOG"
        return 1
    fi
    echo "[$DATE] OK: Disk ${USAGE}%" >> "$LOG"
}

check_memory() {
    FREE=$(free | grep Mem | awk '{print $3/$2 * 100}')
    if (( $(echo "$FREE > 90" | bc -l) )); then
        echo "[$DATE] WARN: Memory usage high: ${FREE}%" >> "$LOG"
        return 1
    fi
    echo "[$DATE] OK: Memory ${FREE}%" >> "$LOG"
}

check_database() {
    if [ -f /home/kk/.openclaw/workspace/graph.db ]; then
        WAL=$(sqlite3 /home/kk/.openclaw/workspace/graph.db "PRAGMA journal_mode;" 2>/dev/null)
        if [ "$WAL" = "wal" ]; then
            echo "[$DATE] OK: graph.db WAL mode" >> "$LOG"
        else
            echo "[$DATE] WARN: graph.db not WAL mode" >> "$LOG"
        fi
    fi
}

check_openclaw() {
    if pgrep -f "openclaw" > /dev/null; then
        echo "[$DATE] OK: OpenClaw running" >> "$LOG"
    else
        echo "[$DATE] WARN: OpenClaw not running" >> "$LOG"
    fi
}

mkdir -p /home/kk/.openclaw/workspace/logs
check_disk
check_memory
check_database
check_openclaw

echo "[$DATE] Heartbeat OK" >> "$LOG"
