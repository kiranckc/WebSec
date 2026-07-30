/*
 * dashboard.js - Simulated SOC telemetry meters (CPU, memory, traffic graph canvas)
 */

document.addEventListener('DOMContentLoaded', () => {
    // 1. Interactive Clock Widget
    const clockEl = document.getElementById('liveClockWidget');
    if (clockEl) {
        const updateClock = () => {
            const now = new Date();
            const timeStr = now.toTimeString().split(' ')[0] + ' SEC_OPS_NET';
            clockEl.innerHTML = `<i class="bi bi-clock-history"></i> SYSTEM_TIME: ${timeStr}`;
        };
        updateClock();
        setInterval(updateClock, 1000);
    }

    // 2. Simulated CPU & Memory dials updating
    const cpuBar = document.getElementById('cpuBarInner');
    const cpuText = document.getElementById('cpuText');
    const memBar = document.getElementById('memBarInner');
    const memText = document.getElementById('memText');

    if (cpuBar && cpuText && memBar && memText) {
        const tickStats = () => {
            // CPU fluctuates between 20% and 85%
            const cpuVal = Math.floor(20 + Math.random() * 65);
            // Memory stable between 55% and 62%
            const memVal = Math.floor(55 + Math.random() * 7);

            cpuBar.style.width = cpuVal + '%';
            cpuText.textContent = cpuVal + '%';

            memBar.style.width = memVal + '%';
            memText.textContent = memVal + '%';
            
            // Randomly flash orange/red on stat spikes
            if (cpuVal > 75) {
                cpuBar.style.backgroundColor = 'var(--accent)';
            } else {
                cpuBar.style.backgroundColor = 'var(--secondary)';
            }
        };
        tickStats();
        setInterval(tickStats, 1500);
    }

    // 3. Live connection terminal logs streaming simulator
    const logContainer = document.getElementById('realtimeTerminalLog');
    if (logContainer) {
        const sampleLogs = [
            { tag: "ok", msg: "API session authenticated for agent #41" },
            { tag: "info", msg: "Scanning firewall endpoints on port 443" },
            { tag: "info", msg: "Database loop: executing parameterized health verification" },
            { tag: "warn", msg: "Repetitive failed verification packets from IP: 192.168.1.104" },
            { tag: "err", msg: "A05: SQLi attempt trapped and blocklisted (operator request)" },
            { tag: "ok", msg: "Sync complete: updates.cysecvultn.local signed signature accepted" },
            { tag: "info", msg: "Purging transient download records from directory store" },
            { tag: "ok", msg: "Balance transaction completed successfully (Audit logged)" }
        ];

        const addLiveLogLine = () => {
            const item = sampleLogs[Math.floor(Math.random() * sampleLogs.length)];
            const time = new Date().toTimeString().split(' ')[0];
            
            const line = document.createElement('span');
            line.className = 'log-line';
            line.innerHTML = `<span class="log-time">[${time}]</span> <span class="log-tag ${item.tag}">[${item.tag.toUpperCase()}]</span> ${item.msg}`;
            
            logContainer.appendChild(line);
            
            // Limit history
            if (logContainer.children.length > 25) {
                logContainer.removeChild(logContainer.firstChild);
            }
            
            logContainer.scrollTop = logContainer.scrollHeight;
            
            // Subtle typing audio click
            if (window.cyberAudio && Math.random() > 0.6) {
                window.cyberAudio.playType();
            }
        };
        
        // Populate initially
        for (let i = 0; i < 6; i++) {
            addLiveLogLine();
        }
        
        setInterval(addLiveLogLine, 2800 + Math.random() * 1500);
    }

    // 4. Canvas-based dynamic scanning chart (activity timeline graph)
    const chartCanvas = document.getElementById('activityChartCanvas');
    if (chartCanvas) {
        const ctx = chartCanvas.getContext('2d');
        const points = [45, 55, 38, 70, 85, 60, 48, 65, 80, 50, 42, 60, 75, 90, 55];
        
        const drawChart = () => {
            const w = chartCanvas.width = chartCanvas.parentElement.clientWidth;
            const h = chartCanvas.height = 120;
            
            ctx.clearRect(0, 0, w, h);
            
            // Create nice neon gradient fill
            const grad = ctx.createLinearGradient(0, 0, 0, h);
            grad.addColorStop(0, 'rgba(0, 255, 157, 0.25)');
            grad.addColorStop(1, 'rgba(0, 255, 157, 0)');
            
            ctx.fillStyle = grad;
            ctx.strokeStyle = '#00ff9d';
            ctx.lineWidth = 2;
            
            // Draw path lines
            ctx.beginPath();
            const stepX = w / (points.length - 1);
            
            points.forEach((val, idx) => {
                const x = idx * stepX;
                const y = h - (val / 100 * h * 0.8) - 10;
                
                if (idx === 0) {
                    ctx.moveTo(x, y);
                } else {
                    ctx.lineTo(x, y);
                }
            });
            
            // Line stroke
            ctx.stroke();
            
            // Close shape for filling gradient
            ctx.lineTo(w, h);
            ctx.lineTo(0, h);
            ctx.closePath();
            ctx.fill();
        };

        window.addEventListener('resize', drawChart);
        drawChart();
        
        // Fluctuating points dynamically
        setInterval(() => {
            points.shift();
            points.push(Math.floor(30 + Math.random() * 65));
            drawChart();
        }, 2000);
    }
});
