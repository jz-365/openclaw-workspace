#!/usr/bin/env python3
"""
episodes_log.py - 情景记忆记录
L2.5 层，记录任务粒度的情景记忆，自评星级
"""

import sqlite3
import sys
from datetime import datetime

EPISODES_DB = "/home/kk/.openclaw/workspace/episodes.db"


def log_episode(task: str, outcome: str, rating: int):
    """记录一集情景记忆"""
    conn = sqlite3.connect(EPISODES_DB)
    c = conn.cursor()
    c.execute(
        "INSERT INTO episodes (task, outcome, rating, created_at) VALUES (?, ?, ?, ?)",
        (task, outcome, rating, datetime.now().isoformat())
    )
    conn.commit()
    conn.close()
    print(f"✓ Episode logged: [{rating}★] {task[:50]}")


def get_recent(n=10):
    """获取最近的情景记忆"""
    conn = sqlite3.connect(EPISODES_DB)
    c = conn.cursor()
    c.execute("SELECT id, task, outcome, rating, created_at FROM episodes ORDER BY id DESC LIMIT ?", (n,))
    rows = c.fetchall()
    conn.close()
    for r in rows:
        print(f"[{r[0]}] {r[4][:16]} | {r[3]}★ | {r[1][:60]}")


if __name__ == '__main__':
    if len(sys.argv) == 1:
        get_recent()
    elif len(sys.argv) >= 4 and sys.argv[1] == '--add':
        task, outcome, rating = sys.argv[2], sys.argv[3], int(sys.argv[4])
        log_episode(task, outcome, rating)
    else:
        print("Usage: python3 episodes_log.py | episodes_log.py --add <task> <outcome> <rating>")
