import os
import requests
import joblib
from urllib.parse import urlparse
from .ml_logic.features import extract_features

# Define absolute paths for the machine learning models
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, 'ml_logic', 'xss_model.pkl')
VECTORIZER_PATH = os.path.join(BASE_DIR, 'ml_logic', 'vectorizer.pkl')

# Module-level caching to prevent reloading models on every scan (saves memory/CPU)
model = None
vectorizer = None

def load_models():
    """Loads ML artifacts lazily into memory."""
    global model, vectorizer
    if model is None or vectorizer is None:
        if os.path.exists(MODEL_PATH) and os.path.exists(VECTORIZER_PATH):
            model = joblib.load(MODEL_PATH)
            vectorizer = joblib.load(VECTORIZER_PATH)
        else:
            raise FileNotFoundError("ML models not found. Please run train_xss.py first.")

def scan_xss(target_url: str) -> dict:
    """
    Injects a test probe into the target URL to check for XSS reflection.
    If reflected, utilizes the Logistic Regression model to evaluate risk score.
    """
    load_models()
    
    probe = "<script>alert('WVSS_TEST')</script>"
    
    # Append probe to URL query parameters
    parsed_url = urlparse(target_url)
    separator = "&" if parsed_url.query else "?"
    injected_url = f"{target_url}{separator}q={probe}"
    
    result = {
        "target_url": target_url,
        "vulnerability_type": "Cross-Site Scripting (XSS)",
        "status": "Safe",
        "risk_score": 0.0,
        "details": "No reflection found."
    }

    try:
        response = requests.get(injected_url, timeout=10)
        
        if probe in response.text:
            features = extract_features(probe)
            scaled_features = vectorizer.transform(features)
            risk_prob = model.predict_proba(scaled_features)[0][1]
            
            result["status"] = "Vulnerable"
            result["risk_score"] = round(risk_prob * 100, 2)
            result["details"] = f"Probe reflected. ML Risk Score: {result['risk_score']}%"
    except requests.exceptions.RequestException as e:
        result["status"] = "Error"
        result["details"] = f"Request failed: {str(e)}"
        
    return result