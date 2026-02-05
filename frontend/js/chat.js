// ================================================
// Chat Functionality
// ================================================

class ChatManager {
    constructor() {
        this.messages = [];
        this.conversationId = this.generateId();
        this.chatMessages = document.getElementById('chatMessages');
        this.chatForm = document.getElementById('chatForm');
        this.chatInput = document.getElementById('chatInput');
        this.sendBtn = document.getElementById('sendBtn');

        this.init();
    }

    init() {
        // Handle form submission
        this.chatForm.addEventListener('submit', (e) => {
            e.preventDefault();
            this.handleSend();
        });

        // Handle Enter key (Shift+Enter for new line)
        this.chatInput.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.handleSend();
            }
        });

        // Auto-resize textarea
        this.chatInput.addEventListener('input', () => {
            this.chatInput.style.height = 'auto';
            this.chatInput.style.height = this.chatInput.scrollHeight + 'px';
        });

        // Quick action buttons
        document.querySelectorAll('.action-chip').forEach(chip => {
            chip.addEventListener('click', () => {
                const query = chip.dataset.query;
                this.chatInput.value = query;
                this.handleSend();
            });
        });
    }

    async handleSend() {
        const message = this.chatInput.value.trim();
        if (!message) return;

        // Clear input
        this.chatInput.value = '';
        this.chatInput.style.height = 'auto';

        // Add user message
        this.addUserMessage(message);

        // Show typing indicator
        const typingId = this.showTypingIndicator();

        // Disable input during processing
        this.setInputState(false);

        try {
            // Call API
            const response = await window.api.sendMessage(message, this.conversationId);

            // Remove typing indicator
            this.removeTypingIndicator(typingId);

            // Add assistant response
            this.addAssistantMessage(response.response, response.tool_calls);

        } catch (error) {
            console.error('Chat error:', error);
            this.removeTypingIndicator(typingId);
            this.addErrorMessage('Sorry, something went wrong. Please try again.');
        } finally {
            this.setInputState(true);
        }
    }

    addUserMessage(text) {
        const messageDiv = document.createElement('div');
        messageDiv.className = 'message user-message';
        messageDiv.innerHTML = `
            <div class="message-avatar">👤</div>
            <div class="message-content">
                <div class="message-bubble">
                    <p>${this.escapeHtml(text)}</p>
                </div>
            </div>
        `;
        this.chatMessages.appendChild(messageDiv);
        this.scrollToBottom();
    }

    addAssistantMessage(text, toolCalls = null) {
        const messageDiv = document.createElement('div');
        messageDiv.className = 'message assistant-message';

        let toolCallsHtml = '';
        if (toolCalls && toolCalls.length > 0) {
            toolCallsHtml = '<div class="tool-indicator">🔧 Used tools: ' +
                toolCalls.map(t => t.tool).join(', ') + '</div>';
        }

        messageDiv.innerHTML = `
            <div class="message-avatar">🤖</div>
            <div class="message-content">
                ${toolCallsHtml}
                <div class="message-bubble">
                    ${this.formatMessage(text)}
                </div>
            </div>
        `;
        this.chatMessages.appendChild(messageDiv);
        this.scrollToBottom();
    }

    addErrorMessage(text) {
        const messageDiv = document.createElement('div');
        messageDiv.className = 'message assistant-message';
        messageDiv.innerHTML = `
            <div class="message-avatar">⚠️</div>
            <div class="message-content">
                <div class="message-bubble">
                    <p style="color: var(--error-red);">${this.escapeHtml(text)}</p>
                </div>
            </div>
        `;
        this.chatMessages.appendChild(messageDiv);
        this.scrollToBottom();
    }

    showTypingIndicator() {
        const id = 'typing-' + Date.now();
        const typingDiv = document.createElement('div');
        typingDiv.id = id;
        typingDiv.className = 'message assistant-message';
        typingDiv.innerHTML = `
            <div class="message-avatar">🤖</div>
            <div class="message-content">
                <div class="typing-indicator">
                    <div class="typing-dot"></div>
                    <div class="typing-dot"></div>
                    <div class="typing-dot"></div>
                </div>
            </div>
        `;
        this.chatMessages.appendChild(typingDiv);
        this.scrollToBottom();
        return id;
    }

    removeTypingIndicator(id) {
        const el = document.getElementById(id);
        if (el) el.remove();
    }

    formatMessage(text) {
        // Simple markdown-like formatting
        text = this.escapeHtml(text);

        // Bold **text**
        text = text.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');

        // Lists
        text = text.replace(/^\d+\.\s(.+)/gm, '<li>$1</li>');
        text = text.replace(/(<li>.*<\/li>)/s, '<ol>$1</ol>');

        // Paragraphs
        text = text.split('\n\n').map(p => `<p>${p}</p>`).join('');

        return text;
    }

    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    setInputState(enabled) {
        this.chatInput.disabled = !enabled;
        this.sendBtn.disabled = !enabled;
        if (enabled) {
            this.chatInput.focus();
        }
    }

    scrollToBottom() {
        this.chatMessages.scrollTop = this.chatMessages.scrollHeight;
    }

    generateId() {
        return 'conv-' + Date.now() + '-' + Math.random().toString(36).substr(2, 9);
    }
}

// Initialize chat manager
window.chatManager = new ChatManager();
