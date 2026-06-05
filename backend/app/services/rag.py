"""RAG 服务。纯 Python 实现，零模型下载，秒级启动。

文本切片 → TF-IDF 向量化 → 余弦相似度检索
"""
import os
import json
import pickle
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.config import settings

INDEX_PATH = os.path.join(os.path.dirname(settings.upload_dir), "rag_index")

# 中文友好的文本切片器
_splitter = RecursiveCharacterTextSplitter(
    chunk_size=800,
    chunk_overlap=100,
    separators=["\n\n", "\n", "。", "，", " ", ""],
)

# TF-IDF: 字符级 1-3 gram，适合中文
_vectorizer = TfidfVectorizer(
    analyzer="char_wb",
    ngram_range=(1, 3),
    max_features=5000,
)


def _load_index() -> tuple[list[str], list[dict], any]:
    """加载索引: (chunks, metadatas, tfidf_matrix)"""
    os.makedirs(INDEX_PATH, exist_ok=True)
    chunks_file = os.path.join(INDEX_PATH, "chunks.json")
    meta_file = os.path.join(INDEX_PATH, "metadata.json")
    vec_file = os.path.join(INDEX_PATH, "tfidf.pkl")

    if not os.path.exists(chunks_file):
        return [], [], None

    with open(chunks_file, "r", encoding="utf-8") as f:
        chunks = json.load(f)
    with open(meta_file, "r", encoding="utf-8") as f:
        metadatas = json.load(f)
    with open(vec_file, "rb") as f:
        matrix = pickle.load(f)

    return chunks, metadatas, matrix


def _save_index(chunks: list[str], metadatas: list[dict], matrix):
    os.makedirs(INDEX_PATH, exist_ok=True)
    with open(os.path.join(INDEX_PATH, "chunks.json"), "w", encoding="utf-8") as f:
        json.dump(chunks, f, ensure_ascii=False)
    with open(os.path.join(INDEX_PATH, "metadata.json"), "w", encoding="utf-8") as f:
        json.dump(metadatas, f, ensure_ascii=False)
    with open(os.path.join(INDEX_PATH, "tfidf.pkl"), "wb") as f:
        pickle.dump(matrix, f)


def index_text(file_path: str, text: str) -> int:
    """切分文本并加入索引。返回切片数。"""
    if not text or len(text.strip()) < 50:
        return 0

    chunks = _splitter.split_text(text)
    if not chunks:
        return 0

    all_chunks, all_meta, _ = _load_index()

    # 移除该文件的旧索引
    kept = [(c, m) for c, m in zip(all_chunks, all_meta) if m.get("file_path") != file_path]
    if kept:
        all_chunks, all_meta = zip(*kept)
        all_chunks, all_meta = list(all_chunks), list(all_meta)
    else:
        all_chunks, all_meta = [], []

    # 加入新切片
    all_chunks.extend(chunks)
    all_meta.extend([{"file_path": file_path} for _ in chunks])

    # 重建 TF-IDF 矩阵
    matrix = _vectorizer.fit_transform(all_chunks)

    _save_index(all_chunks, all_meta, matrix)
    return len(chunks)


def search_knowledge(query: str, file_path: str | None = None, top_k: int = 5) -> str:
    """语义检索最相关的文档片段。"""
    all_chunks, all_meta, matrix = _load_index()

    if not all_chunks:
        return "知识库为空，请先上传文件。"

    # 确保 vectorizer 已拟合
    global _vectorizer
    try:
        from sklearn.utils.validation import check_is_fitted
        check_is_fitted(_vectorizer)
    except Exception:
        if all_chunks:
            _vectorizer.fit([c for c in all_chunks])
            matrix = _vectorizer.transform(all_chunks)
            _save_index(all_chunks, all_meta, matrix)
        else:
            return "知识库为空，请先上传文件。"

    # 按文件过滤
    if file_path:
        indices = [i for i, m in enumerate(all_meta) if m.get("file_path") == file_path]
        if not indices:
            return "该文件未被索引。"
        chunks = [all_chunks[i] for i in indices]
        sub_matrix = matrix[indices]
    else:
        chunks = all_chunks
        sub_matrix = matrix

    if len(chunks) == 0:
        return "未找到相关内容。"

    # 向量化查询并计算相似度
    query_vec = _vectorizer.transform([query])
    scores = cosine_similarity(query_vec, sub_matrix)[0]

    # Top-K
    top_indices = scores.argsort()[-min(top_k, len(chunks)):][::-1]
    results = []
    for i in top_indices:
        if scores[i] > 0:
            results.append(f"[相关度: {scores[i]:.2f}]\n{chunks[i]}")

    if not results:
        return "未找到相关内容，请尝试用 extract_pdf 读取全文。"

    return "\n\n".join(results)
