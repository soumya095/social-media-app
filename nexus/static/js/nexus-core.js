/**
 * NEXUS Core - Utility functions and global behaviors
 */
const NexusCore = {
    /**
     * Show toast notification
     */
    toast(message, type = 'info', duration = 3000) {
        const container = document.getElementById('toast-container');
        const toast = document.createElement('div');
        toast.className = `nexus-toast ${type}`;
        toast.textContent = message;
        container.appendChild(toast);

        // Auto-remove
        setTimeout(() => {
            gsap.to(toast, {
                opacity: 0,
                x: 100,
                duration: 0.3,
                onComplete: () => toast.remove()
            });
        }, duration);
    },

    /**
     * AJAX helper with CSRF
     */
    async fetch(url, options = {}) {
        const defaults = {
            headers: {
                'X-CSRFToken': CSRF_TOKEN,
                'Content-Type': 'application/json',
            },
        };
        const config = { ...defaults, ...options };
        if (options.headers) {
            config.headers = { ...defaults.headers, ...options.headers };
        }
        const response = await fetch(url, config);
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }
        return response.json();
    },

    /**
     * Format numbers (1000 → 1K)
     */
    formatNumber(num) {
        if (num >= 1000000) return (num / 1000000).toFixed(1) + 'M';
        if (num >= 1000) return (num / 1000).toFixed(1) + 'K';
        return num.toString();
    },

    /**
     * Debounce function
     */
    debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            clearTimeout(timeout);
            timeout = setTimeout(() => func.apply(this, args), wait);
        };
    }
};

// Notification Panel Toggle
function toggleNotifications() {
    const panel = document.getElementById('notification-panel');
    const overlay = document.getElementById('notification-overlay');
    const isOpen = !panel.classList.contains('translate-x-full');

    if (isOpen) {
        panel.classList.add('translate-x-full');
        overlay.classList.add('hidden');
    } else {
        panel.classList.remove('translate-x-full');
        overlay.classList.remove('hidden');
        loadNotifications();
    }
}

async function loadNotifications() {
    try {
        const data = await NexusCore.fetch('/notifications/api/');
        const list = document.getElementById('notification-list');

        list.innerHTML = data.notifications.map(n => `
            <a href="${n.link || '#'}"
                class="flex items-center gap-3 p-3 rounded-xl
                ${n.is_read ? 'opacity-60' : 'bg-nexus-accent/5'}
                hover:bg-nexus-card/50 transition-colors">
                <img src="${n.sender.avatar_url}" class="w-10 h-10 rounded-full">
                <div class="flex-1 min-w-0">
                    <p class="text-sm">${n.text}</p>
                    <p class="text-xs text-gray-500 mt-0.5">${new Date(n.created_at).toLocaleDateString()}</p>
                </div>
                ${!n.is_read ? '<div class="w-2 h-2 rounded-full bg-nexus-accent"></div>' : ''}
            </a>
        `).join('') || '<p class="text-center text-gray-500 py-8">No notifications yet</p>';

        // Mark all as read
        if (data.unread_count > 0) {
            await NexusCore.fetch('/notifications/api/read/', { method: 'POST' });
            updateNotifBadge(0);
        }
    } catch (err) {
        console.error('Load notifications error:', err);
    }
}

function updateNotifBadge(count) {
    const badge = document.getElementById('notif-badge');
    if (badge) {
        if (count > 0) {
            badge.textContent = count;
            badge.classList.remove('hidden');
        } else {
            badge.classList.add('hidden');
        }
    }
}

// Poll for unread notifications
async function pollNotifications() {
    try {
        const data = await NexusCore.fetch('/notifications/api/unread-count/');
        updateNotifBadge(data.unread_count);
    } catch (err) {
        // Silent fail
    }
}

// Poll every 30 seconds
setInterval(pollNotifications, 30000);
document.addEventListener('DOMContentLoaded', pollNotifications);