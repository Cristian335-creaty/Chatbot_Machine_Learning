# Lógica y arquitectura de la base

## 1. Qué conserva del notebook RAG
La aplicación replica la misma idea del notebook de Colombia Comparte:

1. Carga el CSV de chunks.
2. Construye `texto_completo = seccion + ". " + texto`.
3. Genera embeddings con `paraphrase-multilingual-MiniLM-L12-v2`.
4. Normaliza embeddings.
5. Busca por similitud de producto interno usando FAISS `IndexFlatIP` cuando está disponible.
6. Recupera `top_k=3` chunks por defecto.

## 2. Qué convierte en aplicación
El notebook muestra resultados por consola. Esta base los convierte en una aplicación mínima:

- **Backend FastAPI**
  - `GET /health`
  - `GET /api/suggestions`
  - `POST /api/chat`
- **Frontend HTML/CSS/JS**
  - Interfaz de conversación.
  - Botones con preguntas frecuentes.
  - Despliegue de fuentes recuperadas, sección, similitud e ID del chunk.

## 3. Cómo responde el chatbot
La versión incluida es deliberadamente básica y estable:

- Recupera los chunks más cercanos.
- Toma el chunk más relevante.
- Devuelve su contenido como respuesta fundamentada.
- Si la similitud es baja, avisa que no tiene suficiente confianza.

Esto evita inventar información y deja el proyecto preparado para un siguiente paso: sustituir la función de respuesta por un generador con Qwen u otro LLM.

## 4. Estructura de datos
El CSV debe tener estas columnas:

- `id`
- `texto`
- `seccion`
- `fuente`

El proyecto trae dos versiones:

- `chunks_colombia_comparte_original.csv`: copia del archivo de entrada.
- `chunks_colombia_comparte.csv`: copia normalizada para evitar artefactos de codificación visibles en el chat.

## 5. Dónde tocar el proyecto
- **Cambiar umbral de confianza:** `backend/.env`
- **Cambiar preguntas sugeridas:** `backend/app/rag_service.py`
- **Cambiar diseño visual:** `frontend/styles.css`
- **Cambiar respuesta del chatbot:** método `answer()` en `backend/app/rag_service.py`

## 6. Artefactos generados
Al iniciar el backend, se crean dentro de `backend/storage/`:

- `embeddings_colombia.npy`
- `indice_colombia.faiss` si FAISS está disponible
- `chunks_con_embeddings.csv`
- `index_meta.json`

Si cambias el CSV o el modelo, el backend detecta el cambio y vuelve a construir los artefactos.
