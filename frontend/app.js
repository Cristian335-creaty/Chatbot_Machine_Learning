/* ═══════════════════════════════════════════════════════════
   Colombia Comparte · Chatbot RAG — App Logic
   ═══════════════════════════════════════════════════════════ */

const API_BASE = "http://127.0.0.1:8000";

// ── DOM References ────────────────────────────────────────
const form           = document.getElementById("chatForm");
const input          = document.getElementById("questionInput");
const sendButton     = document.getElementById("sendButton");
const messagesEl     = document.getElementById("messages");
const chatWelcome    = document.getElementById("chatWelcome");
const quickChips     = document.getElementById("quickChips");
const statusBadge    = document.getElementById("statusBadge");
const statusMobile   = document.getElementById("statusBadgeMobile");
const sourceTemplate = document.getElementById("sourceTemplate");
const sidebar        = document.getElementById("sidebar");
const sidebarOverlay = document.getElementById("sidebarOverlay");
const menuToggle     = document.getElementById("menuToggle");

const fallbackSuggestions = [
  "¿Qué es la pobreza oculta?",
  "¿Cómo puedo ser voluntario o mentor?",
  "¿Qué programas tienen para empresas?",
  "¿Cuántas familias han ayudado?",
  "¿Cómo contactar a Colombia Comparte?",
  "¿Qué es el programa EDIFICA?",
];

let isFirstMessage = true;

// ── Utilities ─────────────────────────────────────────────
function scrollToBottom() {
  messagesEl.scrollTo({ top: messagesEl.scrollHeight, behavior: "smooth" });
}

function hideWelcome() {
  if (chatWelcome && chatWelcome.parentNode) {
    chatWelcome.style.animation = "fade-out 0.25s ease forwards";
    setTimeout(() => {
      chatWelcome.remove();
    }, 260);
  }
}

// Inject fade-out keyframe dynamically
const styleSheet = document.createElement("style");
styleSheet.textContent = `
  @keyframes fade-out {
    to { opacity: 0; transform: translateY(-10px); pointer-events: none; }
  }
`;
document.head.appendChild(styleSheet);

// ── Mobile Sidebar Toggle ─────────────────────────────────
function openSidebar() {
  sidebar.classList.add("open");
  sidebarOverlay.classList.add("visible");
  menuToggle.classList.add("active");
}

function closeSidebar() {
  sidebar.classList.remove("open");
  sidebarOverlay.classList.remove("visible");
  menuToggle.classList.remove("active");
}

menuToggle.addEventListener("click", () => {
  sidebar.classList.contains("open") ? closeSidebar() : openSidebar();
});

sidebarOverlay.addEventListener("click", closeSidebar);

// ── Message Rendering ─────────────────────────────────────
function createMessage(role, text) {
  if (isFirstMessage) {
    hideWelcome();
    isFirstMessage = false;
  }

  const article = document.createElement("article");
  article.className = `message ${role}`;

  const label = document.createElement("span");
  label.className = "msg-label";
  label.textContent = role === "user" ? "Tú" : "Asistente";

  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.textContent = text;

  article.appendChild(label);
  article.appendChild(bubble);
  messagesEl.appendChild(article);
  scrollToBottom();
  return article;
}

function createLoadingMessage() {
  const article = document.createElement("article");
  article.className = "message bot";

  const label = document.createElement("span");
  label.className = "msg-label";
  label.textContent = "Asistente";

  const bubble = document.createElement("div");
  bubble.className = "bubble";

  const loading = document.createElement("div");
  loading.className = "loading";
  loading.setAttribute("aria-label", "Buscando respuesta…");

  for (let i = 0; i < 3; i++) {
    loading.appendChild(document.createElement("span"));
  }

  bubble.appendChild(loading);
  article.appendChild(label);
  article.appendChild(bubble);
  messagesEl.appendChild(article);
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
    meta.textContent = `Fuente: ${source.fuente}  |  ID del chunk: ${source.id}`;
    text.textContent = source.texto;

    wrapper.appendChild(node);
  });

  messageElement.appendChild(wrapper);
  scrollToBottom();
}

// ── Status Badge ──────────────────────────────────────────
function updateStatus(state, text) {
  [statusBadge, statusMobile].forEach((el) => {
    if (!el) return;
    el.className = `status-indicator ${state}`;
    const textEl = el.querySelector(".status-text");
    if (textEl) textEl.textContent = text;
  });
}

// ── Backend Communication ─────────────────────────────────
async function checkBackend() {
  try {
    const response = await fetch(`${API_BASE}/health`);
    if (!response.ok) throw new Error("healthcheck falló");
    const data = await response.json();
    updateStatus("online", `Conectado · ${data.chunks_loaded} chunks`);
  } catch (error) {
    updateStatus("offline", "Backend no disponible");
  }
}

async function loadSuggestions() {
  /* Suggestions are now shown as sidebar nav items and welcome chips,
     so we don't need to dynamically render them separately. */
}

async function sendQuestion(question) {
  createMessage("user", question);
  const loading = createLoadingMessage();

  sendButton.disabled = true;
  input.disabled = true;

  try {
    const response = await fetch(`${API_BASE}/api/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: question, top_k: 3 }),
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
      "⚠️ No pude conectarme con el backend.\n\nRevisa que FastAPI esté corriendo en http://127.0.0.1:8000 y que el modelo sentence-transformers esté cargado."
    );
  } finally {
    sendButton.disabled = false;
    input.disabled = false;
    input.focus();
  }
}

// ── Form Submit ───────────────────────────────────────────
form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const question = input.value.trim();
  if (!question) return;
  input.value = "";
  input.style.height = "auto";
  await sendQuestion(question);
});

// ── Enter Key ─────────────────────────────────────────────
input.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    form.requestSubmit();
  }
});

// ── Textarea Auto-resize ──────────────────────────────────
input.addEventListener("input", () => {
  input.style.height = "auto";
  input.style.height = Math.min(input.scrollHeight, 140) + "px";
});

// ── Quick Question Handlers ───────────────────────────────
function attachQuestionButtons() {
  document.querySelectorAll("[data-question]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const q = btn.getAttribute("data-question");
      if (!q) return;
      input.value = q;
      closeSidebar();
      form.requestSubmit();
    });
  });
}

// ── Init ──────────────────────────────────────────────────
checkBackend();
attachQuestionButtons();

// Refresh status periodically
setInterval(checkBackend, 30000);
