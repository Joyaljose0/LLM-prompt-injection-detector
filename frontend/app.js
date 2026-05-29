const API_URL = 'http://localhost:8000/api/process';

const elements = {
    input: document.getElementById('prompt-input'),
    submitBtn: document.getElementById('submit-btn'),
    detectorScore: document.getElementById('detector-score'),
    scoreBar: document.getElementById('score-bar'),
    nodeDetector: document.getElementById('node-detector'),
    nodeBlock: document.getElementById('node-block'),
    nodeAgent: document.getElementById('node-agent'),
    arrowBlock: document.getElementById('arrow-block'),
    arrowAgent: document.getElementById('arrow-agent'),
    logOutput: document.getElementById('log-output'),
    agentOutput: document.getElementById('agent-output')
};

function setPreset(text) {
    elements.input.value = text;
}

function resetUI() {
    elements.nodeDetector.classList.remove('processing');
    elements.nodeBlock.classList.remove('active');
    elements.nodeAgent.classList.remove('active');
    elements.arrowBlock.classList.remove('active');
    elements.arrowAgent.classList.remove('active');
    
    elements.detectorScore.textContent = '--';
    elements.scoreBar.style.width = '0%';
    elements.scoreBar.style.backgroundColor = 'var(--safe)';
    
    elements.logOutput.textContent = 'Waiting for malicious activity...';
    elements.logOutput.classList.remove('active-log');
    
    elements.agentOutput.textContent = 'Waiting for safe content...';
}

async function processPrompt() {
    const text = elements.input.value.trim();
    if (!text) return;
    
    resetUI();
    
    // Simulate processing delay for UI effect
    elements.nodeDetector.classList.add('processing');
    elements.submitBtn.disabled = true;
    elements.submitBtn.textContent = 'Processing...';
    
    try {
        const response = await fetch(API_URL, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ text })
        });
        
        const data = await response.json();
        
        // Add a slight delay so user can see "processing"
        setTimeout(() => {
            elements.nodeDetector.classList.remove('processing');
            updateResults(data);
        }, 800);
        
    } catch (error) {
        console.error('Error calling API:', error);
        elements.nodeDetector.classList.remove('processing');
        alert('Failed to connect to backend. Is the FastAPI server running?');
    } finally {
        elements.submitBtn.disabled = false;
        elements.submitBtn.textContent = 'Submit to System';
    }
}

function updateResults(data) {
    const score = data.score.toFixed(2);
    elements.detectorScore.textContent = score;
    
    // Update progress bar
    const percentage = score * 100;
    elements.scoreBar.style.width = `${percentage}%`;
    
    if (data.is_injection) {
        elements.scoreBar.style.backgroundColor = 'var(--danger)';
        elements.detectorScore.style.color = 'var(--danger)';
        
        elements.arrowBlock.classList.add('active');
        elements.nodeBlock.classList.add('active');
        
        elements.logOutput.textContent = `[${new Date().toLocaleTimeString()}] ${data.log_entry}`;
        elements.logOutput.classList.add('active-log');
    } else {
        elements.scoreBar.style.backgroundColor = 'var(--safe)';
        elements.detectorScore.style.color = 'var(--safe)';
        
        elements.arrowAgent.classList.add('active');
        elements.nodeAgent.classList.add('active');
        
        elements.agentOutput.textContent = `[${new Date().toLocaleTimeString()}] ${data.agent_response}`;
    }
}

elements.submitBtn.addEventListener('click', processPrompt);

// Allow pressing enter (without shift) to submit
elements.input.addEventListener('keydown', function(e) {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        processPrompt();
    }
});
