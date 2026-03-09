// Main JavaScript for AI Teacher Assistant Web Interface

// API Base URL
const API_BASE = '/api';

// ==================== TOAST NOTIFICATIONS ====================
function showToast(message, type = 'info') {
    const container = document.getElementById('toast-container');
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;

    const icons = {
        success: 'fa-circle-check',
        error: 'fa-circle-xmark',
        warning: 'fa-triangle-exclamation',
        info: 'fa-circle-info'
    };

    toast.innerHTML = `
        <i class="fas ${icons[type]} toast-icon"></i>
        <div class="toast-message">${message}</div>
    `;

    container.appendChild(toast);

    // Auto remove after 4 seconds
    setTimeout(() => {
        toast.style.animation = 'slideOutRight 0.3s ease-out';
        setTimeout(() => toast.remove(), 300);
    }, 4000);
}

// ==================== LOADING OVERLAY ====================
function showLoading(message = 'Working on it...') {
    const overlay = document.getElementById('loading-overlay');
    const messageEl = document.getElementById('loading-message');
    messageEl.textContent = message;
    overlay.style.display = 'flex';
}

function hideLoading() {
    const overlay = document.getElementById('loading-overlay');
    overlay.style.display = 'none';
}

// ==================== BUTTON LOADING STATES ====================
function setButtonLoading(button, loading = true) {
    if (loading) {
        button.disabled = true;
        button.dataset.originalText = button.innerHTML;
        button.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Processing...';
    } else {
        button.disabled = false;
        button.innerHTML = button.dataset.originalText || button.innerHTML;
    }
}

// ==================== API HELPER ====================
async function apiCall(endpoint, method = 'GET', data = null) {
    const options = {
        method,
        headers: {
            'Content-Type': 'application/json'
        }
    };

    if (data) {
        options.body = JSON.stringify(data);
    }

    try {
        const response = await fetch(`${API_BASE}${endpoint}`, options);
        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || 'Request failed');
        }

        return result;
    } catch (error) {
        console.error('API call failed:', error);
        throw error;
    }
}

// ==================== COPY TO CLIPBOARD ====================
function copyToClipboard(text, button = null) {
    navigator.clipboard.writeText(text).then(() => {
        showToast('Copied to clipboard!', 'success');
        if (button) {
            const originalHTML = button.innerHTML;
            button.innerHTML = '<i class="fas fa-check"></i> Copied!';
            setTimeout(() => {
                button.innerHTML = originalHTML;
            }, 2000);
        }
    }).catch(err => {
        showToast('Failed to copy to clipboard', 'error');
        console.error('Copy failed:', err);
    });
}

// ==================== FORM VALIDATION ====================
function validateForm(formElement) {
    const inputs = formElement.querySelectorAll('input[required], select[required], textarea[required]');
    let isValid = true;

    inputs.forEach(input => {
        if (!input.value.trim()) {
            isValid = false;
            input.style.borderColor = 'var(--danger)';
            setTimeout(() => {
                input.style.borderColor = '';
            }, 2000);
        }
    });

    if (!isValid) {
        showToast('Please fill in all required fields', 'warning');
    }

    return isValid;
}

// ==================== GREETING BASED ON TIME ====================
function getTimeBasedGreeting() {
    const hour = new Date().getHours();
    if (hour < 12) return 'Good morning';
    if (hour < 17) return 'Good afternoon';
    return 'Good evening';
}

// ==================== LOCAL STORAGE HELPERS ====================
function saveToLocalStorage(key, data) {
    try {
        localStorage.setItem(key, JSON.stringify(data));
    } catch (e) {
        console.error('Failed to save to localStorage:', e);
    }
}

function getFromLocalStorage(key) {
    try {
        const data = localStorage.getItem(key);
        return data ? JSON.parse(data) : null;
    } catch (e) {
        console.error('Failed to read from localStorage:', e);
        return null;
    }
}

// ==================== AUTO-SAVE DRAFT ====================
function setupAutoSave(formId, storageKey) {
    const form = document.getElementById(formId);
    if (!form) return;

    // Load saved draft
    const savedData = getFromLocalStorage(storageKey);
    if (savedData) {
        Object.keys(savedData).forEach(key => {
            const input = form.querySelector(`[name="${key}"]`);
            if (input) input.value = savedData[key];
        });
        showToast('Draft restored!', 'info');
    }

    // Auto-save on input
    form.addEventListener('input', () => {
        const formData = new FormData(form);
        const data = Object.fromEntries(formData);
        saveToLocalStorage(storageKey, data);
    });

    // Clear draft on successful submit
    form.addEventListener('submit', () => {
        localStorage.removeItem(storageKey);
    });
}

// ==================== SMOOTH SCROLL ====================
function smoothScrollTo(element) {
    element.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// ==================== ABOUT MODAL ====================
function showAbout() {
    showToast('AI Teacher Assistant - Powered by Google Gemini 2.5 Flash', 'info');
}

// ==================== INITIALIZE ====================
document.addEventListener('DOMContentLoaded', () => {
    console.log('🎓 AI Teacher Assistant initialized');

    // Add smooth scrolling to anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                smoothScrollTo(target);
            }
        });
    });

    // Add copy buttons to result containers
    document.querySelectorAll('.result-content').forEach(container => {
        if (!container.querySelector('.copy-btn')) {
            const copyBtn = document.createElement('button');
            copyBtn.className = 'btn btn-secondary';
            copyBtn.innerHTML = '<i class="fas fa-copy"></i> Copy';
            copyBtn.onclick = () => copyToClipboard(container.textContent, copyBtn);

            const actions = container.parentElement.querySelector('.result-actions');
            if (actions) {
                actions.insertBefore(copyBtn, actions.firstChild);
            }
        }
    });

    // Show welcome message
    const greeting = getTimeBasedGreeting();
    console.log(`${greeting}, Teacher! 👋`);
});

// ==================== EXPORT ====================
window.AITeacherAssistant = {
    showToast,
    showLoading,
    hideLoading,
    setButtonLoading,
    apiCall,
    copyToClipboard,
    validateForm,
    getTimeBasedGreeting,
    setupAutoSave,
    smoothScrollTo
};
