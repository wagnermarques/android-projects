"""
Logger utility powered by Rich for styled output and consistent formatting.
"""

import logging

from rich.console import Console
from rich.logging import RichHandler
from rich.panel import Panel
from rich.text import Text

console = Console()


def setup_logger(name: str = "AndroidAdmin", level: int = logging.INFO) -> logging.Logger:
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = RichHandler(console=console, rich_tracebacks=True, show_time=True, show_path=False)
        formatter = logging.Formatter("%(message)s")
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(level)
    return logger


logger = setup_logger()


def print_header(title: str, subtitle: str = ""):
    grid = Text()
    grid.append(f"{title}\n", style="bold cyan")
    if subtitle:
        grid.append(subtitle, style="dim white")
    console.print(Panel(grid, border_style="blue", expand=False))
