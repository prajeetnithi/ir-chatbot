const BASE_URL = 'http://127.0.0.1:5000/api';

// DOM Elements
const chatWindow = document.getElementById('chat-window');
const chatInput = document.getElementById('chat-input');
const sendBtn = document.getElementById('send-btn');
const modeSelector = document.getElementById('chat-mode');
const dropZone = document.getElementById('drop-zone');
const fileInput = document.getElementById('file-input');
const documentList = document.getElementById('document-list');
const clearMemoryBtn = document.getElementById('clear-memory-btn');
const contextPanel = document.getElementById('context-panel');
const contextContent = document.getElementById('context-content');
const closeContextBtn = document.getElementById('close-context-btn');

// State
let selectedDocs = [];

// Event Listeners
document.addEventListener('DOMContentLoaded', loadDocuments);

chatInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
    }
});

chatInput.addEventListener('input', function() {
    this.style.height = 'auto';
    this.style.height = (this.scrollHeight) + 'px';
});

sendBtn.addEventListener('click', sendMessage);

clearMemoryBtn.addEventListener('click', async () => {
    try {
        await fetch(`${BASE_URL}/clear-memory`, { method: 'POST' });
        chatWindow.innerHTML = `<div class="message system-msg"><div class="bubble">Memory cleared.</div></div>`;
    } catch (e) {
        console.error(e);
    }
});

closeContextBtn.addEventListener('click', () => {
    contextPanel.style.display = 'none';
});

// File Upload Logic
dropZone.addEventListener('click', () => fileInput.click());

dropZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropZone.style.borderColor = 'var(--primary)';
});

dropZone.addEventListener('dragleave', () => {
    dropZone.style.borderColor = 'var(--border-color)';
});

dropZone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropZone.style.borderColor = 'var(--border-color)';
    if (e.dataTransfer.files.length) {
        uploadFile(e.dataTransfer.files[0]);
    }
});

fileInput.addEventListener('change', () => {
    if (fileInput.files.length) {
        uploadFile(fileInput.files[0]);
    }
});

// Functions
async function uploadFile(file) {
    if (!file.name.endsWith('.txt') && !file.name.endsWith('.pdf')) {
        alert("Only TXT and PDF files are supported");
        return;
    }

    const formData = new FormData();
    formData.append('file', file);
    
    // UI update
    dropZone.innerHTML = `<p>Uploading ${file.name}...</p>`;

    try {
        const response = await fetch(`${BASE_URL}/upload`, {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        if (response.ok) {
            dropZone.innerHTML = `<p style="color:var(--primary)">Uploaded ${data.filename}</p>`;
            setTimeout(() => {
                dropZone.innerHTML = `<p>Drag & Drop or <span>Click</span></p>`;
            }, 3000);
            loadDocuments(); // Refresh document list
        } else {
            alert(data.error);
            dropZone.innerHTML = `<p>Drag & Drop or <span>Click</span></p>`;
        }
    } catch (err) {
        console.error("Upload error", err);
        dropZone.innerHTML = `<p>Error uploading. Try again.</p>`;
    }
}

async function loadDocuments() {
    try {
        const response = await fetch(`${BASE_URL}/documents`);
        const data = await response.json();
        
        documentList.innerHTML = '';
        if (data.documents.length === 0) {
            documentList.innerHTML = `<li style="justify-content:center; color: var(--text-muted)">No documents</li>`;
            return;
        }

        data.documents.forEach(doc => {
            const li = document.createElement('li');
            li.innerHTML = `
                <input type="checkbox" id="doc-${doc}" value="${doc}" checked>
                <label for="doc-${doc}" style="cursor:pointer; flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;" title="${doc}">${doc}</label>
            `;
            documentList.appendChild(li);
        });
    } catch (e) {
        console.warn("Could not load documents, backend might be offline");
    }
}

function getSelectedDocuments() {
    const checkboxes = documentList.querySelectorAll('input[type="checkbox"]:checked');
    return Array.from(checkboxes).map(cb => cb.value);
}

async function sendMessage() {
    const message = chatInput.value.trim();
    if (!message) return;
    
    // UI Update - Add User Message
    addMessage(message, 'user');
    chatInput.value = '';
    chatInput.style.height = 'auto';
    sendBtn.disabled = true;
    
    const mode = modeSelector.value;
    const selectedDocs = getSelectedDocuments();
    
    // Add loading indicator
    const typingId = addTypingIndicator();
    
    try {
        const response = await fetch(`${BASE_URL}/chat`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ 
                query: message,
                mode: mode,
                selected_docs: mode === 'document' ? selectedDocs : []
            })
        });
        
        const data = await response.json();
        removeElement(typingId);
        
        if (response.ok) {
            addMessage(data.response, 'bot', data.context_used, data.debug_context);
        } else {
            addMessage(data.error || "An error occurred", 'bot');
        }
        
    } catch (e) {
        removeElement(typingId);
        addMessage("Failed to connect to the backend server. Is it running?", 'bot');
    } finally {
        sendBtn.disabled = false;
        chatInput.focus();
    }
}

function addMessage(text, sender, contextUsed = false, debugContext = null) {
    const msgDiv = document.createElement('div');
    msgDiv.className = `message ${sender}-msg`;
    
    let html = `<div class="bubble">${formatMessage(text)}`;
    
    if (contextUsed && sender === 'bot') {
        const timestamp = new Date().getTime();
        html += `<br><span class="context-badge" id="ctx-${timestamp}">View Retrieved Context</span>`;
        
        // Attach click event later
        setTimeout(() => {
            const badge = document.getElementById(`ctx-${timestamp}`);
            if (badge) {
                badge.addEventListener('click', () => {
                    contextPanel.style.display = 'block';
                    contextContent.textContent = debugContext || "No viewable context.";
                });
            }
        }, 50);
    }
    
    html += `</div>`;
    msgDiv.innerHTML = html;
    
    chatWindow.appendChild(msgDiv);
    chatWindow.scrollTop = chatWindow.scrollHeight;
}

function addTypingIndicator() {
    const id = 'typing-' + new Date().getTime();
    const msgDiv = document.createElement('div');
    msgDiv.className = `message bot-msg`;
    msgDiv.id = id;
    msgDiv.innerHTML = `
        <div class="bubble typing">
            <span></span><span></span><span></span>
        </div>
    `;
    chatWindow.appendChild(msgDiv);
    chatWindow.scrollTop = chatWindow.scrollHeight;
    return id;
}

function removeElement(id) {
    const el = document.getElementById(id);
    if (el) el.remove();
}

function formatMessage(text) {
    // Basic formatting for Markdown-like features (bold, line breaks)
    return text
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\n/g, '<br>');
}
