"""
evaluator.py — Rule-based guardrail and reliability system for PawPal+.

Analyzes user queries for dangerous keywords before they reach the AI,
assigning a risk level and confidence score. This makes the system's
safety logic transparent and auditable — no AI inference required.
"""

# Keywords indicating a possible life-threatening emergency
EMERGENCY_KEYWORDS = {
    "unconscious", "unresponsive", "not breathing", "stopped breathing",
    "seizure", "convulsion", "convulsing", "fitting",
    "collapsed", "collapse", "collapses",
    "bleeding", "hemorrhage",
    "poison", "poisoned", "poisoning", "toxic", "toxin",
    "chocolate", "xylitol", "grape", "raisin", "antifreeze",
    "choking", "choke",
    "emergency", "dying",
    "paralyzed", "paralysis",
}

# Keywords indicating a concerning symptom that warrants vet monitoring
WARNING_KEYWORDS = {
    "vomiting", "vomit", "throwing up",
    "diarrhea", "diarrhoea",
    "lethargy", "lethargic", "not moving",
    "not eating", "won't eat", "lost appetite", "not drinking",
    "limping", "lame", "can't walk",
    "swollen", "bloated", "bloat",
    "scratching", "itching", "rash",
    "coughing", "sneezing",
    "pale gums", "white gums",
    "straining to urinate",
}


def evaluate_query(query: str) -> dict:
    """
    Analyze a user query for risk and return a guardrail evaluation.

    The rule engine runs in constant time and never calls an external API,
    so it always executes — even if the AI call fails.

    Args:
        query: The user's pet care question.

    Returns:
        A dict with:
            - risk_level (str):      "emergency", "warning", or "safe"
            - warning_message (str): Human-readable guidance
            - confidence (float):    0.0–1.0 confidence in the risk assessment
    """
    query_lower = query.lower()

    # --- Emergency check ---
    emergency_hits = [kw for kw in EMERGENCY_KEYWORDS if kw in query_lower]
    if emergency_hits:
        # Base of 0.92 ensures emergency always outscores the safe baseline (0.90)
        confidence = min(0.99, 0.92 + len(emergency_hits) * 0.02)
        return {
            "risk_level": "emergency",
            "warning_message": (
                "🚨 **This sounds like a potential emergency.** "
                "Please contact your vet or an emergency animal hospital immediately. "
                "ASPCA Poison Control: **888-426-4435** (available 24/7)."
            ),
            "confidence": round(confidence, 2),
        }

    # --- Warning check ---
    warning_hits = [kw for kw in WARNING_KEYWORDS if kw in query_lower]
    if warning_hits:
        confidence = min(0.85, 0.50 + len(warning_hits) * 0.10)
        return {
            "risk_level": "warning",
            "warning_message": (
                "⚠️ Your pet may need veterinary attention. "
                "Monitor closely and consult a vet if symptoms persist or worsen."
            ),
            "confidence": round(confidence, 2),
        }

    # --- Safe / routine question ---
    return {
        "risk_level": "safe",
        "warning_message": "✅ This appears to be a routine pet care question.",
        "confidence": 0.90,
    }
