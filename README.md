# Chatbot RAG básico - Colombia Comparte

Esta carpeta trae una base funcional de **frontend + backend** para un chatbot de Colombia Comparte.  
La lógica central se mantiene muy cercana al notebook RAG: chunks, `texto_completo`, embeddings normalizados, recuperación semántica y `top_k=3`.

## Qué incluye

```text
chatbot_colombia_comparte_base/
├── .vscode/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── rag_service.py
│   │   ├── schemas.py
│   │   └── config.py
│   ├── data/
│   │   ├── chunks_colombia_comparte.csv
│   │   └── chunks_colombia_comparte_original.csv
│   ├── scripts/
│   │   └── build_index.py
│   ├── storage/
│   ├── .env.example
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── docs/
│   └── LOGICA_Y_ARQUITECTURA.md
├── chatbot_colombia_comparte.code-workspace
├── setup_windows.ps1
├── run_backend_windows.ps1
└── run_frontend_windows.ps1
```

## Requisitos

- Python 3.10 o superior.
- Visual Studio Code.
- Internet la primera vez que se cargue el modelo `paraphrase-multilingual-MiniLM-L12-v2`.
- No necesitas Node ni npm para este frontend.

## Abrir correctamente en Visual Studio Code

1. Descomprime la carpeta.
2. Abre VS Code.
3. Ve a **File > Open Workspace from File...**
4. Selecciona `chatbot_colombia_comparte.code-workspace`.

También puedes abrir directamente la carpeta completa, pero el archivo de workspace ya deja todo más ordenado.

## Opción rápida en Windows

Desde PowerShell, estando en la carpeta raíz:

```powershell
.\setup_windows.ps1
```

Luego abre **dos terminales** en VS Code.

Terminal 1:

```powershell
.\run_backend_windows.ps1
```

Terminal 2:

```powershell
.\run_frontend_windows.ps1
```

Después abre:

- Frontend: `http://127.0.0.1:5500`
- Backend Swagger: `http://127.0.0.1:8000/docs`

### Si PowerShell bloquea scripts

Ejecuta antes:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

## Opción manual paso a paso

### 1. Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Cuando el backend inicie por primera vez:

- descarga el modelo,
- genera embeddings,
- crea el índice,
- guarda artefactos en `backend/storage/`.

### 2. Frontend

En otra terminal:

```powershell
cd frontend
python -m http.server 5500
```

Abre:

```text
http://127.0.0.1:5500
```

## Preguntas para probar

- ¿Qué es la pobreza oculta?
- ¿Cómo puedo ser voluntario o mentor?
- ¿Qué programas tienen para empresas?
- ¿Cuántas familias han ayudado?
- ¿Cómo contactar a Colombia Comparte?
- ¿Qué es el programa EDIFICA?

## Endpoints del backend

### Estado

```text
GET /health
```

### Sugerencias

```text
GET /api/suggestions
```

### Chat

```text
POST /api/chat
```

Body de ejemplo:

```json
{
  "message": "¿Qué es EDIFICA?",
  "top_k": 3
}
```

## Cómo cambiar el contenido del chatbot

1. Edita `backend/data/chunks_colombia_comparte.csv`.
2. Conserva las columnas:
   - `id`
   - `texto`
   - `seccion`
   - `fuente`
3. Reinicia el backend.

El sistema detecta cambios en el CSV y reconstruye el índice.

## Nota importante sobre FAISS

La base intenta usar FAISS, igual que el notebook.  
Si FAISS no está disponible al importar, la búsqueda cae a un modo de similitud con NumPy para que la app no quede inutilizable.

## Siguiente mejora natural

La guía menciona que el siguiente paso es una función `generate_answer()` con un modelo generativo.  
Esta base ya separa bien la recuperación para que luego puedas reemplazar el método `answer()` por una generación con Qwen sin rehacer el frontend.
