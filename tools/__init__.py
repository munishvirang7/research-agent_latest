from crewai.tools import tool
from tools.semantic_scholar import search_semantic_scholar
from tools.duckduckgo_tool import search_papers_ddg
from tools.crossref_tool import validate_reference_crossref
import time
from utils.logger import get_logger, log_tool_call, log_tool_result, log_error

logger = get_logger("tools.academic_search")


@tool("search_academic_papers")
def academic_search_tool(query: str) -> str:
    """Search for academic papers using Semantic Scholar with DuckDuckGo as backup. Returns a list of relevant papers with titles, authors, abstracts and URLs.
    
    Args:
        query: Research topic or keywords to search for academic papers
    """
    logger.info(f"🔍 Academic search started for: {query}")
    log_tool_call(logger, "AcademicSearchTool", {"query": query})
    time.sleep(2)
    papers = []
    
    # Try Semantic Scholar first
    try:
        logger.debug("Trying Semantic Scholar...")
        papers = search_semantic_scholar(query, limit=5)
        if papers and len(papers) > 0 and "error" not in papers[0]:
            logger.info(f"✅ Semantic Scholar returned {len(papers)} papers")
        else:
            logger.warning("Semantic Scholar returned no valid results")
            papers = []
    except Exception as e:
        log_error(logger, e, "Semantic Scholar search")
        papers = []

    # Fallback to DuckDuckGo if Semantic Scholar failed
    if not papers:
        logger.info("⚠️ Falling back to DuckDuckGo...")
        try:
            papers = search_papers_ddg(query, limit=5)
            if papers:
                logger.info(f"✅ DuckDuckGo returned {len(papers)} papers")
        except Exception as e:
            log_error(logger, e, "DuckDuckGo search")
            papers = []

    if not papers:
        logger.warning(f"❌ No results found for query: {query}")
        return "No results found from any source. Please try a different search query."

    result = ""
    for i, p in enumerate(papers, 1):
        result += f"\n{'='*50}\n"
        result += f"Paper {i}: {p.get('title', 'N/A')}\n"
        authors = p.get('authors', ['N/A'])
        if isinstance(authors, list):
            result += f"Authors: {', '.join(str(a) for a in authors)}\n"
        else:
            result += f"Authors: {authors}\n"
        result += f"Year: {p.get('year', 'N/A')}\n"
        result += f"DOI: {p.get('doi', 'N/A')}\n"
        result += f"URL: {p.get('url', 'N/A')}\n"
        abstract = p.get('abstract', 'N/A')
        if abstract and len(abstract) > 300:
            abstract = abstract[:300] + "..."
        result += f"Abstract: {abstract}\n"

    log_tool_result(logger, "AcademicSearchTool", True, f"Found {len(papers)} papers")
    return result


@tool("validate_paper_reference")
def reference_validator_tool(title: str) -> str:
    """Validate a paper reference using CrossRef API. Returns validation status, DOI, authors, and citation count.
    
    Args:
        title: The title of the paper to validate
    """
    logger.info(f"🔍 Validating reference: {title[:50]}...")
    log_tool_call(logger, "ReferenceValidatorTool", {"title": title[:50]})
    time.sleep(5)
    result = validate_reference_crossref(title)

    if result["status"] == "VALIDATED":
        logger.info(f"✅ Reference validated: {result['title'][:50]}...")
        log_tool_result(logger, "ReferenceValidatorTool", True, f"Validated: {result['doi']}")
        return (
            f"✅ VALIDATED\n"
            f"Title: {result['title']}\n"
            f"Authors: {', '.join(result['authors'])}\n"
            f"Year: {result['year']}\n"
            f"DOI: {result['doi']}\n"
            f"URL: {result['url']}\n"
            f"Cited by: {result['citations']} papers\n"
        )
    elif result["status"] == "NOT_FOUND":
        logger.warning(f"❌ Reference not found: {title[:50]}...")
        log_tool_result(logger, "ReferenceValidatorTool", False, "Not found")
        return f"❌ NOT FOUND: Could not validate '{title}'"
    else:
        logger.error(f"⚠️ Error validating reference: {result.get('error')}")
        log_tool_result(logger, "ReferenceValidatorTool", False, result.get('error', 'Unknown error'))
        return f"⚠️ ERROR validating '{title}': {result.get('error')}"
