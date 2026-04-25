import requests
from utils.logger import get_logger, log_tool_call, log_tool_result, log_api_call, log_api_response, log_error

logger = get_logger("tools.semantic_scholar")

SEMANTIC_SCHOLAR_API = "https://api.semanticscholar.org/graph/v1/paper/search"

def search_semantic_scholar(query: str, limit: int = 5) -> list:
    """Search for academic papers using Semantic Scholar API."""
    log_tool_call(logger, "Semantic Scholar Search", {"query": query, "limit": limit})
    
    params = {
        "query": query,
        "limit": limit,
        "fields": "title,authors,year,abstract,url,externalIds"
    }
    
    try:
        log_api_call(logger, "Semantic Scholar", SEMANTIC_SCHOLAR_API)
        response = requests.get(SEMANTIC_SCHOLAR_API, params=params, timeout=30)
        log_api_response(logger, "Semantic Scholar", response.status_code, response.status_code == 200)
        
        if response.status_code != 200:
            logger.warning(f"Semantic Scholar API returned status {response.status_code}")
            return [{"error": f"API returned {response.status_code}"}]
        
        data = response.json()
        papers = []
        
        for paper in data.get("data", []):
            authors = [a.get("name", "Unknown") for a in paper.get("authors", [])]
            external_ids = paper.get("externalIds", {})
            doi = external_ids.get("DOI", "N/A")
            
            papers.append({
                "title": paper.get("title", "N/A"),
                "authors": authors,
                "year": paper.get("year", "N/A"),
                "abstract": paper.get("abstract", "No abstract available"),
                "url": paper.get("url", "N/A"),
                "doi": doi
            })
        
        log_tool_result(logger, "Semantic Scholar Search", True, f"Found {len(papers)} papers")
        return papers
        
    except requests.exceptions.Timeout:
        log_error(logger, TimeoutError("Request timed out"), "Semantic Scholar Search")
        return [{"error": "Request timed out"}]
    except Exception as e:
        log_error(logger, e, "Semantic Scholar Search")
        return [{"error": str(e)}]


if __name__ == "__main__":
    results = search_semantic_scholar("machine learning healthcare")
    for p in results:
        print(f"\n📄 {p.get('title')}")
        print(f"   Authors: {', '.join(p.get('authors', []))}")
