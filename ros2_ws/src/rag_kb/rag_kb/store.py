"""ChromaDB 存储封装：向量化入库 + 相似检索（自包含，内部用本包 embedder）。"""
import os

try:
    import chromadb
except Exception:  # pragma: no cover
    chromadb = None

from . import embedder

DEFAULT_PERSIST_DIR = "/chroma_db"
COLLECTION = "kb_index"   # ChromaDB 要求 collection 名 3-512 字符


class RagStore:
    def __init__(self, persist_dir=None, collection=COLLECTION):
        if chromadb is None:
            raise RuntimeError("chromadb 未安装")
        self.persist_dir = persist_dir or os.environ.get("CHROMA_PERSIST_DIR", DEFAULT_PERSIST_DIR)
        self._client = chromadb.PersistentClient(path=self.persist_dir)
        self.collection = self._client.get_or_create_collection(
            name=collection, metadata={"hnsw:space": "cosine"}
        )

    def count(self):
        return self.collection.count()

    def rebuild_needed(self):
        """索引空则需要重建（幂等判定）。"""
        return self.count() == 0

    def build(self, docs, sources):
        """docs: list[chunk]；sources: 与 docs 等长的来源名列表。向量由 embedder 计算。"""
        if self.count() > 0:
            return self.count()
        embs = embedder.get_embeddings(docs)
        ids = [f"doc-{i}" for i in range(len(docs))]
        metas = [{"source": s} for s in sources]
        self.collection.add(ids=ids, documents=docs, embeddings=embs, metadatas=metas)
        return self.count()

    def query(self, text, k=5):
        """返回 [(chunk, source, distance), ...]，按距离升序。"""
        emb = embedder.embed_one(text)
        res = self.collection.query(
            query_embeddings=[emb],
            n_results=k,
            include=["documents", "metadatas", "distances"],
        )
        out = []
        docs = (res.get("documents") or [[]])[0]
        metas = (res.get("metadatas") or [[]])[0]
        dists = (res.get("distances") or [[]])[0]
        for d, m, dist in zip(docs, metas, dists):
            out.append((d, (m or {}).get("source", ""), dist))
        return out