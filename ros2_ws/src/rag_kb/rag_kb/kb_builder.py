"""RAG 知识库构建（幂等）：读 /knowledge_base 的 .md → 切分 → 入库 ChromaDB。

用法：
    python3 -m rag_kb.kb_builder            # 独立运行（脚本/launch ExecuteProcess 调用）
或  ros2 run rag_kb kb_builder
"""
import glob
import os

from langchain_text_splitters import RecursiveCharacterTextSplitter

from .store import RagStore

KB_DIR = "/knowledge_base"
PERSIST_DIR = "/chroma_db"


def load_and_split(kb_dir=KB_DIR):
    """读所有 .md/.txt，返回 (chunks, sources) 两个等长列表。"""
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks, sources = [], []
    files = sorted(
        glob.glob(os.path.join(kb_dir, "**", "*.md"), recursive=True)
        + glob.glob(os.path.join(kb_dir, "**", "*.txt"), recursive=True)
    )
    if not files:
        return chunks, sources
    for f in files:
        try:
            with open(f, "r", encoding="utf-8") as fh:
                text = fh.read().strip()
        except OSError:
            continue
        if not text:
            continue
        pieces = splitter.split_text(text)
        for p in pieces:
            if p.strip():
                chunks.append(p.strip())
                sources.append(os.path.basename(f))
    return chunks, sources


def ensure_built(kb_dir=KB_DIR, persist_dir=PERSIST_DIR):
    store = RagStore(persist_dir)
    if not store.rebuild_needed():
        print(f"[rag_kb] 索引已存在（{store.count()} 条），跳过构建", flush=True)
        return store
    chunks, sources = load_and_split(kb_dir)
    if not chunks:
        print("[rag_kb] 未发现语料，跳过构建", flush=True)
        return store
    n = store.build(chunks, sources)
    print(f"[rag_kb] 构建完成：{n} 条", flush=True)
    return store


def main():
    store = ensure_built()
    print(f"[rag_kb] persist_dir={store.persist_dir}, count={store.count()}", flush=True)


if __name__ == "__main__":
    main()