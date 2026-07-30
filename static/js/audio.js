/*
 * audio.js - Native Web Audio API Sound Synthesizer Engine (Cyberpunk operations sounds)
 */

class CyberAudioEngine {
    constructor() {
        this.ctx = null;
        this.muted = localStorage.getItem('cyber_muted') === 'true';
    }

    init() {
        if (!this.ctx) {
            // Initialize AudioContext on user interaction to comply with browser policies
            const AudioContextClass = window.AudioContext || window.webkitAudioContext;
            if (AudioContextClass) {
                this.ctx = new AudioContextClass();
            }
        }
    }

    isMuted() {
        return this.muted;
    }

    toggleMute() {
        this.muted = !this.muted;
        localStorage.setItem('cyber_muted', this.muted);
        return this.muted;
    }

    // Play mechanical keyboard keypress click
    playType() {
        if (this.muted) return;
        this.init();
        if (!this.ctx) return;

        // Trigger osc short high frequency click
        const osc = this.ctx.createOscillator();
        const gainNode = this.ctx.createGain();
        
        osc.connect(gainNode);
        gainNode.connect(this.ctx.destination);
        
        osc.type = 'triangle';
        osc.frequency.setValueAtTime(1200 + Math.random() * 400, this.ctx.currentTime);
        
        gainNode.gain.setValueAtTime(0.015, this.ctx.currentTime);
        gainNode.gain.exponentialRampToValueAtTime(0.0001, this.ctx.currentTime + 0.04);
        
        osc.start();
        osc.stop(this.ctx.currentTime + 0.05);
    }

    // Play terminal beep
    playBeep() {
        if (this.muted) return;
        this.init();
        if (!this.ctx) return;

        const osc = this.ctx.createOscillator();
        const gainNode = this.ctx.createGain();
        
        osc.connect(gainNode);
        gainNode.connect(this.ctx.destination);
        
        osc.type = 'sine';
        osc.frequency.setValueAtTime(880, this.ctx.currentTime);
        
        gainNode.gain.setValueAtTime(0.03, this.ctx.currentTime);
        gainNode.gain.exponentialRampToValueAtTime(0.0001, this.ctx.currentTime + 0.1);
        
        osc.start();
        osc.stop(this.ctx.currentTime + 0.12);
    }

    // Play access denied / error alert warning alarm
    playAlarm() {
        if (this.muted) return;
        this.init();
        if (!this.ctx) return;

        // Alternating sirens
        const now = this.ctx.currentTime;
        const osc1 = this.ctx.createOscillator();
        const osc2 = this.ctx.createOscillator();
        const gainNode = this.ctx.createGain();

        osc1.connect(gainNode);
        osc2.connect(gainNode);
        gainNode.connect(this.ctx.destination);

        osc1.type = 'sawtooth';
        osc2.type = 'sawtooth';

        // Sirens alternating frequencies
        osc1.frequency.setValueAtTime(580, now);
        osc1.frequency.linearRampToValueAtTime(980, now + 0.15);
        osc1.frequency.linearRampToValueAtTime(580, now + 0.3);
        osc1.frequency.linearRampToValueAtTime(980, now + 0.45);
        osc1.frequency.linearRampToValueAtTime(580, now + 0.6);

        osc2.frequency.setValueAtTime(380, now);
        osc2.frequency.linearRampToValueAtTime(780, now + 0.15);
        osc2.frequency.linearRampToValueAtTime(380, now + 0.3);
        osc2.frequency.linearRampToValueAtTime(780, now + 0.45);
        osc2.frequency.linearRampToValueAtTime(380, now + 0.6);

        gainNode.gain.setValueAtTime(0.04, now);
        gainNode.gain.exponentialRampToValueAtTime(0.0001, now + 0.65);

        osc1.start(now);
        osc1.stop(now + 0.7);
        osc2.start(now);
        osc2.stop(now + 0.7);
    }

    // Play retro futuristic cyber operations success chime
    playSuccess() {
        if (this.muted) return;
        this.init();
        if (!this.ctx) return;

        const now = this.ctx.currentTime;
        const gainNode = this.ctx.createGain();
        gainNode.connect(this.ctx.destination);
        gainNode.gain.setValueAtTime(0.04, now);
        gainNode.gain.exponentialRampToValueAtTime(0.0001, now + 0.45);

        // Simple musical arpeggio (C5 -> E5 -> G5 -> C6)
        const notes = [523.25, 659.25, 783.99, 1046.50];
        notes.forEach((freq, idx) => {
            const osc = this.ctx.createOscillator();
            osc.connect(gainNode);
            osc.type = 'sine';
            osc.frequency.setValueAtTime(freq, now + idx * 0.08);
            osc.start(now + idx * 0.08);
            osc.stop(now + 0.45);
        });
    }

    // Play security systems unlock sweep
    playUnlock() {
        if (this.muted) return;
        this.init();
        if (!this.ctx) return;

        const now = this.ctx.currentTime;
        const osc = this.ctx.createOscillator();
        const gainNode = this.ctx.createGain();

        osc.connect(gainNode);
        gainNode.connect(this.ctx.destination);

        osc.type = 'sine';
        osc.frequency.setValueAtTime(220, now);
        osc.frequency.exponentialRampToValueAtTime(1760, now + 0.6);

        gainNode.gain.setValueAtTime(0.001, now);
        gainNode.gain.linearRampToValueAtTime(0.05, now + 0.2);
        gainNode.gain.exponentialRampToValueAtTime(0.0001, now + 0.7);

        osc.start(now);
        osc.stop(now + 0.8);
    }
}

// Instantiate global audio helper
window.cyberAudio = new CyberAudioEngine();

// Hook interactive click elements after DOM content loaded
document.addEventListener('DOMContentLoaded', () => {
    // Attempt init audio context on body click
    document.body.addEventListener('click', () => {
        window.cyberAudio.init();
    }, { once: false });

    // Floating audio mute widget element creator
    const widget = document.createElement('div');
    widget.className = 'audio-toggle-widget';
    widget.id = 'audioToggleWidget';
    
    const updateWidgetLabel = () => {
        const isMuted = window.cyberAudio.isMuted();
        widget.innerHTML = isMuted 
            ? `<i class="bi bi-volume-mute-fill"></i> AUDIO: MUTED`
            : `<i class="bi bi-volume-up-fill"></i> AUDIO: ON`;
    };
    
    updateWidgetLabel();
    document.body.appendChild(widget);

    widget.addEventListener('click', (e) => {
        e.stopPropagation();
        window.cyberAudio.init();
        window.cyberAudio.toggleMute();
        updateWidgetLabel();
        if (!window.cyberAudio.isMuted()) {
            window.cyberAudio.playBeep();
        }
    });

    // Automatically bind key mechanical click to standard keyboard input forms
    const inputs = document.querySelectorAll('input, textarea');
    inputs.forEach(el => {
        el.addEventListener('keydown', () => {
            window.cyberAudio.playType();
        });
    });

    // Also bind to any hover effects on cards and buttons
    const hoverables = document.querySelectorAll('.cyber-btn, .cyber-card, .sidebar-item a');
    hoverables.forEach(el => {
        el.addEventListener('mouseenter', () => {
            window.cyberAudio.playType();
        });
    });
});
