import os
import json
from typing import List, Dict, Any, Tuple
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.neighbors import NearestNeighbors

from .config import VSTORE_PATH, VSTORE_META, DEFAULT_EMBED_MODEL


class LocalVectorStore:
    def __init__(self, model_name: str = DEFAULT_EMBED_MODEL):
        self.model_name = model_name
        self.model = SentenceTransformer(model_name)
        self.embeddings = None  # np.ndarray [N, D]
        self.texts: List[str] = []
        self.metas: List[Dict[str, Any]] = []
        self.nn = None
        self._load()

    def _save(self):
        os.makedirs(os.path.dirname(VSTORE_PATH), exist_ok=True)
        if self.embeddings is None:
            np.savez_compressed(VSTORE_PATH, arr=np.zeros((0, 384)))
        else:
            np.savez_compressed(VSTORE_PATH, arr=self.embeddings)
        with open(VSTORE_META, "w", encoding="utf-8") as f:
            json.dump({"texts": self.texts, "metas": self.metas, "model": self.model_name}, f)

    def _load(self):
        if os.path.exists(VSTORE_PATH) and os.path.exists(VSTORE_META):
            data = np.load(VSTORE_PATH)
            self.embeddings = data["arr"]
            with open(VSTORE_META, "r", encoding="utf-8") as f:
                meta = json.load(f)
            self.texts = meta.get("texts", [])
            self.metas = meta.get("metas", [])
            self.model_name = meta.get("model", self.model_name)
            # rebuild NN if we have data
            if len(self.texts) > 0:
                self._rebuild_nn()
        else:
            self.embeddings = None
            self.texts = []
            self.metas = []

    def _rebuild_nn(self):
        if self.embeddings is not None and len(self.texts) > 0:
            self.nn = NearestNeighbors(n_neighbors=min(10, len(self.texts)), metric="cosine")
            self.nn.fit(self.embeddings)

    def ingest_files(self, dir_path: str):
        texts, metas = [], []
        for root, _, files in os.walk(dir_path):
            for fn in files:
                if not fn.lower().endswith((".txt", ".md")):
                    continue
                p = os.path.join(root, fn)
                try:
                    with open(p, "r", encoding="utf-8", errors="ignore") as f:
                        content = f.read()
                    if content.strip():
                        texts.append(content)
                        metas.append({"path": p, "name": fn})
                except Exception:
                    continue
        if not texts:
            return 0
        embs = self.model.encode(texts, convert_to_numpy=True, show_progress_bar=False)
        if self.embeddings is None:
            self.embeddings = embs
            self.texts = texts
            self.metas = metas
        else:
            self.embeddings = np.vstack([self.embeddings, embs])
            self.texts.extend(texts)
            self.metas.extend(metas)
        self._rebuild_nn()
        self._save()
        return len(texts)

    def query(self, q: str, top_k: int = 5) -> List[Dict[str, Any]]:
        if self.embeddings is None or len(self.texts) == 0:
            return []
        q_emb = self.model.encode([q], convert_to_numpy=True)
        distances, indices = self.nn.kneighbors(q_emb, n_neighbors=min(top_k, len(self.texts)))
        out = []
        for d, idx in zip(distances[0], indices[0]):
            out.append({"score": 1 - float(d), "text": self.texts[idx], **self.metas[idx]})
        return out
