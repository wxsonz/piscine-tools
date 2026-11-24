"""Serves the dashboard and the visualizer. See CONTRACT.md."""

from .web_server import WebApp, web_handler, web_serve

__all__ = ["WebApp", "web_handler", "web_serve"]
