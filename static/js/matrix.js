/*
 * matrix.js - HTML5 Canvas Falling Binary Code backdrop generator
 */

document.addEventListener('DOMContentLoaded', () => {
    const canvas = document.getElementById('matrix-canvas');
    if (!canvas) return;

    // Stop matrix binary rain after operator logs in (sidebar exists)
    const isOperatorLoggedIn = document.querySelector('.cyber-sidebar') !== null;
    if (isOperatorLoggedIn) {
        canvas.style.display = 'none';
        return;
    }

    const ctx = canvas.getContext('2d');
    let width = canvas.width = window.innerWidth;
    let height = canvas.height = window.innerHeight;

    // Use binary strings (0 and 1) for the matrix waterfall
    const alphabet = "01";
    const fontSize = 14;
    const columns = Math.floor(width / fontSize) + 1;

    // Array to track current drops positions
    const rainDrops = [];
    for (let x = 0; x < columns; x++) {
        // Random starting positions off-screen
        rainDrops[x] = Math.random() * -100;
    }

    const drawMatrix = () => {
        // Semi-transparent black fill to create tailing trail effect
        ctx.fillStyle = 'rgba(5, 8, 13, 0.08)';
        ctx.fillRect(0, 0, width, height);

        // Neon Green text style
        ctx.fillStyle = '#00ff9d';
        ctx.font = fontSize + 'px monospace';

        for (let i = 0; i < rainDrops.length; i++) {
            // Pick a random binary character
            const text = alphabet.charAt(Math.floor(Math.random() * alphabet.length));
            const x = i * fontSize;
            const y = rainDrops[i] * fontSize;

            // Give the leading character a white glow to feel alive
            if (Math.random() > 0.98) {
                ctx.fillStyle = '#ffffff';
            } else {
                ctx.fillStyle = '#00ff9d';
            }

            ctx.fillText(text, x, y);

            // Reset drop back to top after reaching end with random offset
            if (y > height && Math.random() > 0.975) {
                rainDrops[i] = 0;
            }
            rainDrops[i]++;
        }
    };

    // Draw loop interval
    let intervalId = setInterval(drawMatrix, 40);

    // Responsive resize handler
    window.addEventListener('resize', () => {
        clearInterval(intervalId);
        width = canvas.width = window.innerWidth;
        height = canvas.height = window.innerHeight;
        
        const newCols = Math.floor(width / fontSize) + 1;
        rainDrops.length = 0;
        for (let x = 0; x < newCols; x++) {
            rainDrops[x] = Math.random() * -100;
        }
        intervalId = setInterval(drawMatrix, 40);
    });
});
