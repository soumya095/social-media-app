/**
 * NEXUS Notifications - WebSocket-powered real-time notifications
 */
const NexusNotifications = {
    socket: null,

    init() {
        this.connectWebSocket();
    },

    connectWebSocket() {
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const wsUrl = `${protocol}//${window.location.host}/ws/notifications/`;

        this.socket = new WebSocket(wsUrl);

        this.socket.onmessage = (event) => {
            const notification = JSON.parse(event.data);
            this.showNotification(notification);
        };

        this.socket.onclose = () => {
            setTimeout(() => this.connectWebSocket(), 5000);
        };
    },

    showNotification(notif) {
        // Update badge
        const badge = document.getElementById('notif-badge');
        const current = parseInt(badge.textContent) || 0;
        badge.textContent = current + 1;
        badge.classList.remove('hidden');

        // Show toast
        NexusCore.toast(notif.text, 'info');
    }
};

// Initialize if user is authenticated
document.addEventListener('DOMContentLoaded', () => {
    if (document.querySelector('#nexus-sidebar')) {
        NexusNotifications.init();
    }
});