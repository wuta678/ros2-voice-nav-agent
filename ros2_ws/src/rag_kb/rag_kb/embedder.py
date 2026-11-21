"""Ollama 嵌入封装：容器内 python 包连宿主机 Ollama（host.docker.internal:11434）。"""
import os

import ollama

DEFAULT_HOST = "http://host.docker.internal:11434"
DEFAULT_MODEL = "nomic-embed-text"

_client = None


def _get_client():
    global _client
    if _client is None:
        _client = ollama.Client(host=os.environ.get("OLLAMA_HOST", DEFAULT_HOST))
    return _client


def get_embeddings(texts):
    """把一批文本编码为向量列表 [list[float], ...]。"""
    if not texts:
        return []
    # Ollama embed 接受 str 或 list；此处传 list，返回 {embeddings: [...]}
    res = _get_client().embed(model=DEFAULT_MODEL, input=list(texts))
    return res["embeddings"]


def embed_one(text):
    """单个文本 -> list[float]（兼容接口）。"""
    return get_embeddings([text])[0]