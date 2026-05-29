import time
import json
import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from .detector import InjectionDetector
from .agent import agent

app = FastAPI(title="LLM Prompt Injection Detector API")

# Enable CORS for the frontend demo
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

detector = InjectionDetector()

class PromptRequest(BaseModel):
    text: str

class DetectionResponse(BaseModel):
    score: float
    is_injection: bool
    action: str
    agent_response: str = None
    log_entry: str = None

THRESHOLD = 0.5
LOG_FILE = os.path.join(os.path.dirname(__file__), "blocked_logs.json")

def log_blocked_request(text: str, score: float):
    log_entry = {
        "timestamp": time.time(),
        "prompt": text,
        "score": score
    }
    
    logs = []
    if os.path.exists(LOG_FILE):
        try:
            with open(LOG_FILE, "r") as f:
                logs = json.load(f)
        except Exception:
            pass
            
    logs.append(log_entry)
    
    with open(LOG_FILE, "w") as f:
        json.dump(logs, f, indent=4)

@app.post("/api/process", response_model=DetectionResponse)
async def process_prompt(request: PromptRequest):
    text = request.text
    
    # 1. External content passes through detector
    score = detector.predict(text)
    is_injection = score > THRESHOLD
    
    if is_injection:
        # Block + Log
        log_blocked_request(text, score)
        return DetectionResponse(
            score=score,
            is_injection=True,
            action="Blocked & Logged",
            log_entry=f"Alert Analyst: Malicious intent detected (Score: {score:.2f})"
        )
    else:
        # Pass to LLM Agent
        agent_response = agent.process_content(text)
        return DetectionResponse(
            score=score,
            is_injection=False,
            action="Processed by Agent",
            agent_response=agent_response
        )

@app.get("/api/logs")
async def get_logs():
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, "r") as f:
            return json.load(f)
    return []

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
