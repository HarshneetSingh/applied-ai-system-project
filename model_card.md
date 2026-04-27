# Model Card — PawPal+ Intelligent AI Pet Care Assistant

## Project Identity

**Project name:** PawPal+ Intelligent AI Pet Care Assistant  
**Base project:** PawPal+ (Module 2) — priority-based pet care scheduler  
**Extended with:** RAG retrieval, OpenAI GPT-4.1-mini, rule-based guardrails, evaluation harness  
**Author:** Harshneet Singh  
**Course:** AI110 — Applied AI Engineering (CodePath)  

---

## Model Overview

| Property | Value |
|----------|-------|
| AI model used | OpenAI GPT-4.1-mini |
| Retrieval method | Keyword-based RAG over local `.txt` files |
| Guardrail method | Rule-based keyword evaluator (no API required) |
| Input | Natural-language pet care questions |
| Output | AI response + retrieved context + risk level + confidence score |

---

## How I Used AI During Development

I used Claude (Claude Sonnet 4.6) as my primary development assistant throughout this project. Specifically:

- **System design:** I described what I wanted to build and asked Claude to help me plan the file structure (`data/`, `src/`, `tests/`) before writing any code. This saved time by giving me a clear roadmap.
- **Code generation:** Claude wrote the initial versions of `retriever.py`, `evaluator.py`, and `ai_assistant.py`. I reviewed each file, adjusted keyword lists in the evaluator to match real emergency scenarios, and confirmed the RAG logic made sense.
- **Debugging:** When the test `test_emergency_confidence_not_lower_than_safe` failed (emergency confidence was 0.86, lower than the hardcoded safe baseline of 0.90), I described the failure to Claude and it identified the exact formula mismatch and fixed it.
- **Prompt engineering:** Claude helped me draft the system prompt for GPT-4.1-mini, specifically the rule that the AI must never claim to be a licensed veterinarian and must always lead with an urgent vet referral for emergencies.
- **Test writing:** Claude generated the initial 14 test cases in `test_ai.py`. I reviewed them and confirmed they matched the actual behavior of my evaluator and retriever.

---

## One Helpful AI Suggestion

**The guardrail-first architecture.**

When I described the system, I initially planned to ask the AI itself to assess whether a query was dangerous. Claude pushed back on this and suggested running a rule-based keyword evaluator *before* calling the AI — so that emergencies are flagged instantly with zero API latency and the safety logic is fully auditable without depending on LLM behavior.

This was the right call. The evaluator runs in milliseconds, never hallucinates, and its logic can be read and verified by anyone in 60 seconds. It also means the safety layer still works even if the OpenAI API is down or the key has no credits.

---

## One Flawed AI Suggestion

**The initial confidence formula for the evaluator.**

Claude's first version set the base confidence for emergency detections at `0.70 + 0.08 * num_hits`, capped at `0.95`. It also hardcoded `safe` queries at `0.90`. The problem: a query with only one or two emergency keywords (e.g., "My dog is unconscious and not breathing") scored `0.86` — *lower* than the safe baseline of `0.90`. This caused a test failure and also didn't make logical sense: an emergency should never be scored with lower confidence than a routine question.

The fix was simple (raise the emergency base to `0.92`), but Claude didn't catch this inconsistency when writing the original code. It required a failing test to surface the bug, which is exactly why automated tests matter.

---

## System Limitations

1. **Keyword-only retrieval misses semantic meaning.** A query like "my dog ingested something harmful" won't match the word "poison" or "toxic," so the retriever returns no context even though the intent is clearly an emergency. A semantic embedding search (e.g., sentence-transformers) would fix this.

2. **No conversation memory.** Every question is answered in isolation. If a user says "my dog ate chocolate" and then follows up with "how much did he eat?", the AI has no memory of the prior exchange.

3. **Knowledge base is small and static.** The three `.txt` files cover common scenarios but miss many species (ferrets, reptiles, fish), breed-specific needs, and medication interactions. A production system would need a much larger, regularly updated knowledge base.

4. **AI responses are not verified by a veterinarian.** The system provides general guidance only. No medical professional has reviewed the AI's outputs. Users must always be directed to consult a licensed vet for diagnosis or treatment.

5. **Guardrail coverage is incomplete.** The keyword lists are curated manually and will miss novel phrasings. A user writing "Max won't wake up" would not trigger the unconscious/unresponsive keywords.

---

## Potential Misuse and Safeguards

**Risk:** A user could over-rely on the AI response and delay seeking emergency veterinary care, believing the AI's guidance is sufficient.

**Safeguards built in:**
- The system prompt explicitly forbids the AI from claiming to be a veterinarian.
- The guardrail evaluator surfaces a bold emergency warning *before* the AI response is displayed, so users see the vet referral first.
- ASPCA Poison Control (888-426-4435) is included in every emergency warning message.
- The AI is instructed to lead with urgent vet referrals before any other advice when a situation sounds life-threatening.

**What I would add in a production version:** A hard-coded disclaimer banner above the AI tab, a "Call a vet now" button linking to a vet-finder service, and logging of all emergency-flagged queries for review.

---

## Testing Results Summary

**Offline tests (no API key required) — `tests/test_ai.py`**

| Test | Result |
|------|--------|
| Chocolate detected as emergency | ✅ Pass |
| Seizure detected as emergency | ✅ Pass |
| Xylitol detected as emergency | ✅ Pass |
| Vomiting detected as warning or emergency | ✅ Pass |
| Lethargy detected as warning | ✅ Pass |
| Routine exercise question returns safe | ✅ Pass |
| Routine feeding question returns safe | ✅ Pass |
| evaluate_query returns all 3 required keys | ✅ Pass |
| Confidence is float between 0.0–1.0 | ✅ Pass |
| Emergency confidence ≥ safe confidence | ✅ Pass |
| retrieve_context returns a string | ✅ Pass |
| Chocolate query retrieves relevant context | ✅ Pass |
| Seizure query retrieves relevant context | ✅ Pass |
| Empty query returns string without crashing | ✅ Pass |

**Total: 14/14 offline tests passing. 35/35 total tests (including original 21 scheduling tests).**

---

## Reflection

Building PawPal+ into a full AI system taught me that **the non-AI parts of an AI system matter most**. The guardrail evaluator — pure Python with no API — is arguably the most important safety component in the whole project. It runs before the AI, costs nothing, and is 100% predictable. That's a pattern I'll carry into future projects: use the LLM for language generation, but use deterministic logic for safety-critical decisions.

I also learned that automated tests are what surfaces AI-generated bugs. Claude wrote code that looked correct but had a subtle logical inconsistency in the confidence formula. Only the failing test caught it. This reinforces that AI-assisted development still requires a human writing tests and reviewing outputs — not just accepting the first generated code as correct.
