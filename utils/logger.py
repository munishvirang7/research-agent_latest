"""
Centralized logging configuration for the Research Agent application.
Logs are written to both console and file for tracing all operations.
"""

import logging
import os
from datetime import datetime
from logging.handlers import RotatingFileHandler

# Create logs directory
LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs")
os.makedirs(LOG_DIR, exist_ok=True)

# Log file path with date
LOG_FILE = os.path.join(LOG_DIR, f"research_agent_{datetime.now().strftime('%Y%m%d')}.log")

# Create formatter
LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)-25s | %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

def get_logger(name: str) -> logging.Logger:
    """
    Get a configured logger instance.
    
    Args:
        name: Logger name (usually __name__ of the module)
        
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    
    # Only configure if not already configured
    if not logger.handlers:
        logger.setLevel(logging.DEBUG)
        
        # Console handler (INFO level)
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(logging.Formatter(LOG_FORMAT, DATE_FORMAT))
        
        # File handler (DEBUG level) with rotation
        file_handler = RotatingFileHandler(
            LOG_FILE,
            maxBytes=10*1024*1024,  # 10MB
            backupCount=5,
            encoding='utf-8'
        )
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(logging.Formatter(LOG_FORMAT, DATE_FORMAT))
        
        logger.addHandler(console_handler)
        logger.addHandler(file_handler)
    
    return logger


# Create a default logger for quick imports
default_logger = get_logger("research_agent")


def log_separator(logger: logging.Logger, title: str = ""):
    """Log a visual separator for better readability."""
    separator = "=" * 60
    if title:
        logger.info(f"\n{separator}\n  {title}\n{separator}")
    else:
        logger.info(separator)


def log_agent_start(logger: logging.Logger, agent_name: str, task: str = ""):
    """Log when an agent starts working."""
    log_separator(logger, f"AGENT START: {agent_name}")
    if task:
        logger.info(f"Task: {task}")


def log_agent_complete(logger: logging.Logger, agent_name: str, success: bool = True):
    """Log when an agent completes."""
    status = "✅ SUCCESS" if success else "❌ FAILED"
    logger.info(f"AGENT COMPLETE: {agent_name} - {status}")
    log_separator(logger)


def log_tool_call(logger: logging.Logger, tool_name: str, params: dict = None):
    """Log when a tool is called."""
    logger.debug(f"🔧 TOOL CALL: {tool_name}")
    if params:
        logger.debug(f"   Parameters: {params}")


def log_tool_result(logger: logging.Logger, tool_name: str, success: bool = True, result_summary: str = ""):
    """Log tool execution result."""
    status = "✅" if success else "❌"
    logger.debug(f"   {status} TOOL RESULT: {tool_name} - {result_summary[:100] if result_summary else 'OK'}")


def log_api_call(logger: logging.Logger, api_name: str, endpoint: str = ""):
    """Log external API calls."""
    logger.debug(f"🌐 API CALL: {api_name} - {endpoint}")


def log_api_response(logger: logging.Logger, api_name: str, status_code: int = 200, success: bool = True):
    """Log API response."""
    status = "✅" if success else "❌"
    logger.debug(f"   {status} API RESPONSE: {api_name} - Status: {status_code}")


def log_error(logger: logging.Logger, error: Exception, context: str = ""):
    """Log an error with context."""
    logger.error(f"❌ ERROR in {context}: {type(error).__name__}: {str(error)}")
    logger.debug(f"   Full traceback:", exc_info=True)
