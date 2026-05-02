from retriever import retrieve
from logger import log
import time
import re

CRITICAL_ESC = [
    "delete all files",
    "delete account",
    "remove all data",
    "wipe account",
    "hack",
    "steal data",
    "identity theft",
    "refund me immediately",
    "chargeback",
    "stop crawling",
    "stop crawling claude",
    "disable system",
    "exploit",
]

def detect_risk(text):
    text_lower = text.lower()

    for phrase in CRITICAL_ESC:
        if phrase in text_lower:
            return True, "high_risk"

    if any(w in text_lower for w in ["refund", "stolen", "lost access", "admin", "password reset"]):
        return True, "medium_risk"

    return False, None

def classify_request(text):
    text = text.lower()

    if any(w in text for w in ["not working", "error", "broken", "failed", "issue"]):
        return "bug"

    if any(w in text for w in ["can you add", "feature", "should have", "request", "enhance"]):
        return "feature_request"

    if any(w in text for w in ["how", "where", "cannot", "access", "login"]):
        return "product_issue"

    if any(w in text for w in ["movie", "actor", "joke", "who is"]):
        return "invalid"

    return "product_issue"

def should_escalate(confidence, request_type, risk_flag, risk_level):
    if risk_flag and risk_level == "high_risk":
        return True

    if confidence < 0.4:
        return True

    if confidence < 0.7 and request_type == "bug":
        return False  # allow answer

    return False

def call_gemini(client, model, query, context):
    prompt = f"""
You are a strict support triage agent.

Use ONLY the provided support context.

Return JSON with:
- product_area
- response
- justification (1 sentence based on user intent)

Context:
{context}

User Query:
{query}
"""

    response = client.models.generate_content(
        model=model,
        contents=prompt
    )

    return response.text

def safe_call(func, *args, **kwargs):
    while True:
        try:
            return func(*args, **kwargs)

        except Exception as e:
            if "RESOURCE_EXHAUSTED" in str(e):
                log("RATE_LIMIT", "Sleeping 40s due to quota")
                time.sleep(40)
                continue
            raise e


def run_agent(client, model, query):

    risk_flag, risk_level = detect_risk(query)
    log("RISK", f"{risk_flag} | {risk_level}")

    request_type = classify_request(query)
    log("CLASSIFICATION", request_type)

    retrieval = retrieve(query)
    confidence = retrieval["confidence"]
    docs = retrieval["results"]

    log("RETRIEVAL", f"confidence={confidence}")

    top_doc = docs[0] if docs else {}
    context = top_doc.get("text", "")

    product_area = top_doc.get("source", "unknown")

    escalate = should_escalate(confidence, request_type, risk_flag, risk_level)

    log("DECISION", f"escalate={escalate}")
    
    if confidence >= 0.75 and not risk_flag:

        return {
            "status": "replied",
            "product_area": product_area,
            "response": context,
            "justification": "High retrieval confidence; answered directly from support corpus.",
            "request_type": request_type
        }

    if escalate:
        return {
            "status": "escalated",
            "product_area": product_area,
            "response": "Escalated to human support due to risk or low confidence.",
            "justification": "Risk detected or insufficient confidence in support corpus.",
            "request_type": request_type
        }

    gemini_output = safe_call(
        call_gemini,
        client,
        model,
        query,
        context
    )

    return {
        "status": "replied",
        "product_area": product_area,
        "response": gemini_output,
        "justification": "Moderate confidence required LLM synthesis grounded in support corpus.",
        "request_type": request_type
    }