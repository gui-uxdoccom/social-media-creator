import logging
import os
from datetime import datetime
from app import config

# Configure error logging
def setup_error_logging():
    """Setup error logging to write only errors to log.txt"""
    # Ensure logs directory exists
    os.makedirs(config.LOG_PATH, exist_ok=True)
    
    # Create error logger
    error_logger = logging.getLogger('mad_agent_errors')
    error_logger.setLevel(logging.ERROR)
    
    # Avoid duplicate handlers
    if not error_logger.handlers:
        # Create file handler for errors only
        log_file_path = os.path.join(config.LOG_PATH, 'log.txt')
        file_handler = logging.FileHandler(log_file_path, mode='a', encoding='utf-8')
        file_handler.setLevel(logging.ERROR)
        
        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(formatter)
        
        # Add handler to logger
        error_logger.addHandler(file_handler)
    
    return error_logger

def log_error(message, exception=None, module_name=None):
    """
    Log an error message to log.txt
    
    Args:
        message (str): Error message to log
        exception (Exception, optional): Exception object if available
        module_name (str, optional): Name of the module where error occurred
    """
    try:
        logger = setup_error_logging()
        
        # Format the error message
        if module_name:
            formatted_message = f"[{module_name}] {message}"
        else:
            formatted_message = message
            
        if exception:
            formatted_message += f" | Exception: {str(exception)}"
            
        logger.error(formatted_message)
        
    except Exception as e:
        # Fallback: print to console if logging fails
        print(f"[LOGGING ERROR] Failed to log error: {e}")
        print(f"[ORIGINAL ERROR] {message}")
