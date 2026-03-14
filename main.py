#!/usr/bin/env python3
"""
GREEN ONIONS — Main Entry Point
Dark web crypto manager simulator.

Usage:
    python main.py
"""

from cli import CLI


def main():
    app = CLI()
    app.run()


if __name__ == "__main__":
    main()
