import os
import requests
from urllib.parse import urlencode

COPYSCAPE_USER = os.getenv("COPYSCAPE_USERNAME", "")
COPYSCAPE_KEY  = os.getenv("COPYSCAPE_API_KEY", "")
COPYSCAPE_URL  = "https://www.copyscape.com/api/"

FEATURE_ENABLED = bool(COPYSCAPE_USER and COPYSCAPE_KEY)


def check_plagiarism(text: str) -> dict:
    """
    Submit text to Copyscape Premium API and return plagiarism score.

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
    if not FEATURE_ENABLED:
        return {
            "enabled": False,
            "score": None,
            "matches": None,
            "label": "Pending Integration",
            "status": "pending",
            "message": "Copyscape credentials not configured. Add COPYSCAPE_USERNAME and COPYSCAPE_API_KEY to .env to activate."
        }

    try:
        params = {
            "u": COPYSCAPE_USER,
            "k": COPYSCAPE_KEY,
            "o": "csearch",          # text search operation
            "e": "UTF-8",
            "c": "10",               # max 10 results
            "f": "json",
            "t": text[:25000]        # Copyscape limit
        }

        response = requests.post(
            COPYSCAPE_URL,
            data=urlencode(params),
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            timeout=60
        )
        response.raise_for_status()
        data = response.json()

        # Parse results
        results = data.get("result", [])
        match_count = len(results)

        # Calculate average similarity from returned matches
        if match_count > 0:
            similarities = [r.get("percentmatched", 0) for r in results]
            avg_similarity = round(sum(similarities) / len(similarities), 1)
        else:
            avg_similarity = 0.0

        if avg_similarity < 5:
            label = "Original"
        elif avg_similarity < 20:
            label = "Some Matches"
        else:
            label = "High Similarity"

        return {
            "enabled": True,
            "score": avg_similarity,
            "matches": match_count,
            "label": label,
            "status": "ok",
            "message": f"Plagiarism check complete: {avg_similarity}% similarity across {match_count} sources"
        }

    except requests.exceptions.HTTPError as e:
        return {
            "enabled": True,
            "score": None,
            "matches": None,
            "label": "Error",
            "status": "error",
            "message": f"Copyscape API error: {str(e)}"
        }
    except Exception as e:
        return {
            "enabled": True,
            "score": None,
            "matches": None,
            "label": "Error",
            "status": "error",
            "message": f"Unexpected error: {str(e)}"
        }