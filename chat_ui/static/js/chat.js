/**
 * NotebookLM-style Workspace Logic
 */

const messagesContainer = document.getElementById('messages-container');
const chatViewport = document.getElementById('chat-viewport');
const chatForm = document.getElementById('chat-form');
const userInput = document.getElementById('user-input');
const typingIndicator = document.getElementById('typing-indicator');
const clearChatBtn = document.getElementById('clear-chat');
const fileInput = document.getElementById('file-input');
const sidebarUploadBtn = document.getElementById('sidebar-upload-btn');
const indexingOverlay = document.getElementById('indexing-overlay');
const sourcesList = document.getElementById('sources-list');

/**
 * Appends a message to the chat container
 */
function appendMessage(text, type = 'in') {
  const messageDiv = document.createElement('div');
  messageDiv.className = `message ${type}`;

  // Convert line breaks and basic formatting
  const formattedText = text.replace(/\n/g, '<br>');
  messageDiv.innerHTML = formattedText;

  messagesContainer.appendChild(messageDiv);
  scrollToBottom();
}

/**
 * Scrolls the viewport to the latest message
 */
function scrollToBottom() {
  chatViewport.scrollTo({
    top: chatViewport.scrollHeight,
    behavior: 'smooth'
  });
}

/**
 * Sets UI loading states
 */
function setTyping(isTyping) {
  if (isTyping) {
    typingIndicator.classList.remove('hidden');
    scrollToBottom();
  } else {
    typingIndicator.classList.add('hidden');
  }
}

function setIndexing(isIndexing) {
  if (isIndexing) {
    indexingOverlay.classList.remove('hidden');
  } else {
    indexingOverlay.classList.add('hidden');
  }
}

/**
 * Source Management
 */
async function fetchSources() {
  try {
    const response = await fetch('/api/sources');
    const data = await response.json();
    renderSources(data.sources);
  } catch (error) {
    console.error('Error fetching sources:', error);
  }
}

function renderSources(sources) {
  if (!sources || sources.length === 0) {
    sourcesList.innerHTML = `
            <div class="sources-empty-state">
                <i class="fas fa-folder-open"></i>
                <p>Aucun document</p>
                <span>Uploadez des fichiers pour commencer.</span>
            </div>
        `;
    return;
  }

  sourcesList.innerHTML = sources.map(source => `
        <div class="source-card" title="${source.name}">
            <div class="source-icon">
                <i class="fas ${getFileIcon(source.type)}"></i>
            </div>
            <div class="source-info">
                <h4>${source.name}</h4>
                <span>${formatSize(source.size)}</span>
            </div>
            <button class="delete-source-btn" onclick="deleteSource('${source.name}')">
                <i class="fas fa-trash-alt"></i>
            </button>
        </div>
    `).join('');
}

function getFileIcon(type) {
  switch (type) {
    case 'pdf': return 'fa-file-pdf';
    case 'docx': return 'fa-file-word';
    case 'xlsx':
    case 'xls': return 'fa-file-excel';
    case 'json': return 'fa-file-code';
    default: return 'fa-file-alt';
  }
}

function formatSize(bytes) {
  if (bytes === 0) return '0 Bytes';
  const k = 1024;
  const sizes = ['Bytes', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i];
}

async function deleteSource(filename) {
  if (!confirm(`Voulez-vous supprimer "${filename}" ? Cela mettra à jour la base de connaissances.`)) return;

  setIndexing(true);
  try {
    const response = await fetch('/api/sources/delete', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ filename })
    });
    const data = await response.json();
    if (data.status === 'success') {
      await fetchSources();
      appendMessage(`🗑️ Source "${filename}" supprimée avec succès.`, 'in');
    } else {
      alert(`Erreur: ${data.error}`);
    }
  } catch (error) {
    alert(`Erreur réseau: ${error.message}`);
  } finally {
    setIndexing(false);
  }
}

/**
 * Handle File Upload
 */
async function handleUpload() {
  const file = fileInput.files[0];
  if (!file) return;

  setIndexing(true);
  const formData = new FormData();
  formData.append('file', file);

  try {
    const response = await fetch('/api/upload', {
      method: 'POST',
      body: formData
    });

    const data = await response.json();
    if (data.status === 'success') {
      await fetchSources();
      appendMessage(`✅ "${file.name}" a été ajouté à vos sources.`, 'in');
    } else {
      appendMessage(`❌ Échec de l'upload: ${data.error}`, 'err');
    }
  } catch (error) {
    appendMessage(`❌ Erreur réseau: ${error.message}`, 'err');
  } finally {
    setIndexing(false);
    fileInput.value = '';
  }
}

/**
 * Chat Logic
 */
