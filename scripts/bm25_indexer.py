#!/usr/bin/env python3
"""
BM25 索引构建与检索脚本
jieba 分词 + rank_bm25，作为 L3 向量库主力检索引擎
"""

import os
import sqlite3
import jieba
import pickle
from rank_bm25 import BM25Okapi

WORKSPACE = "/home/kk/.openclaw/workspace"
MEMORY_DIR = os.path.join(WORKSPACE, "memory")
GRAPH_DB = os.path.join(WORKSPACE, "graph.db")
INDEX_FILE = os.path.join(WORKSPACE, ".bm25_index.pkl")

# 停用词
STOPWORDS = set(['的', '了', '是', '在', '我', '有', '和', '就', '不', '人', '都', '一', '一个', '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好', '自己', '这'])


def tokenize(text):
    """jieba 分词"""
    words = jieba.cut(text)
    return [w for w in words if w.strip() and w not in STOPWORDS]


def collect_texts():
    """收集所有记忆文本"""
    texts = []
    sources = []
    
    # memory/*.md
    if os.path.exists(MEMORY_DIR):
        for f in os.listdir(MEMORY_DIR):
            if f.endswith('.md'):
                path = os.path.join(MEMORY_DIR, f)
                try:
                    with open(path, 'r', encoding='utf-8') as fp:
                        texts.append(fp.read())
                        sources.append(path)
                except:
                    pass
    
    # core .md files
    for fname in ['MEMORY.md', 'SOUL.md', 'USER.md', 'IDENTITY.md', 'AGENTS.md', 'MANIFEST.md']:
        fpath = os.path.join(WORKSPACE, fname)
        if os.path.exists(fpath):
            try:
                with open(fpath, 'r', encoding='utf-8') as fp:
                    texts.append(fp.read())
                    sources.append(fpath)
            except:
                pass
    
    return texts, sources


def build_index():
    """构建 BM25 索引"""
    print("Collecting texts...")
    texts, sources = collect_texts()
    print(f"Found {len(texts)} documents")
    
    print("Tokenizing...")
    tokenized = [tokenize(t) for t in texts]
    
    print("Building BM25 index...")
    bm25 = BM25Okapi(tokenized)
    
    print("Saving index...")
    with open(INDEX_FILE, 'wb') as f:
        pickle.dump({'bm25': bm25, 'sources': sources, 'texts': texts}, f)
    
    print(f"Index built: {len(texts)} docs, saved to {INDEX_FILE}")


def search(query, top_k=5):
    """检索"""
    if not os.path.exists(INDEX_FILE):
        print("No index found. Run with --build first.")
        return
    
    with open(INDEX_FILE, 'rb') as f:
        data = pickle.load(f)
    
    bm25 = data['bm25']
    sources = data['sources']
    
    tokens = tokenize(query)
    print(f"Query tokens: {tokens}")
    
    scores = bm25.get_scores(tokens)
    top_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:top_k]
    
    print(f"\nTop {top_k} results:")
    for i, idx in enumerate(top_indices):
        if scores[idx] > 0:
            print(f"  [{i+1}] {scores[idx]:.2f} | {sources[idx]}")
            print(f"      {data['texts'][idx][:100]}...")


if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == '--build':
        build_index()
    elif len(sys.argv) > 1:
        query = ' '.join(sys.argv[1:])
        search(query)
    else:
        print("Usage: python3 bm25_indexer.py --build  |  python3 bm25_indexer.py <query>")
