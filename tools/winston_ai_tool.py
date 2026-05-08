import os
import requests
from utils.logger import get_logger, log_tool_call, log_tool_result, log_api_call, log_api_response, log_error

logger = get_logger("tools.winston_ai")

WINSTON_API_KEY = os.getenv("WINSTON_API_KEY", "")
WINSTON_API_URL = "https://api.gowinston.ai/v2/ai-content-detection"
WINSTON_PLAGIARISM_URL = "https://api.gowinston.ai/v2/plagiarism"
MIN_CHARS = 300  # Winston AI requires at least 300 characters

FEATURE_ENABLED = bool(WINSTON_API_KEY)


def check_ai_score(text: str) -> dict:
    """
    Submit text to Winston AI and return AI detection score.

    Returns:
        {
            "enabled": bool,         # False if API key not configured
            "score": float,          # 0-100, higher = more likely AI-generated
            "label": str,            # "Human-like", "Mixed", or "AI Generated"
            "status": "ok" | "error",
            "message": str
        }
    """
    log_tool_call(logger, "Winston AI Detection", {"text_length": len(text)})
    
    if not FEATURE_ENABLED:
        logger.warning("Winston AI API key not configured")
        return {
            "enabled": False,
            "score": None,
            "label": "Pending Integration",
            "status": "pending",
            "message": "Winston AI API key not configured. Add WINSTON_API_KEY to .env to activate."
        }

    # Validate minimum text length
    if len(text) < MIN_CHARS:
        logger.warning(f"Text too short for Winston AI: {len(text)} chars (min: {MIN_CHARS})")
        return {
            "enabled": True,
            "score": None,
            "label": "Too Short",
            "status": "error",
            "message": f"Text must be at least {MIN_CHARS} characters (got {len(text)})"
        }

    try:
        headers = {
            "Authorization": f"Bearer {WINSTON_API_KEY}",
            "Content-Type": "application/json"
        }
        payload = {
            "text": text[:50000]  # Winston max per request
        }
        
        log_api_call(logger, "Winston AI", WINSTON_API_URL)
        response = requests.post(WINSTON_API_URL, json=payload, headers=headers, timeout=30)
        log_api_response(logger, "Winston AI", response.status_code, response.status_code == 200)
        
        response.raise_for_status()
        data = response.json()

        # Winston AI v2 returns 'score' as human score (0-100, higher = more human)
        # We want AI score, so: ai_pct = 100 - human_score
        human_score = data.get("score", 0)
        ai_pct = round(100 - human_score, 1)

        if ai_pct < 25:
            label = "Human-like"
        elif ai_pct < 60:
            label = "Mixed"
        else:
            label = "AI Generated"

        logger.info(f"Winston AI Detection complete: {ai_pct}% AI ({label})")
        log_tool_result(logger, "Winston AI Detection", True, f"AI Score: {ai_pct}%")
        
        return {
            "enabled": True,
            "score": ai_pct,
            "label": label,
            "status": "ok",
            "message": f"AI Detection Score: {ai_pct}%"
        }

    except requests.exceptions.HTTPError as e:
        log_error(logger, e, "Winston AI Detection")
        return {
            "enabled": True,
            "score": None,
            "label": "Error",
            "status": "error",
            "message": f"Winston AI API error: {str(e)}"
        }
    except Exception as e:
        log_error(logger, e, "Winston AI Detection")
        return {
            "enabled": True,
            "score": None,
            "label": "Error",
            "status": "error",
            "message": f"Unexpected error: {str(e)}"
        }


def check_plagiarism(text: str) -> dict:
    """
    Submit text to Winston AI plagiarism endpoint and return similarity score.

    Returns:
        {
            "enabled": bool,
            "score": float,           # % similarity found online
            "matches": int,           # number of matching sources
            "label": str,             # "Original", "Some Matches", "High Similarity"
            "status": "ok" | "error" | "pending",
            "message": str
        }
    """
    log_tool_call(logger, "Winston AI Plagiarism", {"text_length": len(text)})

    if not FEATURE_ENABLED:
        return {
            "enabled": False,
            "score": None,
            "matches": None,
            "label": "Pending Integration",
            "status": "pending",
            "message": "Winston AI API key not configured. Add WINSTON_API_KEY to .env to activate."
        }

    if len(text) < MIN_CHARS:
        return {
            "enabled": True,
            "score": None,
            "matches": None,
            "label": "Too Short",
            "status": "error",
            "message": f"Text must be at least {MIN_CHARS} characters (got {len(text)})"
        }

    try:
        headers = {
            "Authorization": f"Bearer {WINSTON_API_KEY}",
            "Content-Type": "application/json"
        }
        payload = {
            "text": text[:25000],
            "language": "en"
        }

        log_api_call(logger, "Winston AI Plagiarism", WINSTON_PLAGIARISM_URL)
        response = requests.post(WINSTON_PLAGIARISM_URL, json=payload, headers=headers, timeout=60)
        log_api_response(logger, "Winston AI Plagiarism", response.status_code, response.status_code == 200)

        response.raise_for_status()
        data = response.json()

        # Winston returns a list of matched sources under "results" or "sources"
        sources = data.get("results", data.get("sources", []))
        match_count = len(sources)
        similarity = round(data.get("score", data.get("plagiarism_score", 0)), 1)

        if similarity < 5:
            label = "Original"
        elif similarity < 20:
            label = "Some Matches"
        else:
            label = "High Similarity"

        logger.info(f"Winston AI Plagiarism: {similarity}% similarity, {match_count} sources ({label})")
        log_tool_result(logger, "Winston AI Plagiarism", True, f"{similarity}% similarity")

        return {
            "enabled": True,
            "score": similarity,
            "matches": match_count,
            "label": label,
            "status": "ok",
            "message": f"Plagiarism check complete: {similarity}% similarity across {match_count} sources"
        }

    except requests.exceptions.HTTPError as e:
        log_error(logger, e, "Winston AI Plagiarism")
        return {
            "enabled": True,
            "score": None,
            "matches": None,
            "label": "Error",
            "status": "error",
            "message": f"Winston AI Plagiarism error: {str(e)}"
        }
    except Exception as e:
        log_error(logger, e, "Winston AI Plagiarism")
        return {
            "enabled": True,
            "score": None,
            "matches": None,
            "label": "Error",
            "status": "error",
            "message": f"Unexpected error: {str(e)}"
        }
