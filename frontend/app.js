const API_BASE = "http://127.0.0.1:8000";

const form = document.getElementById("chatForm");
const input = document.getElementById("questionInput");
const sendButton = document.getElementById("sendButton");
const messages = document.getElementById("messages");
const suggestions = document.getElementById("suggestions");
const statusBadge = document.getElementById("statusBadge");
const sourceTemplate = document.getElementById("sourceTemplate");

const fallbackSuggestions = [
  "¿Qué es la pobreza oculta?",
  "¿Cómo puedo ser voluntario o mentor?",
  "¿Qué programas tienen para empresas?",
  "¿Cuántas familias han ayudado?",
  "¿Cómo contactar a Colombia Comparte?",
  "¿Qué es el programa EDIFICA?",
];

function scrollToBottom() {
  messages.scrollTop = messages.scrollHeight;
}

function createMessage(role, text) {
  const article = document.createElement("article");
  article.className = `message ${role}`;

  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.textContent = text;

  article.appendChild(bubble);
  messages.appendChild(article);
  scrollToBottom();
  return article;
}

function createLoadingMessage() {
  const article = document.createElement("article");
  article.className = "message bot";

  const bubble = document.createElement("div");
  bubble.className = "bubble";

  const loading = document.createElement("div");
  loading.className = "loading";
  loading.setAttribute("aria-label", "Buscando respuesta");

  for (let i = 0; i < 3; i += 1) {
    loading.appendChild(document.createElement("span"));
  }

  bubble.appendChild(loading);
  article.appendChild(bubble);
  messages.appendChild(article);
  scrollToBottom();
  return article;
}

function appendSources(messageElement, sources = []) {
  if (!sources.length) return;

  const wrapper = document.createElement("section");
  wrapper.className = "sources";

  sources.forEach((source) => {
    const node = sourceTemplate.content.cloneNode(true);
    const summary = node.querySelector("summary");
    const meta = node.querySelector(".source-meta");
    const text = node.querySelector(".source-text");

    summary.textContent = `#${source.rank} · ${source.seccion} · similitud ${source.score.toFixed(4)}`;
    meta.textContent = `Fuente: ${source.fuente} | ID del chunk: ${source.id}`;
    text.textContent = source.texto;

    wrapper.appendChild(node);
  });

  messageElement.appendChild(wrapper);
  scrollToBottom();
}

function renderSuggestions(items) {
  suggestions.innerHTML = "";
  items.forEach((question) => {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "suggestion";
    button.textContent = question;
    button.addEventListener("click", () => {
      input.value = question;
      form.requestSubmit();
    });
    suggestions.appendChild(button);
  });
}

async function checkBackend() {
  try {
    const response = await fetch(`${API_BASE}/health`);
    if (!response.ok) throw new Error("healthcheck falló");
    const data = await response.json();

    statusBadge.textContent = `Backend listo · ${data.chunks_loaded} chunks`;
    statusBadge.className = "status online";
  } catch (error) {
    statusBadge.textContent = "Backend no disponible";
    statusBadge.className = "status offline";
  }
}

async function loadSuggestions() {
  try {
    const response = await fetch(`${API_BASE}/api/suggestions`);
    if (!response.ok) throw new Error("No se pudieron cargar sugerencias");
    const data = await response.json();
    renderSuggestions(data.questions ?? fallbackSuggestions);
  } catch (error) {
    renderSuggestions(fallbackSuggestions);
  }
}

async function sendQuestion(question) {
  createMessage("user", question);
  const loading = createLoadingMessage();

  sendButton.disabled = true;
  input.disabled = true;

  try {
    const response = await fetch(`${API_BASE}/api/chat`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        message: question,
        top_k: 3,
      }),
    });

    if (!response.ok) {
      const details = await response.text();
      throw new Error(details || "No se pudo procesar la pregunta");
    }

    const data = await response.json();
    loading.remove();

    const botMessage = createMessage("bot", data.answer);
    appendSources(botMessage, data.sources);
  } catch (error) {
    loading.remove();
    createMessage(
      "bot",
      "No pude conectarme con el backend. Revisa que FastAPI esté corriendo en http://127.0.0.1:8000."
    );
  } finally {
    sendButton.disabled = false;
    input.disabled = false;
    input.focus();
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const question = input.value.trim();
  if (!question) return;

  input.value = "";
  await sendQuestion(question);
});

input.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    form.requestSubmit();
  }
});

checkBackend();
loadSuggestions();
