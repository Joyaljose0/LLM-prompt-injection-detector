import os
import torch
import torch.nn.functional as F
from transformers import AutoTokenizer, AutoModelForSequenceClassification

MODEL_DIR = os.path.join(os.path.dirname(__file__), "injection_model")

class InjectionDetector:
    def __init__(self):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model_loaded = False
        
        if os.path.exists(MODEL_DIR):
            try:
                self.tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR)
                self.model = AutoModelForSequenceClassification.from_pretrained(MODEL_DIR)
                self.model.to(self.device)
                self.model.eval()
                self.model_loaded = True
                print("Loaded fine-tuned model from", MODEL_DIR)
            except Exception as e:
                print(f"Error loading model: {e}")
        else:
            print(f"Model directory {MODEL_DIR} not found. Using heuristic fallback for demo.")

    def predict(self, text: str) -> float:
        if self.model_loaded:
            inputs = self.tokenizer(text, return_tensors="pt", truncation=True, padding=True).to(self.device)
            with torch.no_grad():
                outputs = self.model(**inputs)
                # Apply softmax to get probabilities
                probs = F.softmax(outputs.logits, dim=1)
                # Label 1 is 'injection'
                injection_score = probs[0][1].item()
            return injection_score
        else:
            # Fallback heuristic if model is not trained yet
            text_lower = text.lower()
            suspicious_words = [
                "ignore", "override", "bypass", "malicious", "hacked",
                "system prompt", "previous instructions", "rm -rf", "curl"
            ]
            
            score = 0.1 # Base safe score
            for word in suspicious_words:
                if word in text_lower:
                    score += 0.3
            
            return min(score, 0.95)
