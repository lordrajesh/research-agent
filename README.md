# AI Research Agent 🔬

A production-inspired autonomous research agent that searches the web, evaluates its own knowledge gaps, and writes structured reports — powered by LangGraph.

## How It Works

The agent runs in a self-evaluating loop until it has enough information:

    START
      ↓
    search → read → evaluate
                       ↓
               confidence high? → write_report → END
               confidence low?  → refine_query → search (loop back)

No fixed number of loops — the agent decides when it knows enough.

## What Makes This Different

Most LLM apps have a fixed pipeline: Step 1 → Step 2 → Step 3 → End.

This agent has a **cyclical graph with self-evaluation**:
- Searches the web with an initial query
- Reads and summarizes results
- Asks itself "do I have enough information?"
- If no → generates a better search query → loops back
- If yes → writes a comprehensive structured report

This is only possible cleanly with LangGraph — not a standard LangChain pipeline.

## Tech Stack

| Component | Free (This Project) | Production Equivalent |
|---|---|---|
| Graph orchestration | LangGraph StateGraph | LangGraph Cloud |
| Web search | DuckDuckGo Search | Bing Search API / Google Custom Search |
| LLM | Groq llama-3.3-70b-versatile | Azure OpenAI GPT-4 / AWS Bedrock |
| UI | Streamlit | React enterprise portal |
| Backend | FastAPI | AWS Lambda / Azure Functions |

## Project Structure

    research-agent/
    ├── backend/
    │   ├── main.py      # FastAPI app + endpoints
    │   ├── graph.py     # LangGraph StateGraph definition
    │   ├── nodes.py     # Each node function (search, read, evaluate, write)
    │   ├── search.py    # DuckDuckGo web search integration
    │   └── config.py    # Settings and environment variables
    ├── frontend/
    │   └── app.py       # Streamlit UI
    ├── data/            # Generated reports (gitignored)
    └── requirements.txt

## LangGraph Concepts Demonstrated
- **StateGraph** — shared state object passed across all nodes
- **Conditional edges** — routing based on LLM self-evaluation
- **Cyclical workflow** — loops back until confidence is high
- **State accumulation** — summaries build up across loops

## Run Locally

### Prerequisites
- Python 3.10+
- Groq API key (free at [console.groq.com](https://console.groq.com))

### Setup
```bash
git clone https://github.com/lordrajesh/research-agent.git
cd research-agent
python -m venv venv
source venv/Scripts/activate
pip install -r requirements.txt
```

### Configure

GROQ_API_KEY=your_groq_api_key_here

### Start
```bash
# Terminal 1
cd backend && uvicorn main:app --reload

# Terminal 2
cd frontend && streamlit run app.py
```

Visit `http://localhost:8501` and enter any research topic.

## Key Concepts Demonstrated
- **Agentic loops** — LLM decides when to stop, not hardcoded steps
- **Self-evaluation** — LLM judges quality of its own research
- **Dynamic query refinement** — agent generates better searches based on gaps
- **Production mapping** — every component maps to enterprise equivalent