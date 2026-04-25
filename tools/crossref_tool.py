import requests
from utils.logger import get_logger, log_tool_call, log_tool_result, log_api_call, log_api_response, log_error

logger = get_logger("tools.crossref")

CROSSREF_API = "https://api.crossref.org/works"

def validate_reference_crossref(title: str) -> dict:
    """Validate a paper reference using CrossRef API."""
    log_tool_call(logger, "CrossRef Validation", {"title": title[:50] + "..." if len(title) > 50 else title})
    
    params = {
        "query.title": title,
        "rows": 1
    }
    
    try:
        log_api_call(logger, "CrossRef", CROSSREF_API)
        response = requests.get(CROSSREF_API, params=params, timeout=30)
        log_api_response(logger, "CrossRef", response.status_code, response.status_code == 200)
        
        if response.status_code != 200:
            logger.warning(f"CrossRef API returned status {response.status_code}")
            return {"status": "ERROR", "error": f"API returned {response.status_code}"}
        
        data = response.json()
        items = data.get("message", {}).get("items", [])
        
        if not items:
            logger.info(f"No CrossRef match found for: {title[:50]}...")
            return {"status": "NOT_FOUND"}
        
        paper = items[0]
        authors = [f"{a.get('given', '')} {a.get('family', '')}".strip() 
                   for a in paper.get("author", [])]
        
        result = {
            "status": "VALIDATED",
            "title": paper.get("title", ["N/A"])[0] if paper.get("title") else "N/A",
            "authors": authors,
            "year": paper.get("published-print", {}).get("date-parts", [[None]])[0][0] or 
                    paper.get("published-online", {}).get("date-parts", [[None]])[0][0] or "N/A",
            "doi": paper.get("DOI", "N/A"),
            "url": paper.get("URL", "N/A"),
            "citations": paper.get("is-referenced-by-count", 0)
        }
        
        log_tool_result(logger, "CrossRef Validation", True, f"Validated: {result['title'][:50]}...")
        return result
        
    except requests.exceptions.Timeout:
        log_error(logger, TimeoutError("Request timed out"), "CrossRef Validation")
        return {"status": "ERROR", "error": "Request timed out"}
    except Exception as e:
        log_error(logger, e, "CrossRef Validation")
        return {"status": "ERROR", "error": str(e)}


if __name__ == "__main__":
    result = validate_reference_crossref("Attention is all you need")
    print(result)
