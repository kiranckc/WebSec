/*
 * main.js - Decrypt loaders, page transitions, and interactive text scramblers
 */

class TextScrambler {
    constructor(el) {
        this.el = el;
        this.chars = '!<>-_\\/[]{}—=+*^?#________';
        this.update = this.update.bind(this);
    }
    
    setText(newText) {
        const oldText = this.el.innerText;
        const length = Math.max(oldText.length, newText.length);
        const promise = new Promise((resolve) => this.resolve = resolve);
        this.queue = [];
        for (let i = 0; i < length; i++) {
            const start = Math.floor(Math.random() * 40);
            const end = start + Math.floor(Math.random() * 40);
            this.queue.push({
                from: oldText[i] || '',
                to: newText[i] || '',
                start,
                end,
                char: ''
            });
        }
        cancelAnimationFrame(this.frameRequest);
        this.frame = 0;
        this.update();
        return promise;
    }
    
    update() {
        let output = '';
        let complete = 0;
        for (let i = 0, n = this.queue.length; i < n; i++) {
            let { from, to, start, end, char } = this.queue[i];
            if (this.frame >= end) {
                complete++;
                output += to;
            } else if (this.frame >= start) {
                if (!char || Math.random() < 0.28) {
                    char = this.randomChar();
                    this.queue[i].char = char;
                }
                output += `<span class="text-cyber">${char}</span>`;
            } else {
                output += from;
            }
        }
        this.el.innerHTML = output;
        if (complete === this.queue.length) {
            this.resolve();
        } else {
            this.frameRequest = requestAnimationFrame(this.update);
            this.frame++;
        }
    }
    
    randomChar() {
        return this.chars[Math.floor(Math.random() * this.chars.length)];
    }
}

document.addEventListener('DOMContentLoaded', () => {
    // 1. Text Scramble Bindings on Headers/Titles
    const scrambleHeaders = document.querySelectorAll('.scramble-on-load');
    scrambleHeaders.forEach(el => {
        const originalText = el.innerText;
        const scrambler = new TextScrambler(el);
        scrambler.setText(originalText);
    });

    // 2. Cyber Loading Page Screen overlay transition
    const loader = document.getElementById('cyber-page-loader');
    if (loader) {
        // Run simulated loading percentage ticks
        const percentText = document.getElementById('loaderPercent');
        const fillBar = document.getElementById('loaderFill');
        const textLog = document.getElementById('loaderTextLog');
        
        const loaderLogs = [
            "Establishing Tunnel...",
            "Encrypting Cookies...",
            "Syncing Node Channels...",
            "Operator Logged: Access Granted"
        ];
        
        let pct = 0;
        let logIndex = 0;
        
        const tickLoader = () => {
            if (pct < 100) {
                pct += Math.floor(Math.random() * 15 + 5);
                if (pct > 100) pct = 100;
                
                percentText.textContent = pct + "%";
                fillBar.style.width = pct + "%";
                
                // Update log labels dynamically
                if (pct > 25 && logIndex === 0) {
                    textLog.textContent = loaderLogs[0];
                    logIndex++;
                } else if (pct > 50 && logIndex === 1) {
                    textLog.textContent = loaderLogs[1];
                    logIndex++;
                } else if (pct > 75 && logIndex === 2) {
                    textLog.textContent = loaderLogs[2];
                    logIndex++;
                }
                
                setTimeout(tickLoader, 80 + Math.random() * 100);
            } else {
                textLog.textContent = loaderLogs[3];
                // Play unlock sweep audio chime
                if (window.cyberAudio) {
                    window.cyberAudio.playSuccess();
                }
                
                // GSAP fadeout with offline fallback
                if (window.gsap) {
                    gsap.to(loader, {
                        duration: 0.6,
                        opacity: 0,
                        ease: 'power2.out',
                        onComplete: () => {
                            loader.style.display = 'none';
                        }
                    });
                } else {
                    loader.style.transition = 'opacity 0.6s ease';
                    loader.style.opacity = 0;
                    setTimeout(() => {
                        loader.style.display = 'none';
                    }, 600);
                }
            }
        };
        setTimeout(tickLoader, 200);
    }

    // 3. Konami Code Easter Egg
    const konamiCode = ['ArrowUp', 'ArrowUp', 'ArrowDown', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'ArrowLeft', 'ArrowRight', 'b', 'a'];
    let konamiIndex = 0;
    
    document.addEventListener('keydown', (e) => {
        if (e.key === konamiCode[konamiIndex]) {
            konamiIndex++;
            if (konamiIndex === konamiCode.length) {
                konamiIndex = 0;
                // Play unlock chime
                if (window.cyberAudio) {
                    window.cyberAudio.playSuccess();
                }
                
                // Inject neon pink styling overrides
                const styleOverride = document.createElement('style');
                styleOverride.innerHTML = `
                    :root {
                        --primary: #ff00ea !important;
                        --primary-glow: rgba(255, 0, 234, 0.4) !important;
                    }
                `;
                document.head.appendChild(styleOverride);
                
                // Flash alert notification banner
                const container = document.querySelector('.alert-container');
                if (container) {
                    const alert = document.createElement('div');
                    alert.className = 'alert alert-info alert-dismissible fade show custom-alert mt-3';
                    alert.style = 'background: rgba(12, 17, 23, 0.95); border-color: var(--primary); color: #fff;';
                    alert.innerHTML = '<div class="d-flex align-items-center"><i class="bi bi-gift-fill text-cyber me-2 fs-5"></i>' +
                                      '<div class="font-mono">[EASTER_EGG] OPERATOR OVERRIDE: NEON_PINK MATRIX ACTIVE</div></div>' +
                                      '<button type="button" class="btn-close btn-close-white" data-bs-dismiss="alert" aria-label="Close"></button>';
                    container.insertBefore(alert, container.firstChild);
                }
            }
        } else {
            konamiIndex = 0;
        }
    });

    // 4. Collapsible Sidebar Drawer
    const sidebar = document.querySelector('.cyber-sidebar');
    const toggleBtn = document.getElementById('sidebarToggleBtn');
    const toggleIcon = document.getElementById('sidebarToggleIcon');
    const mainContent = document.querySelector('.main-content');
    
    if (sidebar && toggleBtn && toggleIcon) {
        const toggleSidebar = (show) => {
            const isCurrentlyActive = sidebar.classList.contains('active');
            const shouldActive = show !== undefined ? show : !isCurrentlyActive;
            
            if (shouldActive) {
                sidebar.classList.add('active');
                toggleBtn.classList.add('active');
                toggleIcon.className = 'bi bi-chevron-double-left';
                if (window.cyberAudio) window.cyberAudio.playBeep();
            } else {
                sidebar.classList.remove('active');
                toggleBtn.classList.remove('active');
                toggleIcon.className = 'bi bi-chevron-double-right';
                if (window.cyberAudio) window.cyberAudio.playType();
            }
        };

        toggleBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            toggleSidebar();
        });

        // Close sidebar if operator clicks inside main content area to focus on operations
        if (mainContent) {
            mainContent.addEventListener('click', () => {
                if (sidebar.classList.contains('active')) {
                    toggleSidebar(false);
                }
            });
        }
    }
});
