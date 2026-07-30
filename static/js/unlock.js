/*
 * unlock.js - Secure Access Terminal gate validator & boot sequence simulator
 */

document.addEventListener('DOMContentLoaded', () => {
    const terminalBody = document.getElementById('boot-terminal-body');
    const accessInput = document.getElementById('accessKeyInput');
    
    if (!terminalBody || !accessInput) return;

    // Focus input on console click
    document.querySelector('.terminal-box').addEventListener('click', () => {
        accessInput.focus();
    });

    const logs = [
        "INITIALIZING SECURE LINK SUB-ROUTINES...",
        "STATUS CHECK: HOST LOOPBACK ACTIVE ON [127.0.0.1]",
        "ALLOCATING CHANNELS FOR SECURE ENVELOPE PIPES...",
        "ESTABLISHING DECRYPT BUFFERS: SHA-256 SYSTEM HASH: OK",
        "INSPECTING INSTALLED LOG INTERFACES... ACTIVE",
        "LOG LOADED: DECRYPT KEY LOADED: CYBER-OPS-2026",
        "SYSTEM IS LOCKED. ENTRY ACCESS CREDENTIAL REQUIRED.",
        "WARNING: ALL PORT ACTIVITY INTRUSIONS LOGGED BY SECURITY CORE.",
        "PROMPT: ENTER ACCESS KEY TO DECRYPT OPERATOR GATE..."
    ];

    let currentLogIndex = 0;

    const printNextLog = () => {
        if (currentLogIndex < logs.length) {
            const line = document.createElement('span');
            line.className = 'boot-log-line';
            
            // Add styling class depending on log content
            if (logs[currentLogIndex].includes("WARNING")) {
                line.classList.add('warning');
            } else if (logs[currentLogIndex].includes("DECRYPT KEY") || logs[currentLogIndex].includes("OK")) {
                line.classList.add('success');
            } else if (logs[currentLogIndex].includes("LOCKED")) {
                line.classList.add('danger');
            }

            line.textContent = "SYS_BOOT >> " + logs[currentLogIndex];
            terminalBody.insertBefore(line, document.getElementById('inputRowLine'));
            terminalBody.scrollTop = terminalBody.scrollHeight;
            
            // Play typing tick sound
            if (window.cyberAudio) {
                window.cyberAudio.playType();
            }

            currentLogIndex++;
            setTimeout(printNextLog, 250 + Math.random() * 200);
        } else {
            // Enable key input field
            accessInput.removeAttribute('disabled');
            accessInput.focus();
        }
    };

    // Trigger boot prints after brief delay
    setTimeout(printNextLog, 600);

    // Form submit / input validation check
    accessInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
            const key = accessInput.value.trim();
            accessInput.value = '';
            
            if (!key) return;

            const echoLine = document.createElement('span');
            echoLine.className = 'boot-log-line';
            echoLine.textContent = `OPERATOR@TERMINAL >> ${'*'.repeat(key.length)}`;
            terminalBody.insertBefore(echoLine, document.getElementById('inputRowLine'));

            // Play key chime
            if (window.cyberAudio) {
                window.cyberAudio.playBeep();
            }

            const feedbackLine = document.createElement('span');
            feedbackLine.className = 'boot-log-line';
            
            // Validate key against static secrets
            if (key === 'CYBER-OPS-2026' || key.toLowerCase() === 'access' || key.toLowerCase() === 'antigravity') {
                feedbackLine.className += ' success';
                feedbackLine.textContent = "SYS_BOOT >> [ACCESS GRANTED] VALID KEY CODE REGISTERED. UNLOCKING CHANNEL...";
                terminalBody.insertBefore(feedbackLine, document.getElementById('inputRowLine'));
                
                accessInput.setAttribute('disabled', 'true');

                // Play unlock audio chime
                if (window.cyberAudio) {
                    window.cyberAudio.playUnlock();
                }

                // Animate lock overlay fadeout and save session flag, then redirect to login page
                sessionStorage.setItem('ops_gate_unlocked', 'true');
                
                setTimeout(() => {
                    if (window.gsap) {
                        gsap.to('.terminal-box', {
                            duration: 0.8,
                            scale: 0.8,
                            opacity: 0,
                            rotateX: 45,
                            ease: 'back.in',
                            onComplete: () => {
                                window.location.href = '/login';
                            }
                        });
                    } else {
                        window.location.href = '/login';
                    }
                }, 1000);
            } else {
                feedbackLine.className += ' danger';
                feedbackLine.textContent = "SYS_BOOT >> [ACCESS DENIED] INVALID DECRYPT KEY CODE. INTRUSION ALERT DISPATCHED.";
                terminalBody.insertBefore(feedbackLine, document.getElementById('inputRowLine'));
                
                // Play warning alarm sound
                if (window.cyberAudio) {
                    window.cyberAudio.playAlarm();
                }

                // Shake screen wrapper
                const box = document.querySelector('.terminal-box');
                box.classList.add('screen-shake');
                
                // Flash body background red
                const flash = document.createElement('div');
                flash.className = 'screen-red-flash';
                document.body.appendChild(flash);
                
                setTimeout(() => {
                    box.classList.remove('screen-shake');
                    flash.remove();
                }, 500);
            }
            terminalBody.scrollTop = terminalBody.scrollHeight;
        }
    });
});
