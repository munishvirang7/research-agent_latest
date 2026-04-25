"""
Session persistence for Streamlit app.
Saves session data to disk so it survives page refreshes.
"""
import os
import json
from datetime import datetime

PERSIST_DIR = os.path.join(os.path.dirname(__file__), "data", "sessions")
os.makedirs(PERSIST_DIR, exist_ok=True)

def get_session_file():
    """Get the path to the current session file."""
    return os.path.join(PERSIST_DIR, "latest_session.json")

def save_session(session_state):
    """Save important session state to disk."""
    try:
        data = {
            "final_output": session_state.get("final_output", ""),
            "references": session_state.get("references", ""),
            "topic": session_state.get("topic", ""),
            "selected_sections": session_state.get("selected_sections", []),
            "style_profile": session_state.get("style_profile", ""),
            "detected_sections": session_state.get("detected_sections", []),
            "word_content": session_state.get("word_content", ""),
            "excel_content": session_state.get("excel_content", ""),
            "chart_paths": session_state.get("chart_paths", []),
            "crew_result": session_state.get("crew_result", ""),
            "quality_results": session_state.get("quality_results", {}),
            "audience": session_state.get("audience", ""),
            "paper_length": session_state.get("paper_length", "Medium (5-8 pages)"),
            "saved_at": datetime.now().isoformat(),
        }
        with open(get_session_file(), "w") as f:
            json.dump(data, f, indent=2)
        return True
    except Exception as e:
        print(f"Error saving session: {e}")
        return False

def load_session():
    """Load session state from disk if available."""
    try:
        session_file = get_session_file()
        if os.path.exists(session_file):
            with open(session_file, "r") as f:
                data = json.load(f)
            return data
    except Exception as e:
        print(f"Error loading session: {e}")
    return None

def clear_session():
    """Clear the persisted session."""
    try:
        session_file = get_session_file()
        if os.path.exists(session_file):
            os.remove(session_file)
            return True
    except Exception as e:
        print(f"Error clearing session: {e}")
    return False

def has_saved_session():
    """Check if there's a saved session."""
    return os.path.exists(get_session_file())
