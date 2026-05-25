from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sentence_transformers import SentenceTransformer

from app.config import settings

try:
    import faiss  # type: ignore
except Exception:  # pragma: no cover - fallback local
    faiss = None


SUGGESTED_QUESTIONS = [
    "¿Qué es la pobreza oculta?",
    "¿Cómo puedo ser voluntario o mentor?",
    "¿Qué programas tienen para empresas?",
    "¿Cuántas familias han ayudado?",
    "¿Cómo contactar a Colombia Comparte?",
    "¿Qué es el programa EDIFICA?",
]


def _clean_text(value: Any) -> Any:
    """Limpia artefactos menores detectados en el CSV original."""
    if not isinstance(value, str):
        return value
    return value.replace("\xad", "").replace("Ã¡", "á")


def _sha256_for_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


class RAGService:
    """
    Retriever básico para Colombia Comparte.

    Mantiene la lógica central del notebook:
    1) cargar chunks,
    2) crear texto_completo = seccion + ". " + texto,
    3) embeddings normalizados con SentenceTransformer,
    4) búsqueda por similitud usando FAISS IndexFlatIP si está disponible.
    """

    def __init__(self) -> None:
        self.model: SentenceTransformer | None = None
        self.df: pd.DataFrame | None = None
        self.embeddings: np.ndarray | None = None
        self.vectors: np.ndarray | None = None
        self.index: Any = None
        self.retrieval_backend: str = "pending"
        self.artifacts_ready: bool = False

        settings.storage_dir.mkdir(parents=True, exist_ok=True)
        self.embeddings_path = settings.storage_dir / "embeddings_colombia.npy"
        self.faiss_path = settings.storage_dir / "indice_colombia.faiss"
        self.chunks_with_embeddings_path = settings.storage_dir / "chunks_con_embeddings.csv"
        self.meta_path = settings.storage_dir / "index_meta.json"

    def ensure_ready(self) -> None:
        if self.df is not None and self.model is not None and self.vectors is not None:
            return

        self.df = self._load_dataframe()
        self.model = SentenceTransformer(settings.model_name)

        expected_meta = self._expected_metadata()

        if self._cache_is_valid(expected_meta):
            self._load_cached_artifacts()
        else:
            self._build_and_save_artifacts(expected_meta)

        self.artifacts_ready = True

    def _load_dataframe(self) -> pd.DataFrame:
        if not settings.data_path.exists():
            raise FileNotFoundError(
                f"No se encontró el CSV de chunks en: {settings.data_path}"
            )

        df = pd.read_csv(settings.data_path)
        required_columns = {"id", "texto", "seccion", "fuente"}
        missing = required_columns.difference(df.columns)
        if missing:
            raise ValueError(
                "El CSV debe incluir las columnas id, texto, seccion y fuente. "
                f"Faltan: {', '.join(sorted(missing))}"
            )

        for column in ["texto", "seccion", "fuente"]:
            df[column] = df[column].map(_clean_text)

        if df["texto"].isnull().any():
            raise ValueError("La columna 'texto' contiene valores vacíos.")

        df["texto_completo"] = df["seccion"].astype(str) + ". " + df["texto"].astype(str)
        return df.reset_index(drop=True)

    def _expected_metadata(self) -> dict[str, Any]:
        return {
            "csv_sha256": _sha256_for_file(settings.data_path),
            "model_name": settings.model_name,
            "rows": int(len(self.df)) if self.df is not None else 0,
        }

    def _cache_is_valid(self, expected: dict[str, Any]) -> bool:
        if not self.meta_path.exists() or not self.embeddings_path.exists():
            return False

        try:
            current = json.loads(self.meta_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return False

        if current != expected:
            return False

        if faiss is not None and not self.faiss_path.exists():
            return False

        return True

    def _load_cached_artifacts(self) -> None:
        self.embeddings = np.load(self.embeddings_path)
        self.vectors = self.embeddings.astype("float32")

        if faiss is not None and self.faiss_path.exists():
            self.index = faiss.read_index(str(self.faiss_path))
            self.retrieval_backend = "faiss"
        else:
            self.index = None
            self.retrieval_backend = "numpy"

    def _build_and_save_artifacts(self, metadata: dict[str, Any]) -> None:
        assert self.df is not None
        assert self.model is not None

        embeddings = self.model.encode(
            self.df["texto_completo"].tolist(),
            show_progress_bar=True,
            normalize_embeddings=True,
        )
        embeddings = np.asarray(embeddings, dtype="float32")

        self.embeddings = embeddings
        self.vectors = embeddings.astype("float32")

        np.save(self.embeddings_path, embeddings)

        if faiss is not None:
            dimension = int(self.vectors.shape[1])
            index = faiss.IndexFlatIP(dimension)
            index.add(self.vectors)
            faiss.write_index(index, str(self.faiss_path))
            self.index = index
            self.retrieval_backend = "faiss"
        else:
            self.index = None
            self.retrieval_backend = "numpy"

        self.df.to_csv(self.chunks_with_embeddings_path, index=False, encoding="utf-8")
        self.meta_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")

    def search(self, question: str, top_k: int | None = None) -> list[dict[str, Any]]:
        self.ensure_ready()
        assert self.model is not None
        assert self.df is not None
        assert self.vectors is not None

        import re
        question = re.sub(r"[^\w\s]", "", question.lower()).strip()

        synonyms = {
            "donar": "donaciones colaboracion ayuda",
            "donacion": "donaciones colaboracion ayuda",
            "empresa": "empresas portafolio empresarial",
            "liderazgo": "nodus liderazgo empresarial",
            "emprender": "edifica emprendimiento negocio",
            "trabajo": "empleabilidad reconstruccion economica",
            "voluntario": "voluntariado mentoria apoyo",
            "familias": "pobreza oculta reconstruccion economica",
            "emprendedor": "edifica negocio emprendimiento",
        }

        for key, expansion in synonyms.items():
            if key in question:
                question += f" {expansion}"

        requested_top_k = top_k or settings.top_k
        safe_top_k = max(1, min(int(requested_top_k), len(self.df)))

        query_vector = self.model.encode(
            [question],
            normalize_embeddings=True,
        ).astype("float32")

        if self.index is not None:
            scores, indices = self.index.search(query_vector, safe_top_k)
            raw_pairs = list(zip(scores[0].tolist(), indices[0].tolist()))
        else:
            similarities = np.dot(self.vectors, query_vector[0])
            indices = np.argsort(similarities)[::-1][:safe_top_k]
            raw_pairs = [(float(similarities[idx]), int(idx)) for idx in indices]

        results: list[dict[str, Any]] = []
        for rank, (score, idx) in enumerate(raw_pairs, start=1):
            if idx < 0:
                continue
            row = self.df.iloc[int(idx)]
            results.append(
                {
                    "rank": rank,
                    "score": float(score),
                    "id": int(row["id"]),
                    "seccion": str(row["seccion"]),
                    "fuente": str(row["fuente"]),
                    "texto": str(row["texto"]),
                }
            )
        return results

    def answer(self, question: str, top_k: int | None = None) -> dict[str, Any]:
        results = self.search(question, top_k=top_k)
        weak_match = not results or results[0]["score"] < settings.min_similarity

        if weak_match:
            answer = (
                "No encontré información suficiente en la base de conocimiento para responder "
                "con precisión a tu consulta. Por favor, intenta reformular la pregunta o realiza"
                " una consulta relacionada con Colombia Comparte, sus programas, voluntariado, "
                "mentorías, contacto institucional o el programa EDIFICA."
            )

        else:
            best = results[0]

            if best["score"] < 0.35:
                answer = (
                    "No encontré información suficiente en la base de conocimiento para responder "
                    "con precisión a tu consulta. Por favor, intenta reformular la pregunta o realiza"
                    " una consulta relacionada con Colombia Comparte, sus programas, voluntariado, "
                    "mentorías, contacto institucional o el programa EDIFICA."
                )

            else:
                answer = best["texto"]

        return {
            "answer": answer,
            "sources": results,
            "retrieval_backend": self.retrieval_backend,
            "weak_match": weak_match,
    }

    def status(self) -> dict[str, Any]:
        chunks = int(len(self.df)) if self.df is not None else 0
        return {
            "status": "ok" if self.artifacts_ready else "starting",
            "model_name": settings.model_name,
            "chunks_loaded": chunks,
            "retrieval_backend": self.retrieval_backend,
            "artifacts_ready": self.artifacts_ready,
    }
