from langchain_groq import ChatGroq
from search import web_search
from config import GROQ_API_KEY, GROQ_MODEL, MAX_LOOPS, REPORTS_PATH
import os

os.makedirs(REPORTS_PATH, exist_ok=True)

llm = ChatGroq(api_key=GROQ_API_KEY, model_name=GROQ_MODEL)


def search_node(state: dict) -> dict:
    query = state.get("search_query") or state.get("topic")
    results = web_search(query)

    # raw_results only keeps latest search results
    # summaries accumulates across all loops
    return {
        **state,
        "raw_results": results,
        "loop_count": state.get("loop_count", 0) + 1
    }


def read_node(state: dict) -> dict:
    results = state.get("raw_results", [])
    topic = state.get("topic")

    snippets = "\n\n".join([
        f"Title: {r['title']}\nSnippet: {r['snippet']}"
        for r in results
    ])

    response = llm.invoke(f"""You are a research assistant studying: {topic}

Here are the latest search results:
{snippets}

Extract the most important facts and insights relevant to the topic.
Be concise and specific.""")

    # summaries grows every loop
    summaries = state.get("summaries", [])
    summaries.append(response.content.strip())

    return {
        **state,
        "summaries": summaries
    }


def evaluate_node(state: dict) -> dict:
    topic = state.get("topic")
    summaries = state.get("summaries", [])
    loop_count = state.get("loop_count", 0)

    if loop_count >= MAX_LOOPS:
        print(f"Max loops ({MAX_LOOPS}) reached — forcing report generation")
        return {**state, "confidence": "high"}

    # Only summaries go to evaluate — clean and consistent shape
    all_summaries = "\n\n".join(summaries)

    response = llm.invoke(f"""You are evaluating research quality on: {topic}

Summaries gathered so far:
{all_summaries}

Answer these two questions:
1. Is there enough information to write a comprehensive report? (yes/no)
2. If no, what specific aspect should be searched next? (one search query)

Respond in this exact format:
CONFIDENCE: high or low
NEXT_QUERY: the next search query (or 'none' if confidence is high)""")

    content = response.content.strip()
    print(f"Evaluation:\n{content}")

    confidence = "high" if "CONFIDENCE: high" in content else "low"
    next_query = None

    for line in content.split("\n"):
        if line.startswith("NEXT_QUERY:"):
            next_query = line.replace("NEXT_QUERY:", "").strip()

    # Only fallback if confidence is low AND parsing failed
    if confidence == "low" and not next_query:
        print("LLM didn't provide next query — falling back to topic")
        next_query = state.get("topic")

    return {
        **state,
        "confidence": confidence,
        "next_query": next_query
    }


def refine_query_node(state: dict) -> dict:
    next_query = state.get("next_query", state.get("topic"))
    print(f"Refining query to: {next_query}")
    return {
        **state,
        "search_query": next_query
    }


def write_report_node(state: dict) -> dict:
    topic = state.get("topic")
    summaries = state.get("summaries", [])

    # summaries is now a clean list of strings — no shape confusion
    all_summaries = "\n\n".join(summaries)

    response = llm.invoke(f"""You are writing a comprehensive research report on: {topic}

Based on these research summaries:
{all_summaries}

Write a well-structured report with these sections:
1. Executive Summary
2. Key Findings
3. Important Trends
4. Challenges and Limitations
5. Conclusion

Be specific and insightful.""")

    report = response.content.strip()

    report_path = os.path.join(REPORTS_PATH, "latest_report.md")
    with open(report_path, "w") as f:
        f.write(f"# Research Report: {topic}\n\n")
        f.write(report)

    return {
        **state,
        "report": report,
        "report_path": report_path
    }


def should_continue(state: dict) -> str:
    if state.get("confidence") == "high":
        return "write_report"
    return "refine_query"