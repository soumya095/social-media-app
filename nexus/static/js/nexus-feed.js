/**
 * NEXUS Feed - Dynamic feed loading and infinite scroll
 */
const NexusFeed = {
    currentPage: 1,
    isLoading: false,
    hasMore: true,

    init() {
        this.loadFeed();
        this.initInfiniteScroll();
    },

    async loadFeed() {
        if (this.isLoading || !this.hasMore) return;
        this.isLoading = true;

        const scrollLoader = document.getElementById('scroll-loader');
        const feedLoader = document.getElementById('feed-loader');

        if (this.currentPage > 1) {
            scrollLoader.classList.remove('hidden');
        }

        try {
            const res = await fetch(`/api/feed/?page=${this.currentPage}`);
            const data = await res.json();

            // Hide skeleton loader
            if (this.currentPage === 1) {
                feedLoader.classList.add('hidden');
            }

            if (data.posts.length === 0 && this.currentPage === 1) {
                document.getElementById('empty-state').classList.remove('hidden');
                this.hasMore = false;
                return;
            }

            this.renderPosts(data.posts);
            this.hasMore = data.has_more;
            this.currentPage++;

        } catch (err) {
            console.error('Feed load error:', err);
            NexusCore.toast('Failed to load feed', 'error');
        } finally {
            this.isLoading = false;
            scrollLoader.classList.add('hidden');
        }
    },

    renderPosts(posts) {
        const container = document.getElementById('feed-container');

        posts.forEach((post, i) => {
            const card = document.createElement('article');
            card.className = 'nexus-post-card';
            card.dataset.postId = post.id;
            card.innerHTML = this.buildPostHTML(post);
            container.appendChild(card);

            // Entrance animation
            gsap.fromTo(card,
                { opacity: 0, y: 40 },
                {
                    opacity: 1,
                    y: 0,
                    duration: 0.6,
                    delay: i * 0.1,
                    ease: 'power3.out'
                }
            );
        });

        // Re-initialize Lucide icons for new elements
        lucide.createIcons();
    },

    buildPostHTML(post) {
        const mediaHTML = this.buildMediaHTML(post);

        return `
            <!-- Header -->
            <div class="flex items-center gap-3 p-4">
                <a href="/accounts/profile/${post.author.username}/" class="relative">
                    <img src="${post.author.avatar_url}" alt="${post.author.username}"
                        class="w-11 h-11 rounded-full ring-2 ring-nexus-accent/20
                        hover:ring-nexus-neon/50 transition-all duration-300">
                    ${post.author.is_verified ? `
                        <div class="absolute -bottom-0.5 -right-0.5 w-4 h-4 bg-nexus-blue rounded-full
                            flex items-center justify-center">
                            <i data-lucide="check" class="w-2.5 h-2.5 text-white"></i>
                        </div>
                    ` : ''}
                </a>
                <div class="flex-1 min-w-0">
                    <a href="/accounts/profile/${post.author.username}/"
                        class="font-semibold text-sm hover:text-nexus-neon transition-colors">
                        ${post.author.display_name || post.author.username}
                    </a>
                    <p class="text-xs text-gray-500">
                        ${post.location ? post.location + ' • ' : ''}${post.time_ago}
                    </p>
                </div>
                <button class="text-gray-500 hover:text-white transition-colors p-1">
                    <i data-lucide="more-horizontal" class="w-5 h-5"></i>
                </button>
            </div>

            <!-- Media -->
            <div class="relative overflow-hidden bg-nexus-bg">
                ${mediaHTML}
            </div>

            <!-- Actions & Caption -->
            <div class="p-4">
                <div class="flex items-center gap-4 mb-3">
                    <button class="nexus-action-btn"
                        onclick="NexusFeed.toggleLike('${post.id}', this)">
                        <i data-lucide="heart" class="w-6 h-6
                            ${post.is_liked ? 'fill-[#f72585] text-[#f72585]' : ''}"></i>
                    </button>
                    <button class="nexus-action-btn" onclick="NexusFeed.toggleComments('${post.id}')">
                        <i data-lucide="message-circle" class="w-6 h-6"></i>
                    </button>
                    <button class="nexus-action-btn">
                        <i data-lucide="send" class="w-6 h-6"></i>
                    </button>
                    <div class="flex-1"></div>
                    <button class="nexus-action-btn"
                        onclick="NexusFeed.toggleSave('${post.id}', this)">
                        <i data-lucide="bookmark" class="w-6 h-6
                            ${post.is_saved ? 'fill-white' : ''}"></i>
                    </button>
                </div>

                <p class="font-semibold text-sm mb-1" id="likes-${post.id}">
                    ${NexusCore.formatNumber(post.likes_count)} likes
                </p>

                ${post.caption ? `
                    <div class="text-sm">
                        <a href="/accounts/profile/${post.author.username}/"
                            class="font-semibold mr-1 hover:text-nexus-neon transition-colors">
                            ${post.author.username}
                        </a>
                        <span class="text-gray-300">${this.formatCaption(post.caption)}</span>
                    </div>
                ` : ''}

                ${post.comments_count > 0 ? `
                    <button class="text-gray-500 text-sm mt-1 hover:text-gray-300 transition-colors"
                        onclick="NexusFeed.toggleComments('${post.id}')">
                        View all ${post.comments_count} comments
                    </button>
                ` : ''}

                <!-- Comments Section (hidden by default) -->
                <div id="comments-${post.id}" class="hidden mt-3 space-y-2 max-h-60 overflow-y-auto">
                </div>

                <!-- Comment Input -->
                <div class="flex items-center gap-2 mt-3 pt-3 border-t border-nexus-border/30">
                    <input type="text" placeholder="Add a comment..."
                        class="flex-1 bg-transparent text-sm outline-none placeholder-gray-600"
                        id="comment-input-${post.id}"
                        onkeypress="if(event.key==='Enter') NexusFeed.submitComment('${post.id}')">
                    <button class="text-nexus-accent text-sm font-semibold hover:text-nexus-neon transition-colors"
                        onclick="NexusFeed.submitComment('${post.id}')">
                        Post
                    </button>
                </div>
            </div>
        `;
    },

    buildMediaHTML(post) {
        if (!post.media || post.media.length === 0) {
            return `<div class="aspect-square bg-nexus-card flex items-center justify-center p-8">
                <p class="text-gray-400 text-center">${post.caption || ''}</p>
            </div>`;
        }

        const media = post.media[0];
        if (media.media_type === 'video') {
            return `<video class="w-full aspect-video object-cover" controls preload="metadata">
                <source src="${media.file}" type="video/mp4">
            </video>`;
        }

        if (post.media.length > 1) {
            return `
                <div class="relative aspect-square">
                    <img src="${media.file}" class="w-full h-full object-cover"
                        loading="lazy" alt="Post media">
                    <div class="absolute top-3 right-3 bg-black/60 backdrop-blur-sm
                        rounded-full px-2 py-1 text-xs">
                        1/${post.media.length}
                    </div>
                </div>
            `;
        }

        return `<img src="${media.file}" class="w-full aspect-square object-cover"
            loading="lazy" alt="Post media">`;
    },

    formatCaption(caption) {
        // Convert hashtags to links
        return caption.replace(
            /#(\w+)/g,
            '<a href="/explore/?q=%23$1" class="text-nexus-accent hover:text-nexus-neon">#$1</a>'
        ).replace(
            /@(\w+)/g,
            '<a href="/accounts/profile/$1/" class="text-nexus-accent hover:text-nexus-neon">@$1</a>'
        );
    },

    async toggleLike(postId, btn) {
        try {
            const res = await NexusCore.fetch(`/posts/api/${postId}/like/`, {
                method: 'POST'
            });

            const icon = btn.querySelector('[data-lucide="heart"]');
            const likesEl = document.getElementById(`likes-${postId}`);

            if (res.status === 'liked') {
                icon.classList.add('fill-[#f72585]', 'text-[#f72585]');
                NexusAnimations.animateLike(btn);
            } else {
                icon.classList.remove('fill-[#f72585]', 'text-[#f72585]');
            }

            likesEl.textContent = `${NexusCore.formatNumber(res.likes_count)} likes`;

        } catch (err) {
            console.error('Like error:', err);
        }
    },

    async toggleSave(postId, btn) {
        try {
            const res = await NexusCore.fetch(`/posts/api/${postId}/save/`, {
                method: 'POST'
            });

            const icon = btn.querySelector('[data-lucide="bookmark"]');
            if (res.status === 'saved') {
                icon.classList.add('fill-white');
                NexusCore.toast('Post saved ✨', 'success');
            } else {
                icon.classList.remove('fill-white');
                NexusCore.toast('Post unsaved', 'info');
            }

            gsap.fromTo(btn, { scale: 0.7 }, { scale: 1, duration: 0.4, ease: 'elastic.out(1, 0.3)' });

        } catch (err) {
            console.error('Save error:', err);
        }
    },

    async toggleComments(postId) {
        const container = document.getElementById(`comments-${postId}`);
        const isHidden = container.classList.contains('hidden');

        if (isHidden) {
            container.classList.remove('hidden');
            await this.loadComments(postId);
            gsap.fromTo(container, { opacity: 0, height: 0 }, { opacity: 1, height: 'auto', duration: 0.4 });
        } else {
            gsap.to(container, {
                opacity: 0, height: 0, duration: 0.3,
                onComplete: () => container.classList.add('hidden')
            });
        }
    },

    async loadComments(postId) {
        try {
            const comments = await NexusCore.fetch(`/posts/api/${postId}/comments/`);
            const container = document.getElementById(`comments-${postId}`);

            container.innerHTML = comments.map(c => `
                <div class="flex gap-2">
                    <img src="${c.author.avatar_url}" class="w-7 h-7 rounded-full mt-0.5">
                    <div>
                        <p class="text-sm">
                            <a href="/accounts/profile/${c.author.username}/"
                                class="font-semibold mr-1 hover:text-nexus-neon transition-colors">
                                ${c.author.username}
                            </a>
                            <span class="text-gray-300">${c.text}</span>
                        </p>
                        <div class="flex gap-3 mt-1 text-xs text-gray-500">
                            <span>${new Date(c.created_at).toLocaleDateString()}</span>
                            <button class="hover:text-white">Reply</button>
                        </div>
                    </div>
                </div>
            `).join('') || '<p class="text-gray-500 text-sm text-center py-2">No comments yet</p>';

        } catch (err) {
            console.error('Comments error:', err);
        }
    },

    async submitComment(postId) {
        const input = document.getElementById(`comment-input-${postId}`);
        const text = input.value.trim();
        if (!text) return;

        try {
            const res = await NexusCore.fetch(`/posts/api/${postId}/comment/`, {
                method: 'POST',
                body: JSON.stringify({ text })
            });

            input.value = '';
            await this.loadComments(postId);

            // Show comments section
            const container = document.getElementById(`comments-${postId}`);
            if (container.classList.contains('hidden')) {
                container.classList.remove('hidden');
                gsap.fromTo(container, { opacity: 0 }, { opacity: 1, duration: 0.3 });
            }

            NexusCore.toast('Comment posted ✨', 'success');

        } catch (err) {
            console.error('Comment error:', err);
            NexusCore.toast('Failed to post comment', 'error');
        }
    },

    initInfiniteScroll() {
        const trigger = document.getElementById('scroll-trigger');

        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting && !this.isLoading && this.hasMore) {
                    this.loadFeed();
                }
            });
        }, { rootMargin: '200px' });

        if (trigger) observer.observe(trigger);
    }
};