async function handleChat(e) {
  e.preventDefault();
  const message = userInput.value.trim();
  if (!message) return;

  appendMessage(message, 'out');
  userInput.value = '';
  setTyping(true);

  try {
    const response = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message })
    });

    const data = await response.json();
    setTyping(false);

    if (data.reply) {
      appendMessage(data.reply, 'in');
    } else {
      appendMessage("Je n'ai pas pu analyser ces documents correctement.", 'err');
    }
  } catch (error) {
    setTyping(false);
    appendMessage("Erreur de connexion : " + error.message, 'err');
  }
}

const modeCloudBtn = document.getElementById('mode-cloud');
const modeLocalBtn = document.getElementById('mode-local');

/**
 * Connectivity Monitoring (Heartbeat)
 */
let connectivityInterval;
let lastCloudStatus = true;
let isAutoSwitching = false;

async function startConnectivityMonitor() {
  if (connectivityInterval) clearInterval(connectivityInterval);

  connectivityInterval = setInterval(async () => {
    try {
      const response = await fetch('/api/health');
      const status = await response.json();

      const currentMode = modeCloudBtn.classList.contains('active') ? 'cloud' : 'local';

      // Auto Failover: Cloud -> Local
      if (currentMode === 'cloud' && !status.internet && lastCloudStatus) {
        console.warn('🌐 Connection lost. Switching to Local mode...');
        await switchMode('local', true);
        showNotification("Connexion perdue. Passage en mode Local automatique.", "warning");
      }

      // Suggest Recovery: Local -> Cloud
      if (currentMode === 'local' && status.internet && !lastCloudStatus) {
        console.log('🌐 Connection restored.');
        showNotification("Connexion rétablie. Le mode Cloud est de nouveau disponible.", "success");
      }

      lastCloudStatus = status.internet;
      updateStatusDots(status);
    } catch (error) {
      console.error('Heartbeat failed:', error);
    }
  }, 15000); // Check every 15s for better responsiveness in demo
}

function updateStatusDots(status) {
  // This could optionally update small green/red dots in the UI
}

function showNotification(message, type = "info") {
  const toast = document.createElement('div');
  toast.className = `toast toast-${type}`;
  toast.innerHTML = `
        <div class="toast-content">
            <i class="fas ${type === 'success' ? 'fa-check-circle' : 'fa-exclamation-triangle'}"></i>
            <span>${message}</span>
        </div>
    `;
  document.body.appendChild(toast);

  // Auto remove
  setTimeout(() => {
    toast.classList.add('fade-out');
    setTimeout(() => toast.remove(), 500);
  }, 5000);
}

/**
 * Mode Management
 */
async function switchMode(mode, isAuto = false) {
  const currentMode = modeCloudBtn.classList.contains('active') ? 'cloud' : 'local';
  if (mode === currentMode) return;

  if (!isAuto) setIndexing(true);
  try {
    const response = await fetch('/api/settings/mode', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ mode })
    });
    const data = await response.json();

    if (data.message) {
      updateModeUI(mode);
      if (!isAuto) {
        appendMessage(`📌 Mode switched to **${mode.toUpperCase()}**.`, 'in');
      }
    } else {
      if (!isAuto) alert(data.error);
    }
  } catch (error) {
    if (!isAuto) alert("Mode switch failed: " + error.message);
  } finally {
    if (!isAuto) setIndexing(false);
  }
}

function updateModeUI(mode) {
  if (mode === 'cloud') {
    modeCloudBtn.classList.add('active');
    modeLocalBtn.classList.remove('active');
  } else {
    modeLocalBtn.classList.add('active');
    modeCloudBtn.classList.remove('active');
  }
}

// Event Listeners
modeCloudBtn.addEventListener('click', () => switchMode('cloud'));
modeLocalBtn.addEventListener('click', () => switchMode('local'));

chatForm.addEventListener('submit', handleChat);

clearChatBtn.addEventListener('click', () => {
  if (confirm('Effacer toute la conversation ?')) {
    messagesContainer.innerHTML = '';
    appendMessage("Conversation réinitialisée. Comment puis-je vous aider ?", 'in');
  }
});

sidebarUploadBtn.addEventListener('click', () => fileInput.click());
fileInput.addEventListener('change', handleUpload);

// Initial Load
window.addEventListener('load', () => {
  fetchSources();
  // Immediate check
  (async () => {
    try {
      const response = await fetch('/api/settings/mode');
      const data = await response.json();
      updateModeUI(data.mode);
    } catch (e) { }
  })();
  startConnectivityMonitor();
  userInput.focus();
});

// Expose deleteSource to window for onclick
window.deleteSource = deleteSource;
