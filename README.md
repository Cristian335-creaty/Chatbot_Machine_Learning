# Chatbot RAG básico - Colombia Comparte

Base funcional de **frontend + backend** para un chatbot de **Colombia Comparte**, construido con una lógica de recuperación semántica tipo **RAG**.

El sistema permite realizar preguntas desde una interfaz web y responder a partir de información previamente organizada en chunks, usando embeddings normalizados y recuperación de contexto con `top_k=3`.

---

## Características principales

- Frontend web sencillo y funcional.
- Backend en Python con API REST.
- Recuperación semántica de información.
- Uso de embeddings con `paraphrase-multilingual-MiniLM-L12-v2`.
- Reconstrucción automática del índice cuando cambian los datos.
- Soporte para FAISS y alternativa con NumPy.
- Scripts de ejecución rápida para Windows.

---

## Tecnologías utilizadas

- **Python 3.10+**
- **FastAPI**
- **Uvicorn**
- **Sentence Transformers**
- **FAISS / NumPy**
- **HTML, CSS y JavaScript**
- **Visual Studio Code**

---

## Estructura del proyecto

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

---

## Requisitos previos

Antes de ejecutar el proyecto, asegúrate de tener instalado:

- **Python 3.10 o superior**
- **Visual Studio Code**
- **Conexión a internet** durante la primera ejecución

> No es necesario instalar Node.js ni npm.  
> El frontend se ejecuta con un servidor local de Python.

---

## Abrir el proyecto

1. Descomprime la carpeta del proyecto.
2. Abre **Visual Studio Code**.
3. Selecciona:

```text
File > Open Workspace from File...
```

4. Abre el archivo:

```text
chatbot_colombia_comparte.code-workspace
```

---

## Ejecución rápida en Windows

### 1. Abrir una terminal en la carpeta raíz

La terminal debe estar ubicada en la carpeta principal del proyecto, donde se encuentran:

```text
setup_windows.ps1
run_backend_windows.ps1
run_frontend_windows.ps1
```

---

### 2. Permitir la ejecución de scripts

Si PowerShell bloquea los archivos `.ps1`, ejecuta:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

> Este permiso solo se aplica a la terminal actual.

---

### 3. Preparar el entorno

Ejecuta:

```powershell
.\setup_windows.ps1
```

Este script instala las dependencias necesarias y deja preparado el backend.

---

### 4. Iniciar el backend

En la primera terminal, ejecuta:

```powershell
.\run_backend_windows.ps1
```

Durante la primera ejecución, el sistema puede tardar un poco porque:

- descarga el modelo de embeddings;
- genera los embeddings;
- construye el índice de búsqueda;
- guarda los artefactos en `backend/storage/`.

Cuando el backend esté activo, podrás acceder a:

```text
http://127.0.0.1:8000
```

Documentación interactiva de la API:

```text
http://127.0.0.1:8000/docs
```

---

### 5. Iniciar el frontend

Abre una **segunda terminal** en la carpeta raíz del proyecto y ejecuta:

```powershell
.\run_frontend_windows.ps1
```

Luego abre en tu navegador:

```text
http://127.0.0.1:5500
```

---

## Resumen rápido de ejecución

### Terminal 1

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\setup_windows.ps1
.\run_backend_windows.ps1
```

### Terminal 2

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\run_frontend_windows.ps1
```

### Navegador

```text
http://127.0.0.1:5500
```

---

## Preguntas sugeridas para probar

Puedes interactuar con el chatbot usando preguntas como:

- ¿Qué es la pobreza oculta?
- ¿Cómo puedo ser voluntario o mentor?
- ¿Qué programas tienen para empresas?
- ¿Cuántas familias han ayudado?
- ¿Cómo contactar a Colombia Comparte?
- ¿Qué es el programa EDIFICA?

---

## API del backend

### Estado del servicio

```http
GET /health
```

### Sugerencias de preguntas

```http
GET /api/suggestions
```

### Chat

```http
POST /api/chat
```

Ejemplo de solicitud:

```json
{
  "message": "¿Qué es EDIFICA?",
  "top_k": 3
}
```

---

## Actualizar el contenido del chatbot

Para modificar la información utilizada por el sistema:

1. Edita el archivo:

```text
backend/data/chunks_colombia_comparte.csv
```

2. Conserva obligatoriamente las columnas:

```text
id
texto
seccion
fuente
```

3. Guarda los cambios.
4. Reinicia el backend.

El sistema detectará automáticamente la modificación y reconstruirá el índice de búsqueda.

---

## Nota sobre FAISS

El proyecto intenta usar **FAISS** para realizar recuperación vectorial de forma eficiente.

Si FAISS no está disponible en el entorno, la aplicación utiliza una alternativa basada en **NumPy**, permitiendo que el chatbot continúe funcionando correctamente.

---

## Mejora futura

La arquitectura del proyecto ya está preparada para incorporar una función de generación de respuestas, por ejemplo mediante un modelo como **Qwen**.

Esto permitiría pasar de una respuesta basada principalmente en recuperación de contexto a una respuesta más conversacional, sin necesidad de rehacer el frontend.