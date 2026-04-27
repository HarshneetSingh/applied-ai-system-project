# PawPal+ Intelligent AI Pet Care Assistant

> **Module 4 Final Project** — Extended from the Module 2 PawPal+ scheduling system.

## Original Project Overview

**Base project:** PawPal+ (Module 2)

PawPal+ was originally a Streamlit-based pet care scheduling system. It allowed owners to register pets, add care tasks (walks, feeding, medication, grooming, enrichment), and generate a daily plan using priority-based scheduling. The system supported recurring tasks, conflict detection, task filtering, and plain-English plan explanations — all backed by a clean Python dataclass model and a full pytest suite.

---

## New AI Features

This version extends PawPal+ with an **AI-powered pet care assistant** built on three components:

| Component | What it does |
|-----------|-------------|
| **RAG Retriever** (`src/retriever.py`) | Keyword-searches local `.txt` knowledge files to retrieve relevant pet safety facts before calling the AI |
| **AI Assistant** (`src/ai_assistant.py`) | Uses OpenAI GPT-4.1-mini with the retrieved context to generate grounded, concise pet care guidance |
| **Guardrail Evaluator** (`src/evaluator.py`) | Rule-based engine that detects emergency/warning keywords and returns a risk level + confidence score — with zero API calls |

All original scheduling features (Tasks, Daily Plan, Filter & History tabs) are fully preserved.

---

## RAG System

The retriever reads three curated knowledge files:

- `data/toxic_foods.txt` — chocolate, xylitol, grapes, onions, and more
- `data/pet_symptoms.txt` — vomiting, lethargy, limping, exercise needs
- `data/emergency_signs.txt` — when to call a vet immediately

Each file is split into paragraphs. At query time, paragraphs are scored by keyword overlap with the user's question and the top 3 are passed to the AI as grounding context. **No LangChain, no vector database** — pure Python keyword matching.

---

## Reliability / Guardrails

The `evaluate_query()` function runs **before** any AI call. It:

1. Scans for ~20 emergency keywords (chocolate, seizure, unconscious, xylitol, …)
2. Scans for ~15 warning keywords (vomiting, lethargy, limping, bloated, …)
3. Returns `risk_level`, `warning_message`, and a `confidence` score (0.0–1.0)

The evaluator is rule-based and fully offline — no LLM required — making it fast, predictable, and auditable.

### Example evaluator behavior

| Query | Risk Level | Confidence |
|-------|-----------|------------|
| "My dog ate chocolate" | 🚨 emergency | 0.78 |
| "My cat is vomiting repeatedly" | ⚠️ warning | 0.60 |
| "How much exercise does a husky need?" | ✅ safe | 0.90 |

---

## Architecture Overview

```mermaid
flowchart TD
    A[👤 User] -->|types pet care question| B[🖥️ Streamlit UI\nAI Assistant Tab]
    B -->|query string| C[🔍 Retriever\nsrc/retriever.py]
    B -->|query string| D[🛡️ Guardrail Evaluator\nsrc/evaluator.py]
    C -->|reads .txt files| E[(📚 Knowledge Base\ndata/)]
    E --> C
    C -->|top 3 relevant paragraphs| F[🤖 AI Assistant\nsrc/ai_assistant.py]
    D -->|risk level + warning| B
    B -->|query + context| F
    F -->|prompt| G[☁️ OpenAI GPT-4.1-mini]
    G -->|AI response| F
    F -->|formatted response| B
    B -->|response + context + risk badge| A
```

See [`assets/architecture.md`](assets/architecture.md) for a full component breakdown and design decisions.

---

## Installation

```bash
# 1. Clone the repo
git clone <your-repo-url>
cd ai110-module2show-pawpal-starter

# 2. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt
```

---

## Environment Variable Setup

The AI Assistant tab requires an OpenAI API key:

```bash
export OPENAI_API_KEY="sk-..."       # macOS/Linux
set OPENAI_API_KEY=sk-...            # Windows CMD
$env:OPENAI_API_KEY="sk-..."         # Windows PowerShell
```

> The scheduling tabs (Tasks, Daily Plan, Filter) work without any API key.

---

## Running the App

```bash
streamlit run app.py
```

