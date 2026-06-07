from duckduckgo_search import DDGS
from config import RESULTS_PER_SEARCH

def web_search(query: str) -> list:
    """
    Search the web using DuckDuckGo.
    Free, no API key needed.
    Production equivalent: Bing Search API, Google Custom Search
    """
    print(f"Searching: {query}")
    
    results = []
    with DDGS() as ddgs:
        for result in ddgs.text(query, max_results=RESULTS_PER_SEARCH):
            results.append({
                "title": result.get("title"),
                "url": result.get("href"),
                "snippet": result.get("body")
            })
    
    print(f"Found {len(results)} results")
    return results