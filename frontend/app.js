// API Configuration
const API_BASE_URL = 'http://localhost:8000';

// DOM Elements
const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');
const browseBtn = document.getElementById('browseBtn');
const uploadProgress = document.getElementById('uploadProgress');
const progressFill = document.getElementById('progressFill');
const progressText = document.getElementById('progressText');
const documentsList = document.getElementById('documentsList');
const questionInput = document.getElementById('questionInput');
const sendBtn = document.getElementById('sendBtn');
const chatMessages = document.getElementById('chatMessages');

// State
let documents = [];

// ===== Initialization =====
document.addEventListener('DOMContentLoaded', () => {
    initializeEventListeners();
    loadDocuments();
    autoResizeTextarea();
});

// ===== Event Listeners =====
function initializeEventListeners() {
    // Upload area events
    uploadArea.addEventListener('click', () => fileInput.click());
    browseBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        fileInput.click();
    });
    fileInput.addEventListener('change', handleFileSelect);

    // Drag and drop
    uploadArea.addEventListener('dragover', handleDragOver);
    uploadArea.addEventListener('dragleave', handleDragLeave);
    uploadArea.addEventListener('drop', handleDrop);

    // Q&A events
    sendBtn.addEventListener('click', handleSendQuestion);
    questionInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            handleSendQuestion();
        }
    });
}

// ===== File Upload Handlers =====
function handleDragOver(e) {
    e.preventDefault();
    uploadArea.classList.add('drag-over');
}

function handleDragLeave(e) {
    e.preventDefault();
    uploadArea.classList.remove('drag-over');
}

function handleDrop(e) {
    e.preventDefault();
    uploadArea.classList.remove('drag-over');

    const files = e.dataTransfer.files;
    if (files.length > 0) {
        uploadFile(files[0]);
    }
}

function handleFileSelect(e) {
    const files = e.target.files;
    if (files.length > 0) {
        uploadFile(files[0]);
    }
}

async function uploadFile(file) {
    // Validate file type
    if (!file.name.endsWith('.pdf')) {
        showNotification('Please upload a PDF file', 'error');
        return;
    }

    // Show progress
    uploadProgress.style.display = 'block';
    progressFill.style.width = '0%';
    progressText.textContent = 'Uploading...';

    const formData = new FormData();
    formData.append('file', file);

    try {
        // Simulate progress
        let progress = 0;
        const progressInterval = setInterval(() => {
            progress += 10;
            if (progress <= 90) {
                progressFill.style.width = `${progress}%`;
            }
        }, 200);

        const response = await fetch(`${API_BASE_URL}/upload`, {
            method: 'POST',
            body: formData
        });

        clearInterval(progressInterval);

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Upload failed');
        }

        const result = await response.json();

        // Complete progress
        progressFill.style.width = '100%';
        progressText.textContent = 'Processing complete!';

        setTimeout(() => {
            uploadProgress.style.display = 'none';
        }, 1500);

        showNotification(`Successfully uploaded ${result.filename}`, 'success');
        loadDocuments();

    } catch (error) {
        console.error('Upload error:', error);
        uploadProgress.style.display = 'none';
        showNotification(error.message || 'Failed to upload document', 'error');
    }

    // Reset file input
    fileInput.value = '';
}

// ===== Document Management =====
async function loadDocuments() {
    try {
        const response = await fetch(`${API_BASE_URL}/documents`);

        if (!response.ok) {
            throw new Error('Failed to load documents');
        }

        const data = await response.json();
        documents = data.documents || [];
        renderDocuments();

    } catch (error) {
        console.error('Load documents error:', error);
        showNotification('Failed to load documents', 'error');
    }
}

function renderDocuments() {
    if (documents.length === 0) {
        documentsList.innerHTML = `
            <div class="empty-state">
                <div class="empty-icon">📭</div>
                <p>No documents uploaded yet</p>
            </div>
        `;
        return;
    }

    documentsList.innerHTML = documents.map(doc => `
        <div class="document-card" data-id="${doc.id}">
            <div class="document-info">
                <h3>📄 ${doc.filename}</h3>
                <p>${doc.chunks} chunks</p>
            </div>
            <button class="btn btn-delete" onclick="deleteDocument('${doc.id}')">Delete</button>
        </div>
    `).join('');
}

