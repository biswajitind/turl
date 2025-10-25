// TURL Web Interface JavaScript
class TURLApp {
    constructor() {
        this.apiBase = '/api';
        this.currentUrls = [];
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.setupNavigation();
        this.loadUrls();
    }

    setupEventListeners() {
        // URL shortening form
        document.getElementById('shortenBtn').addEventListener('click', () => this.shortenUrl());
        document.getElementById('urlInput').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this.shortenUrl();
        });

        // Custom code checkbox
        document.getElementById('customCodeCheck').addEventListener('change', (e) => {
            const customInput = document.getElementById('customCodeInput');
            customInput.disabled = !e.target.checked;
            if (e.target.checked) {
                customInput.focus();
            } else {
                customInput.value = '';
            }
        });

        // Custom code input validation
        document.getElementById('customCodeInput').addEventListener('input', (e) => {
            e.target.value = e.target.value.replace(/[^A-Za-z0-9]/g, '').toUpperCase();
        });

        // Search functionality
        document.getElementById('searchInput').addEventListener('input', (e) => {
            this.filterUrls(e.target.value);
        });
    }

    setupNavigation() {
        const navLinks = document.querySelectorAll('.nav-link');
        const sections = document.querySelectorAll('section');

        navLinks.forEach(link => {
            link.addEventListener('click', (e) => {
                e.preventDefault();
                const targetId = link.getAttribute('href').substring(1);
                
                // Update active nav link
                navLinks.forEach(l => l.classList.remove('active'));
                link.classList.add('active');

                // Show target section
                sections.forEach(section => {
                    section.classList.add('hidden');
                });
                document.getElementById(targetId).classList.remove('hidden');
            });
        });
    }

    async shortenUrl() {
        const urlInput = document.getElementById('urlInput');
        const customCodeCheck = document.getElementById('customCodeCheck');
        const customCodeInput = document.getElementById('customCodeInput');
        const shortenBtn = document.getElementById('shortenBtn');

        const originalUrl = urlInput.value.trim();
        if (!originalUrl) {
            this.showToast('Please enter a URL', 'error');
            return;
        }

        // Validate URL
        try {
            new URL(originalUrl);
        } catch {
            this.showToast('Please enter a valid URL', 'error');
            return;
        }

        // Prepare request data
        const requestData = {
            original_url: originalUrl
        };

        if (customCodeCheck.checked && customCodeInput.value) {
            if (customCodeInput.value.length !== 6) {
                this.showToast('Custom code must be exactly 6 characters', 'error');
                return;
            }
            requestData.custom_code = customCodeInput.value;
        }

        // Show loading state
        shortenBtn.disabled = true;
        shortenBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Shortening...';

        try {
            const response = await fetch(`${this.apiBase}/urls`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(requestData)
            });

            const data = await response.json();

            if (response.ok) {
                this.showResult(data);
                this.clearForm();
                this.loadUrls(); // Refresh URLs list
            } else {
                this.showToast(data.detail || 'Failed to shorten URL', 'error');
            }
        } catch (error) {
            console.error('Error:', error);
            this.showToast('Network error. Please try again.', 'error');
        } finally {
            shortenBtn.disabled = false;
            shortenBtn.innerHTML = '<i class="fas fa-compress-alt"></i> Shorten';
        }
    }

    showResult(data) {
        const resultSection = document.getElementById('resultSection');
        const originalUrlSpan = document.getElementById('originalUrl');
        const shortUrlSpan = document.getElementById('shortUrl');

        originalUrlSpan.textContent = data.original_url;
        shortUrlSpan.textContent = data.short_url;

        resultSection.classList.remove('hidden');
        resultSection.scrollIntoView({ behavior: 'smooth' });
    }

    clearForm() {
        document.getElementById('urlInput').value = '';
        document.getElementById('customCodeCheck').checked = false;
        document.getElementById('customCodeInput').value = '';
        document.getElementById('customCodeInput').disabled = true;
    }

    createAnother() {
        document.getElementById('resultSection').classList.add('hidden');
        document.getElementById('urlInput').focus();
    }

    viewAllUrls() {
        document.querySelector('[href="#urls"]').click();
    }

    async loadUrls() {
        const urlsList = document.getElementById('urlsList');
        urlsList.innerHTML = '<div class="loading"><i class="fas fa-spinner fa-spin"></i><span>Loading URLs...</span></div>';

        try {
            const response = await fetch(`${this.apiBase}/urls`);
            const data = await response.json();

            if (response.ok) {
                this.currentUrls = data.urls;
                this.renderUrls(data.urls);
            } else {
                urlsList.innerHTML = '<div class="loading"><i class="fas fa-exclamation-triangle"></i><span>Failed to load URLs</span></div>';
            }
        } catch (error) {
            console.error('Error loading URLs:', error);
            urlsList.innerHTML = '<div class="loading"><i class="fas fa-exclamation-triangle"></i><span>Network error</span></div>';
        }
    }

    renderUrls(urls) {
        const urlsList = document.getElementById('urlsList');
        
        if (urls.length === 0) {
            urlsList.innerHTML = '<div class="loading"><i class="fas fa-link"></i><span>No URLs created yet</span></div>';
            return;
        }

        urlsList.innerHTML = urls.map(url => `
            <div class="url-item">
                <div class="url-item-header">
                    <div class="url-item-title">${url.short_code}</div>
                    <div class="url-item-meta">
                        <span><i class="fas fa-calendar"></i> ${this.formatDate(url.created_at)}</span>
                        <span><i class="fas fa-mouse-pointer"></i> ${url.click_count} clicks</span>
                        <span class="status ${url.is_active ? 'active' : 'inactive'}">
                            <i class="fas fa-circle"></i> ${url.is_active ? 'Active' : 'Inactive'}
                        </span>
                    </div>
                </div>
                <div class="url-item-content">
                    <div class="url-display-item">
                        <span>${url.original_url}</span>
                        <button class="copy-btn" onclick="app.copyToClipboard('${url.original_url}')">
                            <i class="fas fa-copy"></i>
                        </button>
                    </div>
                    <div class="url-display-item">
                        <span>${url.short_url}</span>
                        <button class="copy-btn" onclick="app.copyToClipboard('${url.short_url}')">
                            <i class="fas fa-copy"></i>
                        </button>
                    </div>
                </div>
                <div class="url-item-actions">
                    <button class="btn btn-outline btn-small" onclick="app.toggleUrlStatus('${url.short_code}', ${url.is_active})">
                        <i class="fas fa-${url.is_active ? 'pause' : 'play'}"></i>
                        ${url.is_active ? 'Deactivate' : 'Activate'}
                    </button>
                    <button class="btn btn-danger btn-small" onclick="app.deleteUrl('${url.short_code}')">
                        <i class="fas fa-trash"></i>
                        Delete
                    </button>
                </div>
            </div>
        `).join('');
    }

    filterUrls(searchTerm) {
        const filteredUrls = this.currentUrls.filter(url => 
            url.original_url.toLowerCase().includes(searchTerm.toLowerCase()) ||
            url.short_code.toLowerCase().includes(searchTerm.toLowerCase())
        );
        this.renderUrls(filteredUrls);
    }

    async toggleUrlStatus(shortCode, currentStatus) {
        try {
            const response = await fetch(`${this.apiBase}/urls/${shortCode}`, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    is_active: !currentStatus
                })
            });

            if (response.ok) {
                this.showToast(`URL ${!currentStatus ? 'activated' : 'deactivated'} successfully`);
                this.loadUrls();
            } else {
                const data = await response.json();
                this.showToast(data.detail || 'Failed to update URL status', 'error');
            }
        } catch (error) {
            console.error('Error updating URL status:', error);
            this.showToast('Network error. Please try again.', 'error');
        }
    }

    async deleteUrl(shortCode) {
        if (!confirm('Are you sure you want to delete this URL?')) {
            return;
        }

        try {
            const response = await fetch(`${this.apiBase}/urls/${shortCode}`, {
                method: 'DELETE'
            });

            if (response.ok) {
                this.showToast('URL deleted successfully');
                this.loadUrls();
            } else {
                const data = await response.json();
                this.showToast(data.detail || 'Failed to delete URL', 'error');
            }
        } catch (error) {
            console.error('Error deleting URL:', error);
            this.showToast('Network error. Please try again.', 'error');
        }
    }

    async copyToClipboard(text) {
        try {
            await navigator.clipboard.writeText(text);
            this.showToast('Copied to clipboard!');
        } catch (error) {
            // Fallback for older browsers
            const textArea = document.createElement('textarea');
            textArea.value = text;
            document.body.appendChild(textArea);
            textArea.select();
            document.execCommand('copy');
            document.body.removeChild(textArea);
            this.showToast('Copied to clipboard!');
        }
    }

    refreshUrls() {
        this.loadUrls();
    }

    showToast(message, type = 'success') {
        const toast = document.getElementById('toast');
        const toastMessage = document.getElementById('toastMessage');
        
        toastMessage.textContent = message;
        toast.className = `toast ${type}`;
        toast.classList.remove('hidden');

        setTimeout(() => {
            toast.classList.add('hidden');
        }, 3000);
    }

    formatDate(dateString) {
        const date = new Date(dateString);
        return date.toLocaleDateString() + ' ' + date.toLocaleTimeString();
    }
}

// Initialize the app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.app = new TURLApp();
});

// Global functions for HTML onclick handlers
function copyToClipboard(elementId) {
    const element = document.getElementById(elementId);
    if (element) {
        app.copyToClipboard(element.textContent);
    }
}

function createAnother() {
    app.createAnother();
}

function viewAllUrls() {
    app.viewAllUrls();
}

function refreshUrls() {
    app.refreshUrls();
}
