from langgraph.graph import StateGraph, END
from nodes import (
    search_node,
    read_node,
    evaluate_node,
    refine_query_node,
    write_report_node,
    should_continue
)
from typing import TypedDict, List, Any


# Define the state schema
class ResearchState(TypedDict):
    topic: str
    search_query: str
    raw_results: List[Any]      # latest search results only
    summaries: List[str]        # accumulates across loops — clean strings
    loop_count: int
    confidence: str
    next_query: str
    report: str
    report_path: str


def build_graph():
    """
    Build the LangGraph StateGraph.
    Nodes = steps, Edges = connections between steps.
    Conditional edges = branching based on state.
    """

    graph = StateGraph(ResearchState)

    # Add nodes
    graph.add_node("search", search_node)
    graph.add_node("read", read_node)
    graph.add_node("evaluate", evaluate_node)
    graph.add_node("refine_query", refine_query_node)
    graph.add_node("write_report", write_report_node)

    # Add edges — fixed connections
    graph.add_edge("search", "read")
    graph.add_edge("read", "evaluate")
    graph.add_edge("refine_query", "search")  # loop back!
    graph.add_edge("write_report", END)

    # Add conditional edge — branches based on should_continue()
    graph.add_conditional_edges(
        "evaluate",          # from this node
        should_continue,     # call this function
        {
            "write_report": "write_report",   # if returns "write_report"
            "refine_query": "refine_query"    # if returns "refine_query"
        }
    )

    # Entry point
    graph.set_entry_point("search")

    return graph.compile()


# Compile once at startup
research_graph = build_graph()


def run_research(topic: str) -> dict:
    """Run the research graph on a topic."""
    initial_state = {
    "topic": topic,
    "search_query": topic,
    "raw_results": [],
    "summaries": [],
    "loop_count": 0,
    "confidence": "low",
    "next_query": "",
    "report": "",
    "report_path": ""
}

    final_state = research_graph.invoke(initial_state)

    return {
        "report": final_state.get("report"),
        "loops_completed": final_state.get("loop_count"),
        "report_path": final_state.get("report_path")
    }