from ddgs import DDGS
from utils.logger import get_logger, log_tool_call, log_tool_result, log_error

logger = get_logger("tools.duckduckgo")

def search_papers_ddg(query: str, limit: int = 5) -> list:
    """Fallback search using DuckDuckGo for academic papers."""
    log_tool_call(logger, "DuckDuckGo Search", {"query": query, "limit": limit})
    results = []
    try:
        with DDGS() as ddgs:
            search_query = f"{query} research paper site:arxiv.org OR site:pubmed.ncbi.nlm.nih.gov"
            logger.debug(f"Search query: {search_query}")
            for r in ddgs.text(search_query, max_results=limit):
                results.append({
                    "title": r.get("title", "N/A"),
                    "url": r.get("href", "N/A"),
                    "abstract": r.get("body", "N/A"),
                    "authors": ["N/A"],
                    "year": "N/A",
                    "doi": "N/A"
                })
        log_tool_result(logger, "DuckDuckGo Search", True, f"Found {len(results)} papers")
    except Exception as e:
        log_error(logger, e, "DuckDuckGo Search")
        return []
    return results


if __name__ == "__main__":
    results = search_papers_ddg("transformer models in healthcare")
    for p in results:
        print(f"\n📄 {p['title']}")
        print(f"   URL: {p['url']}")
