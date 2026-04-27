# PawPal+ Intelligent AI System — Architecture

## System Architecture Diagram

```mermaid
flowchart TD
    A[👤 User] -->|types pet care question| B[🖥️ Streamlit UI\nAI Assistant Tab]
    B -->|query string| C[🔍 Retriever\nsrc/retriever.py]
    B -->|query string| D[🛡️ Guardrail Evaluator\nsrc/evaluator.py]
    C -->|keyword search over .txt files| E[(📚 Knowledge Base\ndata/)]
    E --> C
    C -->|top 3 relevant paragraphs| F[🤖 AI Assistant\nsrc/ai_assistant.py]
    D -->|risk_level + warning_message + confidence| B
    B -->|query + retrieved context| F
    F -->|prompt with context| G[☁️ OpenAI\nGPT-4.1-mini]
    G -->|AI response text| F
    F -->|formatted response| B
    B -->|AI response + context + risk level| A
```

## Data Flow (Step by Step)

1. **User** types a pet-care question in the Streamlit **AI Assistant** tab and clicks "Get AI Advice."

2. **Guardrail Evaluator** (`src/evaluator.py`) scans the query for dangerous keywords — runs *synchronously before* the AI call so emergencies are flagged instantly without waiting for the API.

3. **Retriever** (`src/retriever.py`) reads all `.txt` files in `data/`, scores each paragraph by keyword overlap with the query, and returns the top 3 most relevant snippets.

4. **AI Assistant** (`src/ai_assistant.py`) builds a prompt combining the retrieved context + the user's question, then calls GPT-4.1-mini via the OpenAI API.

5. **Streamlit UI** displays four outputs side-by-side:
   - AI response text
   - Retrieved context (expandable)
   - Risk level badge (emergency / warning / safe)
   - Warning message + confidence score

## Component Summary

| Component | File | Purpose |
|-----------|------|---------|
| Streamlit UI | `app.py` | All user-facing input/output |
| Retriever | `src/retriever.py` | Keyword RAG over local `.txt` files |
| AI Assistant | `src/ai_assistant.py` | OpenAI GPT-4.1-mini response generation |
| Guardrail Evaluator | `src/evaluator.py` | Rule-based risk detection (no API required) |
| Knowledge Base | `data/*.txt` | Curated pet safety + care facts |
| Original Scheduler | `pawpal_system.py` | Priority-based scheduling (Module 2, preserved) |

## Design Decisions

- **No LangChain / no vector DB**: Keyword scoring over small text files is fast, free, and easy to debug — appropriate for this domain and scope.
- **Evaluator runs before AI**: Safety guardrails never depend on the LLM; a rule engine is more predictable and auditable for emergency detection.
- **Low temperature (0.3)**: Reduces hallucination risk on factual pet care content.
- **Existing tabs untouched**: All Module 2 scheduling features remain fully functional.
