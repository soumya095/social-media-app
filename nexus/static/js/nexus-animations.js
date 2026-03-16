/**
 * NEXUS Animations - GSAP-powered interaction animations
 */
const NexusAnimations = {
    init() {
        this.initPageTransitions();
        this.initScrollAnimations();
        this.initHoverEffects();
        this.initParallax();
    },

    /**
     * Page entrance animations
     */
    initPageTransitions() {
        // Animate all entrance elements
        gsap.utils.toArray('.nexus-entrance').forEach((el, i) => {
            const delay = parseFloat(el.style.animationDelay) || i * 0.1;
            gsap.fromTo(el,
                { opacity: 0, y: 30 },
                {
                    opacity: 1,
                    y: 0,
                    duration: 0.7,
                    delay: delay,
                    ease: 'power3.out',
                    clearProps: 'all'
                }
            );
        });
    },

    /**
     * Scroll-triggered animations
     */
    initScrollAnimations() {
        gsap.registerPlugin(ScrollTrigger);

        // Animate post cards on scroll
        gsap.utils.toArray('.nexus-post-card').forEach(card => {
            gsap.fromTo(card,
                { opacity: 0, y: 40 },
                {
                    opacity: 1,
                    y: 0,
                    duration: 0.6,
                    ease: 'power2.out',
                    scrollTrigger: {
                        trigger: card,
                        start: 'top bottom-=50',
                        toggleActions: 'play none none none'
                    }
                }
            );
        });
    },

    /**
     * Physics-based hover effects
     */
    initHoverEffects() {
        // Card tilt on hover
        document.querySelectorAll('.nexus-post-card, .nexus-glass-card').forEach(card => {
            card.addEventListener('mousemove', (e) => {
                const rect = card.getBoundingClientRect();
                const x = e.clientX - rect.left;
                const y = e.clientY - rect.top;
                const centerX = rect.width / 2;
                const centerY = rect.height / 2;

                const rotateX = (y - centerY) / centerY * -3;
                const rotateY = (x - centerX) / centerX * 3;

                gsap.to(card, {
                    rotateX: rotateX,
                    rotateY: rotateY,
                    duration: 0.4,
                    ease: 'power2.out',
                    transformPerspective: 1000
                });
            });

            card.addEventListener('mouseleave', () => {
                gsap.to(card, {
                    rotateX: 0,
                    rotateY: 0,
                    duration: 0.6,
                    ease: 'elastic.out(1, 0.5)'
                });
            });
        });

        // Icon bounce on click
        document.querySelectorAll('.nexus-action-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                gsap.fromTo(btn,
                    { scale: 0.7 },
                    {
                        scale: 1,
                        duration: 0.5,
                        ease: 'elastic.out(1, 0.3)'
                    }
                );
            });
        });
    },

    /**
     * Parallax scrolling effect for background
     */
    initParallax() {
        const orbs = document.querySelectorAll('.nexus-orb');
        window.addEventListener('scroll', () => {
            const scrollY = window.scrollY;
            orbs.forEach((orb, i) => {
                const speed = (i + 1) * 0.1;
                gsap.to(orb, {
                    y: scrollY * speed,
                    duration: 0.5,
                    ease: 'none'
                });
            });
        });
    },

    /**
     * Like button explosion animation
     */
    animateLike(button) {
        const heart = button.querySelector('[data-lucide="heart"]');

        // Scale animation
        gsap.timeline()
            .to(heart, { scale: 1.4, duration: 0.15, ease: 'power2.out' })
            .to(heart, { scale: 0.8, duration: 0.1 })
            .to(heart, { scale: 1, duration: 0.3, ease: 'elastic.out(1, 0.4)' });

        // Particle burst
        this.createParticles(button, ['❤️', '💖', '✨', '💕']);
    },

    /**
     * Create particle burst effect
     */
    createParticles(element, emojis) {
        const rect = element.getBoundingClientRect();
        const centerX = rect.left + rect.width / 2;
        const centerY = rect.top + rect.height / 2;

        for (let i = 0; i < 6; i++) {
            const particle = document.createElement('div');
            particle.textContent = emojis[Math.floor(Math.random() * emojis.length)];
            particle.style.cssText = `
                position: fixed;
                left: ${centerX}px;
                top: ${centerY}px;
                font-size: 16px;
                pointer-events: none;
                z-index: 1000;
            `;
            document.body.appendChild(particle);

            const angle = (Math.PI * 2 * i) / 6;
            const distance = 40 + Math.random() * 30;

            gsap.to(particle, {
                x: Math.cos(angle) * distance,
                y: Math.sin(angle) * distance - 20,
                opacity: 0,
                scale: 0.5,
                duration: 0.8,
                ease: 'power2.out',
                onComplete: () => particle.remove()
            });
        }
    },

    /**
     * Smooth counter animation
     */
    animateCounter(element, target) {
        const current = parseInt(element.textContent) || 0;
        gsap.to({ val: current }, {
            val: target,
            duration: 0.6,
            ease: 'power2.out',
            onUpdate: function () {
                element.textContent = Math.round(this.targets()[0].val);
            }
        });
    }
};

// Initialize on DOM load
document.addEventListener('DOMContentLoaded', () => {
    NexusAnimations.init();
});