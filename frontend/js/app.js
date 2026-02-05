// ================================================
// Main Application Logic
// ================================================

class App {
    constructor() {
        this.currentView = 'chat';
        this.init();
    }

    init() {
        // View navigation
        document.querySelectorAll('.nav-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                const view = btn.dataset.view;
                this.switchView(view);
            });
        });

        // Check backend health on load
        this.checkHealth();

        // Load dashboard data
        this.loadDashboard();
    }

    switchView(viewName) {
        // Update nav buttons
        document.querySelectorAll('.nav-btn').forEach(btn => {
            btn.classList.toggle('active', btn.dataset.view === viewName);
        });

        // Update views
        document.querySelectorAll('.view-section').forEach(section => {
            section.classList.toggle('active', section.id === `${viewName}-view`);
        });

        this.currentView = viewName;

        // Load data for dashboard view
        if (viewName === 'dashboard') {
            this.loadDashboard();
        }
    }

    async checkHealth() {
        try {
            const health = await window.api.healthCheck();
            console.log('Backend health:', health);

            if (health.status !== 'healthy') {
                this.showNotification('⚠️ Backend server is offline', 'warning');
            }
        } catch (error) {
            console.error('Health check failed:', error);
            this.showNotification('⚠️ Cannot connect to backend. Start the server with: python backend/server.py', 'error');
        }
    }

    async loadDashboard() {
        try {
            const data = await window.api.getPipelines();
            this.renderPipelines(data);
        } catch (error) {
            console.error('Failed to load pipelines:', error);
            document.getElementById('pipelinesGrid').innerHTML = `
                <p style="color: var(--error-red); text-align: center; padding: 2rem;">
                    Failed to load pipelines. Make sure the backend server is running.
                </p>
            `;
        }
    }

    renderPipelines(data) {
        const grid = document.getElementById('pipelinesGrid');

        if (!data.pipelines || data.pipelines.length === 0) {
            grid.innerHTML = '<p class="loading-spinner">No pipelines found</p>';
            return;
        }

        grid.innerHTML = data.pipelines.map(pipeline => `
            <div class="pipeline-card">
                <div class="pipeline-header">
                    <div class="pipeline-name">${pipeline.name}</div>
                    <span class="pipeline-status ${pipeline.status || 'success'}">
                        ${pipeline.status || 'Active'}
                    </span>
                </div>
                <div class="pipeline-meta">
                    Last run: ${pipeline.last_run ? new Date(pipeline.last_run).toLocaleString() : 'N/A'}
                </div>
            </div>
        `).join('');
    }

    showNotification(message, type = 'info') {
        // Simple console notification for now
        console.log(`[${type.toUpperCase()}] ${message}`);
    }

    showLoading() {
        document.getElementById('loadingOverlay').classList.add('active');
    }

    hideLoading() {
        document.getElementById('loadingOverlay').classList.remove('active');
    }
}

// Initialize app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.app = new App();
});
