// ================================================
// API Layer - Backend Communication
// ================================================

const API_BASE_URL = 'http://localhost:8001/api';

// API Client
const api = {
    /**
     * Send chat message to Azure OpenAI via backend
     */
    async sendMessage(message, conversationId = null) {
        const response = await fetch(`${API_BASE_URL}/chat`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                message,
                conversation_id: conversationId
            })
        });

        if (!response.ok) {
            throw new Error(`API Error: ${response.statusText}`);
        }

        return await response.json();
    },

    /**
     * Get all pipelines from Azure Data Factory
     */
    async getPipelines() {
        const response = await fetch(`${API_BASE_URL}/pipelines`);

        if (!response.ok) {
            throw new Error(`API Error: ${response.statusText}`);
        }

        return await response.json();
    },

    /**
     * Check backend health
     */
    async healthCheck() {
        try {
            const response = await fetch(`${API_BASE_URL}/health`);
            return await response.json();
        } catch (error) {
            return { status: 'offline', error: error.message };
        }
    }
};

// Export for use in other files
window.api = api;
