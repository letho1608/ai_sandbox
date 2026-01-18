import logging
import os
import sys
from datetime import datetime

def setup_logger(name: str = "agent"):
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)

    if logger.handlers:
        return logger

from agent.utils.colors import Colors

class ColoredFormatter(logging.Formatter):
    def format(self, record):
        timestamp = self.formatTime(record, self.datefmt)
        
        # Colorize levels
        if record.levelno == logging.INFO:
            level_fmt = f"{Colors.GREEN}[INFO]{Colors.RESET}"
        elif record.levelno == logging.WARNING:
            level_fmt = f"{Colors.WARNING}[WARN]{Colors.RESET}"
        elif record.levelno == logging.ERROR:
            level_fmt = f"{Colors.FAIL}[ERROR]{Colors.RESET}"
        elif record.levelno == logging.DEBUG:
            level_fmt = f"{Colors.BLUE}[DEBUG]{Colors.RESET}"
        else:
            level_fmt = f"[{record.levelname}]"

        # User@Host style for name
        name_fmt = f"{Colors.GREEN}gemini@sandbox{Colors.RESET}:{Colors.BLUE}{record.name}{Colors.RESET}$"
        
        return f"{timestamp} {name_fmt} {level_fmt} {record.getMessage()}"

def setup_logger(name: str = "agent"):
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)

    if logger.handlers:
        return logger

    # Console Handler
    ch = logging.StreamHandler(sys.stdout)
    ch.setLevel(logging.INFO)
    ch.setFormatter(ColoredFormatter('%(message)s', datefmt='%H:%M:%S'))
    logger.addHandler(ch)

    # File Handler (Keep clean without weird ANSI chars)
    log_dir = "logs"
    os.makedirs(log_dir, exist_ok=True)
    filename = f"{log_dir}/agent_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    
    clean_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    fh = logging.FileHandler(filename, encoding='utf-8')
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(clean_formatter)
    logger.addHandler(fh)

    return logger
