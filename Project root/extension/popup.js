// 1. Logic for the CLEAN button
document.getElementById('fixBtn').addEventListener('click', async () => {
    const text = document.getElementById('userInput').value;
    const outputElement = document.getElementById('output');
    
    outputElement.innerText = "Processing...";

    try {
        const response = await fetch('http://127.0.0.1:8000/clean', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text: text })
        });

        const data = await response.json();
        
        if (data.status === "success") {
            outputElement.innerText = data.cleaned;
        } else {
            outputElement.innerText = "Error: " + data.detail;
        }
    } catch (error) {
        outputElement.innerText = "Could not connect to server. Ensure main.py is running.";
        console.error("Connection Error:", error);
    }
});

// 2. Logic for the COPY button
document.getElementById('copyBtn').addEventListener('click', () => {
    const outputText = document.getElementById('output').innerText;
    
    if (outputText && outputText !== "Cleaned text will appear here..." && outputText !== "Processing...") {
        navigator.clipboard.writeText(outputText).then(() => {
            const copyBtn = document.getElementById('copyBtn');
            const originalText = copyBtn.innerText;
            copyBtn.innerText = "Copied!";
            setTimeout(() => { copyBtn.innerText = originalText; }, 1500);
        }).catch(err => {
            // Fallback for older browser security
            const el = document.createElement('textarea');
            el.value = outputText;
            document.body.appendChild(el);
            el.select();
            document.execCommand('copy');
            document.body.removeChild(el);
            document.getElementById('copyBtn').innerText = "Copied!";
        });
    }
});