async function deleteDocument(docId) {
    if (!confirm('Are you sure you want to delete this document?')) {
        return;
    }

    try {
        const response = await fetch(`${API_BASE_URL}/documents/${docId}`, {
            method: 'DELETE'
        });

        if (!response.ok) {
            throw new Error('Failed to delete document');
        }

        showNotification('Document deleted successfully', 'success');
        loadDocuments();

    } catch (error) {
        console.error('Delete error:', error);
        showNotification('Failed to delete document', 'error');
    }
}

// ===== Q&A Handlers =====
async function handleSendQuestion() {
    const question = questionInput.value.trim();

    if (!question) {
        return;
    }

    if (documents.length === 0) {
        showNotification('Please upload documents first', 'error');
        return;
    }

    // Clear input
    questionInput.value = '';
    questionInput.style.height = 'auto';

    // Remove welcome message if present
    const welcomeMsg = chatMessages.querySelector('.welcome-message');
    if (welcomeMsg) {
        welcomeMsg.remove();
    }

    // Add question to chat
    addMessageToChat('question', question);

    // Add loading indicator
    const loadingId = addLoadingMessage();

    try {
        const response = await fetch(`${API_BASE_URL}/query`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ question })
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Query failed');
        }

        const result = await response.json();

        // Remove loading indicator
        removeLoadingMessage(loadingId);

        // Add answer to chat
        addMessageToChat('answer', result.answer, result.sources);

    } catch (error) {
        console.error('Query error:', error);
        removeLoadingMessage(loadingId);
        showNotification(error.message || 'Failed to get answer', 'error');
    }
}

function addMessageToChat(type, content, sources = null) {
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message';

    if (type === 'question') {
        messageDiv.innerHTML = `
            <div class="message-question">
                ${escapeHtml(content)}
            </div>
        `;
    } else {
        const sourcesHtml = sources && sources.length > 0 ? `
            <div class="sources">
                <h4>📚 Sources:</h4>
                ${sources.map((source, idx) => `
                    <div class="source-item">
                        <div class="source-header">Source ${idx + 1}: ${escapeHtml(source.source)} (Page ${source.page})</div>
                        <div class="source-content">${escapeHtml(source.content)}</div>
                    </div>
                `).join('')}
            </div>
        ` : '';

        messageDiv.innerHTML = `
            <div class="message-answer">
                <div class="message-answer-text">${escapeHtml(content)}</div>
                ${sourcesHtml}
            </div>
        `;
    }

    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function addLoadingMessage() {
    const loadingId = `loading-${Date.now()}`;
    const loadingDiv = document.createElement('div');
    loadingDiv.className = 'message';
    loadingDiv.id = loadingId;
    loadingDiv.innerHTML = `
        <div class="loading-message">
            <span>Thinking</span>
            <div class="loading-dots">
                <div class="loading-dot"></div>
                <div class="loading-dot"></div>
                <div class="loading-dot"></div>
            </div>
        </div>
    `;

    chatMessages.appendChild(loadingDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;

    return loadingId;
}

function removeLoadingMessage(loadingId) {
    const loadingDiv = document.getElementById(loadingId);
    if (loadingDiv) {
        loadingDiv.remove();
    }
}

// ===== Utilities =====
function autoResizeTextarea() {
    questionInput.addEventListener('input', function () {
        this.style.height = 'auto';
        this.style.height = Math.min(this.scrollHeight, 120) + 'px';
    });
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function showNotification(message, type = 'info') {
    // Simple console notification (can be enhanced with toast notifications)
    console.log(`[${type.toUpperCase()}] ${message}`);

    // You can add a toast notification library here for better UX
    if (type === 'error') {
        alert(message);
    }
}