Open [http://localhost:8501](http://localhost:8501) in your browser. Navigate to the **🐶 AI Assistant** tab to use the new features.

---

## Demo Video

Watch the end-to-end demo: [Loom Video](https://www.loom.com/share/9c46460d5589466ea6372a97ff02e44b)

---

## Sample Inputs and Outputs

### Example 1 — Emergency
**Input:** `My dog ate chocolate`

**Guardrail:** 🚨 Emergency — "Please contact your vet or an emergency animal hospital immediately. ASPCA Poison Control: 888-426-4435."

**AI Response:** "This is a veterinary emergency. Chocolate contains theobromine, which is toxic to dogs. The severity depends on the type of chocolate and your dog's size — dark chocolate is especially dangerous. Please call your vet or ASPCA Poison Control (888-426-4435) right away. Do not wait for symptoms to appear."

---

### Example 2 — Warning
**Input:** `My cat is vomiting repeatedly`

**Guardrail:** ⚠️ Warning — "Your pet may need veterinary attention. Monitor closely and consult a vet if symptoms persist or worsen."

**AI Response:** "Repeated vomiting in cats can have many causes — hairballs, dietary issues, infections, or something more serious. Withhold food for 2–4 hours and ensure access to water. If vomiting continues beyond 24 hours, contains blood, or your cat seems lethargic, please see a vet promptly."

---

### Example 3 — Safe
**Input:** `How much exercise does a husky need?`

**Guardrail:** ✅ Safe — "This appears to be a routine pet care question."

**AI Response:** "Huskies are a high-energy working breed and typically need 1–2 hours of vigorous exercise per day. This should include a mix of running, brisk walks, and off-leash play if safely possible. Under-exercised Huskies often develop destructive behavior, so consistent daily activity is important."

---

## Testing

### Run all tests (original + new)

```bash
python -m pytest tests/ -v
```

### Run only the AI component tests (offline, no API key needed)

```bash
python -m pytest tests/test_ai.py -v
```

### What the new tests cover

- Chocolate/xylitol/seizure detected as emergencies
- Vomiting/lethargy detected as warnings
- Routine questions classified as safe
- `evaluate_query` always returns all three required keys
- `confidence` is always a float between 0.0 and 1.0
- Emergency confidence ≥ safe confidence
- `retrieve_context` returns a string for any input
- `retrieve_context` finds chocolate-related content for a chocolate query
- `retrieve_context` handles empty queries without raising

**Test results summary:** 13 new tests + 21 original tests = 34 total. All pass offline (no API key required for the evaluator/retriever tests).

---

## Reflection / Future Improvements

**What worked well:** The rule-based guardrail proved highly effective for emergency detection — it's faster and more predictable than asking the AI to self-assess risk. Separating the evaluator from the AI assistant made the safety layer easy to test and audit independently.

**Limitations:** Keyword matching in the retriever can miss semantically related queries (e.g., "my dog is poisoned" matches but "ingested something harmful" does not). A semantic embedding search would improve recall significantly.

**Future improvements:**
- Add semantic search (e.g., sentence-transformers) to the retriever for better recall
- Expand the knowledge base with breed-specific care guides
- Add conversation memory so follow-up questions have context
- Include a confidence threshold that triggers a vet-referral disclaimer automatically

---

## Project Structure

```
├── app.py                  # Streamlit UI (all 4 tabs)
├── pawpal_system.py        # Original scheduling logic (unchanged)
├── main.py                 # CLI demo script
├── requirements.txt        # Dependencies
├── data/
│   ├── toxic_foods.txt     # Toxic food knowledge base
│   ├── pet_symptoms.txt    # Symptom + exercise knowledge base
│   └── emergency_signs.txt # Emergency signs knowledge base
├── src/
│   ├── retriever.py        # RAG keyword retriever
│   ├── ai_assistant.py     # OpenAI GPT-4.1-mini integration
│   └── evaluator.py        # Rule-based guardrail evaluator
├── tests/
│   ├── test_pawpal.py      # Original 21 scheduling tests
│   └── test_ai.py          # 13 new AI component tests
└── assets/
    ├── architecture.md     # System diagram + design decisions
    └── Demo.png            # Original UI screenshot
```
