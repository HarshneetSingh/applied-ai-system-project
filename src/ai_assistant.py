"""
ai_assistant.py — AI-powered pet care assistant for PawPal+.

Uses Groq API (free, no credit card) with locally retrieved context (RAG).
If GROQ_API_KEY is not set, falls back to a smart rule-based response so
the app always runs and demos correctly even without an API key.
"""

import os
from src.retriever import retrieve_context
from src.evaluator import evaluate_query

SYSTEM_PROMPT = """You are PawPal+, a friendly and knowledgeable AI pet care assistant.

Guidelines you must always follow:
- You are NOT a licensed veterinarian and must never claim to be one.
- For emergencies or serious symptoms, ALWAYS urge the user to contact a real vet immediately.
- When retrieved context is weak or absent, state your uncertainty clearly.
- Keep responses concise (3-5 sentences), warm, and actionable.
- If the situation sounds life-threatening, lead with an urgent vet referral first."""


# ---------------------------------------------------------------------------
# Groq API response (free tier — no credit card required)
# ---------------------------------------------------------------------------

def _groq_response(prompt: str) -> str:
    """Call Groq's free LLM API using the llama-3.3-70b model."""
    from groq import Groq
    client = Groq(api_key=os.environ["GROQ_API_KEY"])
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=400,
        temperature=0.3,
    )
    return response.choices[0].message.content.strip()


# ---------------------------------------------------------------------------
# Offline fallback — no API key required
# ---------------------------------------------------------------------------

def _fallback_response(query: str, context: str, risk_level: str) -> str:
    """
    Generate a meaningful rule-based response when no API key is available.

    Combines the risk level and retrieved context snippets to produce
    helpful, structured guidance without any external API call.
    """
    if risk_level == "emergency":
        opening = (
            "🚨 **This sounds like a veterinary emergency.** "
            "Please contact your vet or an emergency animal hospital immediately. "
            "ASPCA Poison Control: **888-426-4435** (24/7).\n\n"
        )
    elif risk_level == "warning":
        opening = (
            "Your pet may need veterinary attention soon. "
            "Keep them calm, ensure access to fresh water, and watch for worsening symptoms. "
            "Contact your vet if the situation does not improve within a few hours.\n\n"
        )
    else:
        opening = "Here is some helpful pet care guidance based on your question:\n\n"

    # Pull the most relevant sentence from the top retrieved context chunk
    context_summary = ""
    if context:
        first_chunk = context.split("\n\n")[0]
        # Strip the label prefix (e.g., "CHOCOLATE: ...")
        content = first_chunk.split(":", 1)[-1].strip() if ":" in first_chunk else first_chunk.strip()
        # Take up to the first 2 sentences
        sentences = [s.strip() for s in content.replace("  ", " ").split(".") if s.strip()]
        snippet = ". ".join(sentences[:2])
        if snippet and not snippet.endswith("."):
            snippet += "."
        context_summary = snippet + "\n\n"

    footer = (
        "_This is a rule-based response (no API key detected). "
        "Set GROQ_API_KEY for full AI-powered answers._"
    )

    return opening + context_summary + footer


# ---------------------------------------------------------------------------
# Public function used by app.py
# ---------------------------------------------------------------------------

def generate_pet_response(query: str) -> str:
    """
    Generate a pet care response using RAG + LLM (or offline fallback).

    Checks for GROQ_API_KEY in the environment:
      - If found  → calls Groq's Llama 3.3 70B model (free tier)
      - If missing → returns a smart rule-based response using retrieved context

    Args:
        query: The user's pet-care question.

    Returns:
        Response string — either AI-generated or rule-based.
    """
    context = retrieve_context(query)
    eval_result = evaluate_query(query)
    risk_level = eval_result["risk_level"]

    # Build the prompt (used by Groq path; context also used by fallback)
    if context:
        prompt = (
            f"{SYSTEM_PROMPT}\n\n"
            f"Pet care question: {query}\n\n"
            f"Relevant background information from our knowledge base:\n{context}\n\n"
            "Please provide helpful, concise guidance based on this information."
        )
    else:
        prompt = (
            f"{SYSTEM_PROMPT}\n\n"
            f"Pet care question: {query}\n\n"
            "No specific reference information was found. "
            "Answer based on general pet care knowledge and note any uncertainty."
        )

    if os.environ.get("GROQ_API_KEY"):
        try:
            return _groq_response(prompt)
        except ImportError:
            pass  # groq package not installed — fall through to offline mode

    return _fallback_response(query, context, risk_level)
