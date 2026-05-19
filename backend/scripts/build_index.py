from __future__ import annotations

from app.rag_service import RAGService


def main() -> None:
    service = RAGService()
    service.ensure_ready()
    status = service.status()

    print("Índice generado o cargado correctamente.")
    print(f"Modelo: {status['model_name']}")
    print(f"Chunks cargados: {status['chunks_loaded']}")
    print(f"Backend de recuperación: {status['retrieval_backend']}")
    print(f"Artefactos listos: {status['artifacts_ready']}")


if __name__ == "__main__":
    main()
