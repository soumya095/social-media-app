/**
 * NEXUS Messaging - WebSocket-powered real-time chat
 */
const NexusMessaging = {
    socket: null,
    conversationId: null,
    username: null,
    typingTimeout: null,

    init(conversationId, username) {
        this.conversationId = conversationId;
        this.username = username;
        this.loadMessages();
        this.connectWebSocket();
        this.initTypingDetection();
    },

    connectWebSocket() {
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const wsUrl = `${protocol}//${window.location.host}/ws/chat/${this.conversationId}/`;

        this.socket = new WebSocket(wsUrl);

        this.socket.onopen = () => {
            console.log('Chat WebSocket connected');
        };

        this.socket.onmessage = (event) => {
            const data = JSON.parse(event.data);

            if (data.type === 'message') {
                this.appendMessage(data.message);
                this.scrollToBottom();
            } else if (data.type === 'typing') {
                this.showTypingIndicator(data.username, data.is_typing);
            }
        };

        this.socket.onclose = () => {
            console.log('Chat WebSocket disconnected, reconnecting...');
            setTimeout(() => this.connectWebSocket(), 3000);
        };
    },

    async loadMessages() {
        try {
            const res = await fetch(`/messages/api/${this.conversationId}/messages/`);
            const messages = await res.json();
            const container = document.getElementById('messages-container');
            container.innerHTML = '';

            messages.forEach(msg => {
                this.appendMessage(msg, false);
            });

            this.scrollToBottom(false);

        } catch (err) {
            console.error('Load messages error:', err);
        }
    },

    appendMessage(msg, animate = true) {
        const container = document.getElementById('messages-container');
        const isSent = msg.sender.username === this.username;

        const div = document.createElement('div');
        div.className = `flex ${isSent ? 'justify-end' : 'justify-start'}`;
        div.innerHTML = `
            <div class="max-w-[75%] ${isSent ? 'nexus-msg-sent' : 'nexus-msg-received'}
                px-4 py-2.5 text-sm">
                ${!isSent ? `<p class="text-xs font-semibold text-nexus-accent mb-1">${msg.sender.username}</p>` : ''}
                <p>${msg.text}</p>
                <p class="text-[10px] ${isSent ? 'text-white/60' : 'text-gray-500'} mt-1 text-right">
                    ${new Date(msg.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                </p>
            </div>
        `;

        container.appendChild(div);

        if (animate) {
            gsap.fromTo(div,
                { opacity: 0, y: 20, scale: 0.95 },
                { opacity: 1, y: 0, scale: 1, duration: 0.3, ease: 'power2.out' }
            );
        }
    },

    scrollToBottom(smooth = true) {
        const container = document.getElementById('messages-container');
        if (smooth) {
            container.scrollTo({ top: container.scrollHeight, behavior: 'smooth' });
        } else {
            container.scrollTop = container.scrollHeight;
        }
    },

    showTypingIndicator(username, isTyping) {
        const el = document.getElementById('typing-status');
        if (username !== this.username) {
            if (isTyping) {
                el.textContent = `${username} is typing...`;
                el.classList.remove('hidden');
            } else {
                el.classList.add('hidden');
            }
        }
    },

    initTypingDetection() {
        const input = document.getElementById('message-input');
        input.addEventListener('input', () => {
            if (this.socket && this.socket.readyState === WebSocket.OPEN) {
                this.socket.send(JSON.stringify({
                    type: 'typing',
                    is_typing: true
                }));

                clearTimeout(this.typingTimeout);
                this.typingTimeout = setTimeout(() => {
                    this.socket.send(JSON.stringify({
                        type: 'typing',
                        is_typing: false
                    }));
                }, 2000);
            }
        });
    }
};

function sendMessage() {
    const input = document.getElementById('message-input');
    const text = input.value.trim();
    if (!text) return;

    if (NexusMessaging.socket && NexusMessaging.socket.readyState === WebSocket.OPEN) {
        NexusMessaging.socket.send(JSON.stringify({
            type: 'message',
            text: text
        }));
        input.value = '';

        // Stop typing indicator
        NexusMessaging.socket.send(JSON.stringify({
            type: 'typing',
            is_typing: false
        }));
    }
}